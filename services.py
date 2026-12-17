"""Services métier partagés (RBAC, périmètres, utilisateurs, documents, notifications).

Ce module ne dépend pas de Flask ni de Streamlit : il est utilisable depuis
l'application Streamlit, les scripts de maintenance et les tests pytest.
Toutes les requêtes sont paramétrées (pas de concaténation de valeurs
utilisateur) ; les rares fragments SQL dynamiques ne contiennent que des
identifiants entiers issus de la base.
"""
from __future__ import annotations

import hashlib
import json
import logging
import mimetypes
import re
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Sequence

from sqlalchemy import text
from sqlalchemy.orm import Session
from werkzeug.security import check_password_hash, generate_password_hash

logger = logging.getLogger("bd1.audit")

ROLE_ADMIN = "ADMIN"
ROLE_CHEF = "CHEF_PROJET"
ROLE_MEMBRE = "MEMBRE"
VALID_ROLES = (ROLE_ADMIN, ROLE_CHEF, ROLE_MEMBRE)

ORG_TYPES = ("INSTITUTION_PUBLIQUE", "ONG")
PROJECT_STATUS = ("EN_PLANIFICATION", "EN_COURS", "EN_PAUSE", "TERMINE")
TASK_STATUS = ("A_FAIRE", "EN_COURS", "TERMINE", "BLOQUE")
PRIORITIES = ("HAUTE", "MOYENNE", "BASSE")
PROJECT_ROLES = ("CHEF_PROJET", "MEMBRE")
ACTIVITY_TYPES = (
    "COMMENTAIRE",
    "MISE_A_JOUR_STATUT",
    "AJOUT_DOCUMENT",
    "REASSIGNATION",
    "MISE_A_JOUR",
    "CREATION",
)

MAX_DOCUMENT_BYTES = 16 * 1024 * 1024
BLOCKED_EXTENSIONS = {
    ".exe", ".msi", ".bat", ".cmd", ".com", ".scr", ".sh", ".ps1",
    ".php", ".jsp", ".cgi", ".jar", ".vbs", ".wsf",
    ".html", ".htm", ".xhtml", ".svg", ".js", ".mjs", ".xml",
}
ALLOWED_EXTENSIONS = {
    ".pdf", ".txt", ".md", ".csv", ".json", ".rtf", ".log",
    ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".odt", ".ods", ".odp", ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".bmp", ".tif", ".tiff", ".zip", ".7z", ".rar", ".tar", ".gz", ".tgz",
    ".sql", ".yaml", ".yml", ".conf", ".ini",
}

AUDIT_CATEGORIES = (
    "AUTH", "ORGANISATION", "PROJET", "TACHE", "COLLABORATION",
    "DOCUMENT", "ADMINISTRATION", "SYSTEME",
)
AUDIT_ACTIONS = (
    "LOGIN_SUCCESS", "LOGIN_FAILED", "LOGIN_BLOCKED", "LOGOUT", "SIGNUP",
    "PASSWORD_CHANGED", "PASSWORD_RESET", "SESSION_EXPIRED",
    "USER_CREATED", "USER_UPDATED", "USER_ROLE_CHANGED", "USER_ACTIVATED",
    "USER_DEACTIVATED", "ORG_CREATED", "ORG_UPDATED", "ORG_DELETED",
    "TEAM_CREATED", "TEAM_UPDATED", "TEAM_DELETED",
    "TEAM_MEMBER_ADDED", "TEAM_MEMBER_REMOVED",
    "PROJECT_CREATED", "PROJECT_UPDATED", "PROJECT_DELETED",
    "PROJECT_PARTICIPANT_ADDED", "PROJECT_PARTICIPANT_REMOVED",
    "TASK_CREATED", "TASK_UPDATED", "TASK_DELETED",
    "TASK_ASSIGNED", "TASK_ASSIGNMENT_REMOVED", "COMMENT_ADDED",
    "DOCUMENT_UPLOADED", "DOCUMENT_DOWNLOADED", "DOCUMENT_DELETED",
    "NOTIFICATIONS_READ", "NOTIFICATIONS_DELETED",
    "AUDIT_VIEWED", "AUDIT_EXPORTED", "ACCESS_DENIED",
    "SCHEMA_MIGRATION",
)
AUDIT_STATUSES = ("SUCCESS", "FAILURE", "DENIED")

LOGIN_MAX_FAILURES = 5
LOGIN_WINDOW_MINUTES = 15
LOGIN_LOCK_MINUTES = 15
LOGIN_ATTEMPT_RETENTION_DAYS = 30

EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")


class PermissionDenied(Exception):
    """Levée lorsqu'une opération est refusée par le contrôle serveur."""


class ValidationError(ValueError):
    """Levée lorsqu'une donnée métier est invalide."""


# ---------------------------------------------------------------------------
# Utilitaires
# ---------------------------------------------------------------------------
def _fetchall(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).fetchall()


def _fetchone(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).fetchone()


def _scalar(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).scalar()


def _execute(db: Session, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {})


def _sql_ids(ids: Iterable[int]) -> str:
    """Retourne une liste SQL d'entiers sûrs, ou (NULL) si vide."""
    clean = sorted({int(i) for i in ids})
    if not clean:
        return "(NULL)"
    return "(" + ",".join(str(i) for i in clean) + ")"


def sql_id_list(ids: Iterable[int]) -> str:
    """Version publique de `_sql_ids` (fragments d'identifiants entiers)."""
    return _sql_ids(ids)


