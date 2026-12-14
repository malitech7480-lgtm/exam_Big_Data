"""Services métier partagés (RBAC, périmètres, utilisateurs, documents, notifications).

Ce module ne dépend pas de Flask ni de Streamlit : il est utilisable depuis
l'application Streamlit, les scripts de maintenance et les tests pytest.
Toutes les requêtes sont paramétrées (pas de concaténation de valeurs
utilisateur) ; les rares fragments SQL dynamiques ne contiennent que des
identifiants entiers issus de la base.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, Sequence

from sqlalchemy import text
from sqlalchemy.orm import Session
from werkzeug.security import check_password_hash, generate_password_hash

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
}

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
    name, _suffix = validate_document(filename, data)
    result = _execute(
        db,
        "INSERT INTO document (nom_fichier, type_mime, taille_octets, chemin_stockage, "
        "id_utilisateur, id_projet, id_tache) "
        "VALUES (:nom, :mime, :taille, :chemin, :uid, :pid, :tid)",
        {
            "nom": name,
            "mime": (mime_type or "application/octet-stream")[:150],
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