def is_admin_role(role: str | None) -> bool:
    return str(role or "").upper() == ROLE_ADMIN


def can_manage_org_content(role: str | None) -> bool:
    """Rôles autorisés à créer projets/tâches (le périmètre org est vérifié)."""
    return str(role or "").upper() in (ROLE_ADMIN, ROLE_CHEF)


def normalize_database_url(url: str | None) -> str | None:
    """Accepte les URI `mysql://` fournies par FreeDB et force le pilote PyMySQL."""
    if not url:
        return url
    value = url.strip()
    if value.startswith("mysql://"):
        value = "mysql+pymysql://" + value[len("mysql://"):]
    return value


def normalize_email(email: str | None) -> str:
    return (email or "").strip().lower()


def validate_email(email: str) -> str:
    value = normalize_email(email)
    if not value or not EMAIL_RE.match(value) or len(value) > 150:
        raise ValidationError("Adresse email invalide.")
    return value


def validate_password(password: str, minimum: int = 8) -> str:
    if not password or len(password) < minimum:
        raise ValidationError(f"Le mot de passe doit contenir au moins {minimum} caractères.")
    if len(password) > 128:
        raise ValidationError("Le mot de passe est trop long (128 caractères maximum).")
    if not any(c.islower() for c in password):
        raise ValidationError("Le mot de passe doit contenir au moins une minuscule.")
    if not any(c.isupper() for c in password):
        raise ValidationError("Le mot de passe doit contenir au moins une majuscule.")
    if not any(c.isdigit() for c in password):
        raise ValidationError("Le mot de passe doit contenir au moins un chiffre.")
    return password


def clean_text(value: str | None, max_length: int | None = None, required: bool = False) -> str | None:
    text_value = (value or "").strip()
    if required and not text_value:
        raise ValidationError("Ce champ est obligatoire.")
    if max_length and len(text_value) > max_length:
        raise ValidationError(f"Ce champ dépasse {max_length} caractères.")
    return text_value or None


def validate_date_range(start, end) -> tuple:
    if start is None or end is None:
        raise ValidationError("Les dates sont obligatoires.")
    if end < start:
        raise ValidationError("La date de fin doit être postérieure ou égale à la date de début.")
    return start, end


def sanitize_filename(name: str) -> str:
    base = (name or "").replace("\\", "/").split("/")[-1]
    base = "".join(ch for ch in base if ch.isprintable() and ch not in "\x00").strip()
    base = base.lstrip(".") or "document"
    return base[:255]


# ---------------------------------------------------------------------------
# Périmètres / RBAC
# ---------------------------------------------------------------------------
def user_org_ids(db: Session, user_id: int) -> list[int]:
    """Organisations où l'utilisateur est membre d'une équipe (périmètre large)."""
    rows = _fetchall(
        db,
        "SELECT DISTINCT e.id_organisation "
        "FROM equipe_membre em JOIN equipe e ON e.id_equipe = em.id_equipe "
        "WHERE em.id_utilisateur = :uid",
        {"uid": int(user_id)},
    )
    return sorted({int(r[0]) for r in rows})


def visible_project_ids(db: Session, user_id: int, role: str) -> list[int]:
    """Projets visibles : org d'appartenance, participation explicite ou affectation."""
    if is_admin_role(role):
        return [int(r[0]) for r in _fetchall(db, "SELECT id_projet FROM projet")]
    uid = int(user_id)
    conds = [
        f"p.id_projet IN (SELECT id_projet FROM projet_utilisateur WHERE id_utilisateur = {uid})",
        "p.id_projet IN (SELECT t.id_projet FROM tache t "
        "JOIN tache_assignee ta ON ta.id_tache = t.id_tache "
        f"WHERE ta.id_utilisateur = {uid})",
    ]
    orgs = user_org_ids(db, uid)
    if orgs:
        conds.append(f"e.id_organisation IN {_sql_ids(orgs)}")
    sql = (
        "SELECT DISTINCT p.id_projet FROM projet p "
        "JOIN equipe e ON e.id_equipe = p.id_equipe WHERE " + " OR ".join(f"({c})" for c in conds)
    )
    return sorted({int(r[0]) for r in _fetchall(db, sql)})


def visible_task_ids(db: Session, user_id: int, role: str) -> list[int]:
    if is_admin_role(role):
        return [int(r[0]) for r in _fetchall(db, "SELECT id_tache FROM tache")]
    uid = int(user_id)
    project_ids = visible_project_ids(db, uid, role)
    conds = [
        f"t.id_projet IN {_sql_ids(project_ids)}",
        f"t.id_tache IN (SELECT id_tache FROM tache_assignee WHERE id_utilisateur = {uid})",
    ]
    sql = "SELECT DISTINCT t.id_tache FROM tache t WHERE " + " OR ".join(f"({c})" for c in conds)
    return sorted({int(r[0]) for r in _fetchall(db, sql)})


def project_org_id(db: Session, project_id: int) -> int | None:
    row = _fetchone(
        db,
        "SELECT e.id_organisation FROM projet p JOIN equipe e ON e.id_equipe = p.id_equipe "
        "WHERE p.id_projet = :pid",
        {"pid": int(project_id)},
    )
    return int(row[0]) if row else None


def task_project_id(db: Session, task_id: int) -> int | None:
    row = _fetchone(db, "SELECT id_projet FROM tache WHERE id_tache = :tid", {"tid": int(task_id)})
    return int(row[0]) if row else None


def user_can_view_project(db: Session, user_id: int, role: str, project_id: int) -> bool:
    return int(project_id) in set(visible_project_ids(db, user_id, role))


def user_can_manage_org(db: Session, user_id: int, role: str, org_id: int) -> bool:
    if is_admin_role(role):
        return True
    if str(role or "").upper() != ROLE_CHEF:
        return False
    return int(org_id) in user_org_ids(db, user_id)


def require_org_access(db: Session, user_id: int, role: str, org_id: int) -> int:
    """Retourne org_id si accessible, sinon lève PermissionDenied (jamais faire confiance à l'UI)."""
    oid = int(org_id)
    if is_admin_role(role):
        exists = _fetchone(db, "SELECT id_organisation FROM organisation WHERE id_organisation=:id", {"id": oid})
        if not exists:
            raise ValidationError("Organisation introuvable.")
        return oid
    if oid not in user_org_ids(db, int(user_id)):
        raise PermissionDenied("Accès refusé à cette organisation.")
    return oid


def assert_same_org(org_a: int | None, org_b: int | None) -> None:
    if org_a is None or org_b is None or int(org_a) != int(org_b):
        raise PermissionDenied("Accès refusé: ressources d'organisations différentes.")


def user_can_manage_team(db: Session, user_id: int, role: str, team_id: int) -> bool:
    row = _fetchone(db, "SELECT id_organisation FROM equipe WHERE id_equipe = :eid", {"eid": int(team_id)})
    return bool(row) and user_can_manage_org(db, user_id, role, int(row[0]))


def user_can_manage_project(db: Session, user_id: int, role: str, project_id: int) -> bool:
    if is_admin_role(role):
        return True
    pid = int(project_id)
    project_org = project_org_id(db, pid)
    if project_org is None:
        return False
    if str(role or "").upper() == ROLE_CHEF and project_org in user_org_ids(db, user_id):
        return True
    row = _fetchone(
        db,
        "SELECT 1 FROM projet_utilisateur WHERE id_projet = :pid "
        "AND id_utilisateur = :uid AND role_projet = 'CHEF_PROJET'",
        {"pid": pid, "uid": int(user_id)},
    )
    return bool(row)


def user_can_manage_task(db: Session, user_id: int, role: str, task_id: int) -> bool:
    pid = task_project_id(db, task_id)
    return pid is not None and user_can_manage_project(db, user_id, role, pid)


def user_is_assigned_to_task(db: Session, user_id: int, task_id: int) -> bool:
    row = _fetchone(
        db,
        "SELECT 1 FROM tache_assignee WHERE id_tache = :tid AND id_utilisateur = :uid",
        {"tid": int(task_id), "uid": int(user_id)},
    )
    return bool(row)


def user_can_contribute_task(db: Session, user_id: int, role: str, task_id: int) -> bool:
    if is_admin_role(role) or user_can_manage_task(db, user_id, role, task_id):
        return True
    return user_is_assigned_to_task(db, user_id, task_id)


def user_can_view_task(db: Session, user_id: int, role: str, task_id: int) -> bool:
    return int(task_id) in set(visible_task_ids(db, user_id, role))


def user_is_project_participant(db: Session, user_id: int, project_id: int) -> bool:
    row = _fetchone(
        db,
        "SELECT 1 FROM projet_utilisateur WHERE id_projet = :pid AND id_utilisateur = :uid",
        {"pid": int(project_id), "uid": int(user_id)},
    )
    return bool(row)


def user_can_view_project_document(db: Session, user_id: int, role: str, project_id: int) -> bool:
    return user_can_view_project(db, user_id, role, project_id)


def user_can_delete_document(
    db: Session, user_id: int, role: str, document: dict | Sequence
) -> bool:
    doc = _as_doc_dict(document)
    if is_admin_role(role) or doc.get("id_utilisateur") == int(user_id):
        return True
    if doc.get("id_projet") and user_can_manage_project(db, user_id, role, int(doc["id_projet"])):
        return True
    if doc.get("id_tache") and user_can_contribute_task(db, user_id, role, int(doc["id_tache"])):
        return True
    return False


def _as_doc_dict(document: dict | Sequence) -> dict:
    if isinstance(document, dict):
        return document
    cols = ("id_document", "nom_fichier", "type_mime", "taille_octets", "date_upload",
            "chemin_stockage", "id_utilisateur", "id_projet", "id_tache")
    return dict(zip(cols, document))


def project_participant_ids(db: Session, project_id: int) -> list[int]:
    rows = _fetchall(
        db,
        "SELECT id_utilisateur FROM projet_utilisateur WHERE id_projet = :pid",
        {"pid": int(project_id)},
    )
    return sorted({int(r[0]) for r in rows})


def task_assignee_ids(db: Session, task_id: int) -> list[int]:
    rows = _fetchall(
        db,
        "SELECT id_utilisateur FROM tache_assignee WHERE id_tache = :tid",
        {"tid": int(task_id)},
    )
    return sorted({int(r[0]) for r in rows})


def users_in_org(db: Session, org_id: int, include_admin: bool = True) -> list[tuple]:
    """Utilisateurs actifs rattachés à une organisation (via une équipe).

    Les administrateurs sont inclus si demandé (ils peuvent intervenir partout).
    """
    if include_admin:
        sql = (
            "SELECT DISTINCT u.id_utilisateur, u.prenom, u.nom, u.email, "
            "CASE WHEN e.id_organisation = :oid THEN 1 ELSE 0 END AS dans_org "
            "FROM utilisateur u "
            "LEFT JOIN equipe_membre em ON em.id_utilisateur = u.id_utilisateur "
            "LEFT JOIN equipe e ON e.id_equipe = em.id_equipe "
            "WHERE u.actif = 1 AND (e.id_organisation = :oid OR u.role = 'ADMIN') "
            "ORDER BY u.nom, u.prenom"
        )
    else:
        sql = (
            "SELECT DISTINCT u.id_utilisateur, u.prenom, u.nom, u.email, 1 AS dans_org "
            "FROM utilisateur u "
            "JOIN equipe_membre em ON em.id_utilisateur = u.id_utilisateur "
            "JOIN equipe e ON e.id_equipe = em.id_equipe "
            "WHERE u.actif = 1 AND e.id_organisation = :oid "
            "ORDER BY u.nom, u.prenom"
        )
    return _fetchall(db, sql, {"oid": int(org_id)})


# ---------------------------------------------------------------------------
# Notifications / activités
# ---------------------------------------------------------------------------
def notify_user(db: Session, user_id: int, message: str, type_notification: str = "INFO") -> None:
    _execute(
        db,
        "INSERT INTO notification (id_utilisateur, message, type_notification, statut_lecture) "
        "VALUES (:uid, :msg, :typ, 'NON_LU')",
        {"uid": int(user_id), "msg": message[:2000], "typ": (type_notification or "INFO")[:40]},
    )


def notify_users(
    db: Session,
    user_ids: Iterable[int],
    message: str,
    type_notification: str = "INFO",
    exclude_user_id: int | None = None,
) -> None:
    for uid in sorted({int(u) for u in user_ids}):
        if exclude_user_id is not None and uid == int(exclude_user_id):
            continue
        notify_user(db, uid, message, type_notification)


def log_activity(
    db: Session, task_id: int, user_id: int, type_activity: str, description: str
) -> None:
    if type_activity not in ACTIVITY_TYPES:
        raise ValidationError("Type d'activité invalide.")
    desc = clean_text(description, max_length=5000, required=True)
    _execute(
        db,
        "INSERT INTO activite (id_tache, id_utilisateur, type_activite, description) "
        "VALUES (:tid, :uid, :typ, :desc)",
        {"tid": int(task_id), "uid": int(user_id), "typ": type_activity, "desc": desc},
    )


# ---------------------------------------------------------------------------
# Utilisateurs
# ---------------------------------------------------------------------------
def get_user_by_email(db: Session, email: str):
    return _fetchone(
        db,
        "SELECT id_utilisateur, nom, prenom, email, mot_de_passe_hash, role, actif "
        "FROM utilisateur WHERE email = :email",
        {"email": normalize_email(email)},
    )


def authenticate(db: Session, email: str, password: str):
    row = get_user_by_email(db, email)
    if not row or not int(row[6]):
        return None
    try:
        valid = check_password_hash(row[4], password or "")
    except (ValueError, TypeError):
        valid = False
    return row if valid else None


def create_user(
    db: Session,
    nom: str,
    prenom: str,
    email: str,
    password: str,
    role: str = ROLE_MEMBRE,
    telephone: str | None = None,
) -> int:
    n = clean_text(nom, max_length=100, required=True)
    p = clean_text(prenom, max_length=100, required=True)
    mail = validate_email(email)
    validate_password(password)
    role_value = (role or "").upper()
    if role_value not in VALID_ROLES:
        raise ValidationError("Rôle invalide.")
    if get_user_by_email(db, mail):
        raise ValidationError("Un compte utilise déjà cet email.")
    result = _execute(
        db,
        "INSERT INTO utilisateur (nom, prenom, email, telephone, mot_de_passe_hash, role, actif) "
        "VALUES (:nom, :prenom, :email, :tel, :hash, :role, 1)",
        {
            "nom": n,
            "prenom": p,
            "email": mail,
            "tel": clean_text(telephone, max_length=30),
            "hash": generate_password_hash(password),
            "role": role_value,
        },
    )
    return int(result.lastrowid)


def create_workspace_for_user(
    db: Session,
    user_id: int,
    org_name: str,
    org_type: str = "INSTITUTION_PUBLIQUE",
    org_description: str | None = None,
    team_name: str | None = None,
) -> dict:
    """Crée une organisation + équipe par défaut et rattache l'utilisateur.

    Règle SaaS sûre: autorisé si l'utilisateur n'appartient à aucune organisation.
    Promotion de rôle: MEMBRE -> CHEF_PROJET (jamais ADMIN). Aucun effet sur ADMIN.
    """
    uid = int(user_id)
    if user_org_ids(db, uid):
        raise ValidationError("Vous appartenez déjà à un espace de travail.")
    row = _fetchone(db, "SELECT role, actif FROM utilisateur WHERE id_utilisateur=:uid", {"uid": uid})
    if not row:
        raise ValidationError("Utilisateur introuvable.")
    role, actif = str(row[0]), int(row[1])
    if not actif:
        raise PermissionDenied("Compte inactif.")
    if role not in (ROLE_MEMBRE, ROLE_CHEF):
        # ADMIN sans org: on permet la création mais sans changer le rôle
        pass
    name = clean_text(org_name, max_length=150, required=True)
    if org_type not in ORG_TYPES:
        raise ValidationError("Type d'organisation invalide.")
    team = clean_text(team_name, max_length=150) or f"Équipe principale - {name[:120]}"
    org_res = _execute(
        db,
        "INSERT INTO organisation (nom, type_organisation, description) VALUES (:nom,:typ,:desc)",
        {"nom": name, "typ": org_type, "desc": clean_text(org_description, max_length=5000)},
    )
    org_id = int(org_res.lastrowid)
    team_res = _execute(
        db,
        "INSERT INTO equipe (nom_equipe, description, id_organisation) VALUES (:nom,:desc,:org)",
        {"nom": team, "desc": "Équipe créée automatiquement lors de la création de l'espace.", "org": org_id},
    )
    team_id = int(team_res.lastrowid)
    _execute(db, "INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:eid,:uid)", {"eid": team_id, "uid": uid})
    new_role = role
    if role == ROLE_MEMBRE:
        _execute(db, "UPDATE utilisateur SET role=:role WHERE id_utilisateur=:uid", {"role": ROLE_CHEF, "uid": uid})
        new_role = ROLE_CHEF
    return {"organization_id": org_id, "team_id": team_id, "role": new_role}


def set_user_active(db: Session, user_id: int, active: bool) -> None:
    _execute(
        db,
        "UPDATE utilisateur SET actif = :actif WHERE id_utilisateur = :uid",
        {"actif": 1 if active else 0, "uid": int(user_id)},
    )


def set_user_role(db: Session, user_id: int, role: str) -> None:
    role_value = (role or "").upper()
    if role_value not in VALID_ROLES:
        raise ValidationError("Rôle invalide.")
    _execute(
        db,
        "UPDATE utilisateur SET role = :role WHERE id_utilisateur = :uid",
        {"role": role_value, "uid": int(user_id)},
    )


def reset_user_password(db: Session, user_id: int, new_password: str) -> None:
    validate_password(new_password)
    _execute(
        db,
        "UPDATE utilisateur SET mot_de_passe_hash = :hash WHERE id_utilisateur = :uid",
        {"hash": generate_password_hash(new_password), "uid": int(user_id)},
    )


def change_user_password(db: Session, user_id: int, current_password: str, new_password: str) -> bool:
    row = _fetchone(
        db,
        "SELECT mot_de_passe_hash FROM utilisateur WHERE id_utilisateur = :uid",
        {"uid": int(user_id)},
    )
    if not row or not check_password_hash(row[0], current_password or ""):
        return False
    reset_user_password(db, user_id, new_password)
    return True


# ---------------------------------------------------------------------------
# Documents (stockage en base : compatible hébergement sans disque permanent)
# ---------------------------------------------------------------------------
def _looks_like_executable(data: bytes) -> bool:
    signatures = (
        b"MZ", b"\x7fELF", b"\xca\xfe\xba\xbe", b"\xfe\xed\xfa\xce",
        b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"#!",
    )
    return any(data.startswith(sig) for sig in signatures)


def validate_document(filename: str, data: bytes) -> tuple[str, str]:
    name = sanitize_filename(filename)
    if not name:
        raise ValidationError("Nom de fichier invalide.")
    if not data:
        raise ValidationError("Le fichier est vide.")
    if len(data) > MAX_DOCUMENT_BYTES:
        raise ValidationError("Fichier trop volumineux (16 Mo maximum).")
    suffix = Path(name).suffix.lower()
    if suffix in BLOCKED_EXTENSIONS:
        raise ValidationError(f"Extension non autorisée : {suffix or '(aucune)'}.")
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            "Type de fichier non autorisé. Utilisez un document bureautique, "
            "un PDF, une image, un texte ou une archive."
        )
    if _looks_like_executable(data):
        raise ValidationError("Le contenu du fichier ressemble à un exécutable ou à un script.")
    if suffix == ".pdf" and not data.startswith(b"%PDF-"):
        raise ValidationError("Le fichier PDF est invalide (signature absente).")
    if suffix == ".png" and not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValidationError("Le fichier PNG est invalide.")
    if suffix in (".jpg", ".jpeg") and not data.startswith(b"\xff\xd8\xff"):
        raise ValidationError("Le fichier JPEG est invalide.")
    if suffix == ".gif" and not data.startswith((b"GIF87a", b"GIF89a")):
        raise ValidationError("Le fichier GIF est invalide.")
    if suffix in (".zip", ".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp") and not data.startswith(b"PK\x03\x04"):
        raise ValidationError("Le fichier bureautique ou ZIP est invalide.")
    return name, suffix


def create_document(
    db: Session,
    user_id: int,
    filename: str,
    mime_type: str,
    data: bytes,
    project_id: int | None = None,
    task_id: int | None = None,
) -> int:
    if (project_id is None) == (task_id is None):
        raise ValidationError("Un document doit être rattaché à un projet OU à une tâche.")
    name, suffix = validate_document(filename, data)
    guessed_mime = mimetypes.guess_type(name)[0] or (mime_type or "application/octet-stream")
    result = _execute(
        db,
        "INSERT INTO document (nom_fichier, type_mime, taille_octets, chemin_stockage, "
        "id_utilisateur, id_projet, id_tache) "
        "VALUES (:nom, :mime, :taille, :chemin, :uid, :pid, :tid)",
        {
            "nom": name,
            "mime": str(guessed_mime)[:150],
            "taille": len(data),
            "chemin": f"db://document_blob/{name}",
            "uid": int(user_id),
            "pid": int(project_id) if project_id is not None else None,
            "tid": int(task_id) if task_id is not None else None,
        },
    )
    doc_id = int(result.lastrowid)
    import hashlib

    _execute(
        db,
        "INSERT INTO document_blob (id_document, contenu, sha256) VALUES (:id, :contenu, :sha)",
        {"id": doc_id, "contenu": data, "sha": hashlib.sha256(data).hexdigest()},
    )
    return doc_id


def get_document_blob(db: Session, document_id: int) -> bytes | None:
    row = _fetchone(
        db, "SELECT contenu FROM document_blob WHERE id_document = :id", {"id": int(document_id)}
    )
    if not row or row[0] is None:
        return None
    data = row[0]
    return bytes(data)


def delete_document(db: Session, document_id: int) -> None:
    _execute(db, "DELETE FROM document WHERE id_document = :id", {"id": int(document_id)})


# ---------------------------------------------------------------------------
# Journal d'audit central (append-only logique + chaîne d'intégrité SHA-256)
# ---------------------------------------------------------------------------
def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def _dialect_name(db: Session) -> str:
    bind = getattr(db, "bind", None)
    if bind is None and hasattr(db, "get_bind"):
        try:
            bind = db.get_bind()
        except Exception:
            bind = None
    dialect = getattr(bind, "dialect", None)
    return str(getattr(dialect, "name", "") or "")


def _audit_payload(
    event_id: str,
    user_id: int | None,
    organization_id: int | None,
    action: str,
    category: str,
    entity_type: str | None,
    entity_id: int | None,
    description: str | None,
    old_values: str | None,
    new_values: str | None,
    created_at: datetime,
    status: str,
    failure_reason: str | None,
    prev_hash: str,
) -> str:
    values = (
        event_id,
        "" if user_id is None else str(int(user_id)),
        "" if organization_id is None else str(int(organization_id)),
        action,
        category,
        entity_type or "",
        "" if entity_id is None else str(int(entity_id)),
        description or "",
        old_values or "",
        new_values or "",
        created_at.isoformat(sep=" ") if isinstance(created_at, datetime) else str(created_at),
        status,
        failure_reason or "",
        prev_hash,
    )
    return "|".join(values)


def _json_value(value) -> str | None:
    if value is None:
        return None
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def audit_event(
    db: Session,
    *,
    action: str,
    category: str,
    user_id: int | None = None,
    organization_id: int | None = None,
    entity_type: str | None = None,
    entity_id: int | None = None,
    description: str | None = None,
    old_values=None,
    new_values=None,
    status: str = "SUCCESS",
    failure_reason: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    request_id: str | None = None,
    session_id: str | None = None,
) -> bool:
    """Insère un événement d'audit. Ne commit pas : le commit métier reste maître.

    Retourne False si le journal n'est pas disponible, sans interrompre l'opération
    métier (la disponibilité prime ; l'absence de table est signalée dans les logs).
    """
    try:
        action_value = str(action or "").upper()[:80]
        category_value = str(category or "").upper()[:40]
        if category_value not in AUDIT_CATEGORIES:
            category_value = "SYSTEME"
        status_value = str(status or "SUCCESS").upper()
        if status_value not in AUDIT_STATUSES:
            status_value = "SUCCESS"
        event_id = str(uuid.uuid4())
        created_at = _utcnow()
        old_json = _json_value(old_values)
        new_json = _json_value(new_values)
        lock_sql = "SELECT entry_hash FROM audit_log ORDER BY id DESC LIMIT 1"
        if _dialect_name(db) == "mysql":
            lock_sql += " FOR UPDATE"
        prev_hash = _scalar(db, lock_sql) or ("0" * 64)
        payload = _audit_payload(
            event_id, user_id, organization_id, action_value, category_value,
            entity_type, entity_id, (description or "")[:1000], old_json, new_json,
            created_at, status_value, (failure_reason or "")[:500], str(prev_hash),
        )
        entry_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        _execute(
            db,
            "INSERT INTO audit_log (event_id, user_id, organization_id, action, event_category, "
            "entity_type, entity_id, description, old_values, new_values, created_at, ip_address, "
            "user_agent, request_id, session_id, status, failure_reason, prev_hash, entry_hash) "
            "VALUES (:event_id, :user_id, :org_id, :action, :category, :entity_type, :entity_id, "
            ":description, :old_values, :new_values, :created_at, :ip, :ua, :request_id, :session_id, "
            ":status, :failure, :prev_hash, :entry_hash)",
            {
                "event_id": event_id,
                "user_id": int(user_id) if user_id is not None else None,
                "org_id": int(organization_id) if organization_id is not None else None,
                "action": action_value,
                "category": category_value,
                "entity_type": (entity_type or None),
                "entity_id": int(entity_id) if entity_id is not None else None,
                "description": (description or "")[:1000] or None,
                "old_values": old_json,
                "new_values": new_json,
                "created_at": created_at,
                "ip": (ip_address or "")[:45] or None,
                "ua": (user_agent or "")[:255] or None,
                "request_id": (request_id or "")[:64] or None,
                "session_id": (session_id or "")[:64] or None,
                "status": status_value,
                "failure": (failure_reason or "")[:500] or None,
                "prev_hash": str(prev_hash),
                "entry_hash": entry_hash,
            },
        )
        return True
    except Exception:
        logger.exception("Échec d'écriture du journal d'audit (action=%s)", action)
        return False


def list_audit_logs(
    db: Session,
    *,
    user_id: int | None = None,
    organization_id: int | None = None,
    category: str | None = None,
    action: str | None = None,
    status: str | None = None,
    entity_type: str | None = None,
    entity_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    keyword: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list:
    where, params = _audit_where(
        user_id=user_id, organization_id=organization_id, category=category,
        action=action, status=status, entity_type=entity_type, entity_id=entity_id,
        date_from=date_from, date_to=date_to, keyword=keyword,
    )
    params["limit"] = max(1, min(int(limit), 500))
    params["offset"] = max(0, int(offset))
    sql = (
        "SELECT id, event_id, user_id, organization_id, action, event_category, entity_type, "
        "entity_id, description, old_values, new_values, created_at, ip_address, user_agent, "
        "request_id, session_id, status, failure_reason, prev_hash, entry_hash "
        "FROM audit_log" + where + " ORDER BY id DESC LIMIT :limit OFFSET :offset"
    )
    return _fetchall(db, sql, params)


def count_audit_logs(
    db: Session,
    *,
    user_id: int | None = None,
    organization_id: int | None = None,
    category: str | None = None,
    action: str | None = None,
    status: str | None = None,
    entity_type: str | None = None,
    entity_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    keyword: str | None = None,
) -> int:
    where, params = _audit_where(
        user_id=user_id, organization_id=organization_id, category=category,
        action=action, status=status, entity_type=entity_type, entity_id=entity_id,
        date_from=date_from, date_to=date_to, keyword=keyword,
    )
    return int(_scalar(db, "SELECT COUNT(*) FROM audit_log" + where, params) or 0)


def _audit_where(**filters) -> tuple[str, dict]:
    clauses: list[str] = []
    params: dict = {}
    mapping = {
        "user_id": "user_id = :user_id",
        "organization_id": "organization_id = :organization_id",
        "category": "event_category = :category",
        "action": "action = :action",
        "status": "status = :status",
        "entity_type": "entity_type = :entity_type",
        "entity_id": "entity_id = :entity_id",
    }
    for key, clause in mapping.items():
        value = filters.get(key)
        if value not in (None, "", "TOUS"):
            clauses.append(clause)
            params[key] = int(value) if key in ("user_id", "organization_id", "entity_id") else str(value)
    if filters.get("date_from") is not None:
        clauses.append("created_at >= :date_from")
        params["date_from"] = filters["date_from"]
    if filters.get("date_to") is not None:
        clauses.append("created_at <= :date_to")
        params["date_to"] = filters["date_to"]
    keyword = (filters.get("keyword") or "").strip()
    if keyword:
        clauses.append(
            "(description LIKE :keyword OR action LIKE :keyword "
            "OR entity_type LIKE :keyword OR failure_reason LIKE :keyword)"
        )
        params["keyword"] = f"%{keyword[:100]}%"
    return (" WHERE " + " AND ".join(clauses) if clauses else ""), params


def verify_audit_chain(db: Session, limit: int = 5000) -> dict:
    """Vérifie la chaîne d'intégrité des derniers événements (du plus ancien au plus récent)."""
    rows = _fetchall(
        db,
        "SELECT id, event_id, user_id, organization_id, action, event_category, entity_type, "
        "entity_id, description, old_values, new_values, created_at, status, failure_reason, "
        "prev_hash, entry_hash FROM audit_log ORDER BY id DESC LIMIT :limit",
        {"limit": max(1, min(int(limit), 20000))},
    )
    previous_hash = None
    checked = 0
    for row in reversed(rows):
        checked += 1
        prev_expected = previous_hash if previous_hash is not None else str(row[14] or "")
        payload = _audit_payload(
            row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8],
            row[9], row[10], row[11], row[12], row[13], prev_expected,
        )
        expected = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        if str(row[15]) != expected or (previous_hash is not None and str(row[14]) != previous_hash):
            return {
                "ok": False,
                "checked": checked,
                "broken_at": int(row[0]),
                "message": f"Chaîne d'intégrité rompue à l'événement #{row[0]}.",
            }
        previous_hash = str(row[15])
    return {
        "ok": True,
        "checked": checked,
        "broken_at": None,
        "message": f"Chaîne vérifiée sur {checked} événement(s).",
    }


# ---------------------------------------------------------------------------
# Limitation des tentatives de connexion côté serveur
# ---------------------------------------------------------------------------
def record_login_attempt(db: Session, email: str, success: bool) -> None:
    _execute(
        db,
        "INSERT INTO login_attempt (email, attempted_at, success) VALUES (:email, :at, :ok)",
        {"email": normalize_email(email)[:150], "at": _utcnow(), "ok": 1 if success else 0},
    )


def clear_login_attempts(db: Session, email: str) -> None:
    _execute(db, "DELETE FROM login_attempt WHERE email = :email", {"email": normalize_email(email)[:150]})


def login_is_locked(db: Session, email: str) -> tuple[bool, int, int]:
    """Retourne (verrouillé, secondes restantes, échecs récents)."""
    cutoff = _utcnow() - timedelta(minutes=LOGIN_WINDOW_MINUTES)
    rows = _fetchall(
        db,
        "SELECT attempted_at, success FROM login_attempt "
        "WHERE email = :email AND attempted_at >= :cutoff ORDER BY attempted_at DESC",
        {"email": normalize_email(email)[:150], "cutoff": cutoff},
    )
    failures = sum(1 for row in rows if not int(row[1]))
    if failures < LOGIN_MAX_FAILURES:
        return False, 0, failures
    last_failure = next((row[0] for row in rows if not int(row[1])), None)
    if last_failure is None:
        return False, 0, failures
    if isinstance(last_failure, str):
        try:
            last_failure = datetime.fromisoformat(last_failure)
        except ValueError:
            return False, 0, failures
    unlock_at = last_failure + timedelta(minutes=LOGIN_LOCK_MINUTES)
    remaining = int((unlock_at - _utcnow()).total_seconds())
    if remaining <= 0:
        return False, 0, failures
    return True, remaining, failures


def cleanup_login_attempts(db: Session, days: int = LOGIN_ATTEMPT_RETENTION_DAYS) -> int:
    cutoff = _utcnow() - timedelta(days=max(1, int(days)))
    result = _execute(db, "DELETE FROM login_attempt WHERE attempted_at < :cutoff", {"cutoff": cutoff})
    return int(result.rowcount or 0)


# ---------------------------------------------------------------------------
# Schéma additionnel (migration incrémentale, non destructive)
# ---------------------------------------------------------------------------
DOCUMENT_BLOB_DDL = """
CREATE TABLE IF NOT EXISTS document_blob (
    id_document BIGINT NOT NULL PRIMARY KEY,
    contenu LONGBLOB NOT NULL,
    sha256 CHAR(64) NOT NULL,
    CONSTRAINT fk_docblob_document FOREIGN KEY (id_document)
        REFERENCES document(id_document) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""


def ensure_document_blob_table(db: Session) -> None:
    db.execute(text(DOCUMENT_BLOB_DDL))
    db.commit()


AUDIT_LOG_DDL_MYSQL = """
CREATE TABLE IF NOT EXISTS audit_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    event_id CHAR(36) NOT NULL,
    user_id BIGINT NULL,
    organization_id BIGINT NULL,
    action VARCHAR(80) NOT NULL,
    event_category VARCHAR(40) NOT NULL,
    entity_type VARCHAR(40) NULL,
    entity_id BIGINT NULL,
    description VARCHAR(1000) NULL,
    old_values TEXT NULL,
    new_values TEXT NULL,
    created_at DATETIME NOT NULL,
    ip_address VARCHAR(45) NULL,
    user_agent VARCHAR(255) NULL,
    request_id VARCHAR(64) NULL,
    session_id VARCHAR(64) NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'SUCCESS',
    failure_reason VARCHAR(500) NULL,
    prev_hash CHAR(64) NOT NULL,
    entry_hash CHAR(64) NOT NULL,
    UNIQUE KEY uq_audit_event_id (event_id),
    KEY idx_audit_user_date (user_id, created_at),
    KEY idx_audit_org_date (organization_id, created_at),
    KEY idx_audit_action_date (action, created_at),
    KEY idx_audit_category_date (event_category, created_at),
    KEY idx_audit_entity (entity_type, entity_id),
    KEY idx_audit_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""

LOGIN_ATTEMPT_DDL_MYSQL = """
CREATE TABLE IF NOT EXISTS login_attempt (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(150) NOT NULL,
    attempted_at DATETIME NOT NULL,
    success TINYINT(1) NOT NULL DEFAULT 0,
    KEY idx_login_email_date (email, attempted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""

AUDIT_LOG_DDL_SQLITE = """
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL UNIQUE,
    user_id INTEGER NULL,
    organization_id INTEGER NULL,
    action TEXT NOT NULL,
    event_category TEXT NOT NULL,
    entity_type TEXT NULL,
    entity_id INTEGER NULL,
    description TEXT NULL,
    old_values TEXT NULL,
    new_values TEXT NULL,
    created_at TEXT NOT NULL,
    ip_address TEXT NULL,
    user_agent TEXT NULL,
    request_id TEXT NULL,
    session_id TEXT NULL,
    status TEXT NOT NULL DEFAULT 'SUCCESS',
    failure_reason TEXT NULL,
    prev_hash TEXT NOT NULL,
    entry_hash TEXT NOT NULL
)
"""

AUDIT_LOG_INDEXES_SQLITE = (
    "CREATE INDEX IF NOT EXISTS idx_audit_user_date ON audit_log(user_id, created_at)",
    "CREATE INDEX IF NOT EXISTS idx_audit_org_date ON audit_log(organization_id, created_at)",
    "CREATE INDEX IF NOT EXISTS idx_audit_action_date ON audit_log(action, created_at)",
    "CREATE INDEX IF NOT EXISTS idx_audit_category_date ON audit_log(event_category, created_at)",
    "CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit_log(entity_type, entity_id)",
    "CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at)",
)

LOGIN_ATTEMPT_DDL_SQLITE = """
CREATE TABLE IF NOT EXISTS login_attempt (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL,
    attempted_at TEXT NOT NULL,
    success INTEGER NOT NULL DEFAULT 0
)
"""


def ensure_audit_tables(db: Session) -> None:
    """Crée le journal d'audit et le suivi des tentatives (idempotent, non destructif)."""
    dialect = _dialect_name(db)
    if dialect == "mysql":
        db.execute(text(AUDIT_LOG_DDL_MYSQL))
        db.execute(text(LOGIN_ATTEMPT_DDL_MYSQL))
    else:
        db.execute(text(AUDIT_LOG_DDL_SQLITE))
        for statement in AUDIT_LOG_INDEXES_SQLITE:
            db.execute(text(statement))
        db.execute(text(LOGIN_ATTEMPT_DDL_SQLITE))
        db.execute(text("CREATE INDEX IF NOT EXISTS idx_login_email_date ON login_attempt(email, attempted_at)"))
    db.commit()
