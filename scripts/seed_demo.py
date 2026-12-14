#!/usr/bin/env python3
"""Crée un jeu de données de démonstration idempotent dans la base FreeDB.

Usage :
    python scripts/seed_demo.py
    ROTATE_ADMIN=1 RESET_DEMO_PASSWORDS=1 python scripts/seed_demo.py

Les mots de passe sont lus/créés dans `.env` (jamais affichés en clair dans les
rapports, jamais commités) :
    ADMIN_PASSWORD, DEMO_PASSWORD
"""
from __future__ import annotations

import os
import secrets
import string
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv, set_key  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import services as svc  # noqa: E402

ENV_PATH = ROOT / ".env"
load_dotenv(ENV_PATH)


def generate_password(length: int = 18) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#%&*+-_"
    while True:
        pwd = "".join(secrets.choice(alphabet) for _ in range(length))
        if any(c.islower() for c in pwd) and any(c.isupper() for c in pwd) and any(c.isdigit() for c in pwd):
            return pwd


def ensure_credential(key: str) -> str:
    value = os.environ.get(key, "").strip()
    if not value:
        value = generate_password()
        if ENV_PATH.exists():
            set_key(str(ENV_PATH), key, value, quote_mode="never")
        os.environ[key] = value
        print(f"[secret] {key} généré et enregistré dans .env (non affiché).")
    return value


def first(db, sql: str, params: dict | None = None):
    return db.execute(text(sql), params or {}).fetchone()


def get_or_create_org(db, nom: str, type_org: str, description: str, email: str) -> int:
    row = first(db, "SELECT id_organisation FROM organisation WHERE nom=:nom", {"nom": nom})
    if row:
        return int(row[0])
    result = db.execute(
        text(
            "INSERT INTO organisation (nom, type_organisation, description, email) "
            "VALUES (:nom, :type, :desc, :email)"
        ),
        {"nom": nom, "type": type_org, "desc": description, "email": email},
    )
    return int(result.lastrowid)


def get_or_create_team(db, nom: str, org_id: int, description: str) -> int:
    row = first(
        db,
        "SELECT id_equipe FROM equipe WHERE nom_equipe=:nom AND id_organisation=:org",
        {"nom": nom, "org": org_id},
    )
    if row:
        return int(row[0])
    result = db.execute(
        text("INSERT INTO equipe (nom_equipe, description, id_organisation) VALUES (:nom, :desc, :org)"),
        {"nom": nom, "desc": description, "org": org_id},
    )
    return int(result.lastrowid)


def get_or_create_user(
    db, email: str, nom: str, prenom: str, role: str, password: str, telephone: str | None = None,
    reset_password: bool = False,
) -> int:
    row = svc.get_user_by_email(db, email)
    if row:
        user_id = int(row[0])
        svc.set_user_role(db, user_id, role)
        svc.set_user_active(db, user_id, True)
        if reset_password:
            svc.reset_user_password(db, user_id, password)
        return user_id
    return svc.create_user(db, nom, prenom, email, password, role=role, telephone=telephone)


def add_member(db, team_id: int, user_id: int) -> None:
    exists = first(
        db,
        "SELECT 1 FROM equipe_membre WHERE id_equipe=:eid AND id_utilisateur=:uid",
        {"eid": team_id, "uid": user_id},
    )
    if not exists:
        db.execute(
            text("INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:eid, :uid)"),
            {"eid": team_id, "uid": user_id},
        )


def get_or_create_project(
    db, titre: str, team_id: int, description: str, budget: float,
    date_debut: date, date_fin: date, statut: str, priorite: str,
) -> int:
    row = first(db, "SELECT id_projet FROM projet WHERE titre=:titre", {"titre": titre})
    if row:
        return int(row[0])
    result = db.execute(
        text(
            "INSERT INTO projet (titre, description, budget_alloue, date_debut, date_fin_prevue, "
            "statut, priorite, id_equipe) "
            "VALUES (:titre, :desc, :budget, :d1, :d2, :statut, :prio, :team)"
        ),
        {
            "titre": titre, "desc": description, "budget": budget, "d1": date_debut,
            "d2": date_fin, "statut": statut, "prio": priorite, "team": team_id,
        },
    )
    return int(result.lastrowid)


def add_participant(db, project_id: int, user_id: int, role: str) -> None:
    exists = first(
        db,
        "SELECT 1 FROM projet_utilisateur WHERE id_projet=:pid AND id_utilisateur=:uid",
        {"pid": project_id, "uid": user_id},
    )
    if not exists:
        db.execute(
            text(
                "INSERT INTO projet_utilisateur (id_projet, id_utilisateur, role_projet) "
                "VALUES (:pid, :uid, :role)"
            ),
            {"pid": project_id, "uid": user_id, "role": role},
        )


def get_or_create_task(
    db, projet_id: int, titre: str, description: str, d1: date, d2: date,
    avancement: int, statut: str, priorite: str,
) -> int:
    row = first(
        db,
        "SELECT id_tache FROM tache WHERE titre=:titre AND id_projet=:pid",
        {"titre": titre, "pid": projet_id},
    )
    if row:
        return int(row[0])
    result = db.execute(
        text(
            "INSERT INTO tache (titre, description, date_debut_prevue, date_fin_prevue, "
            "avancement, statut, priorite, id_projet) "
            "VALUES (:titre, :desc, :d1, :d2, :av, :statut, :prio, :pid)"
        ),
        {
            "titre": titre, "desc": description, "d1": d1, "d2": d2, "av": avancement,
            "statut": statut, "prio": priorite, "pid": projet_id,
        },
    )
    return int(result.lastrowid)


def assign(db, task_id: int, user_id: int) -> None:
    exists = first(
        db,
        "SELECT 1 FROM tache_assignee WHERE id_tache=:tid AND id_utilisateur=:uid",
        {"tid": task_id, "uid": user_id},
    )
    if not exists:
        db.execute(
            text("INSERT INTO tache_assignee (id_tache, id_utilisateur) VALUES (:tid, :uid)"),
            {"tid": task_id, "uid": user_id},
        )


def add_activity_if_empty(db, task_id: int, author_id: int, type_activity: str, description: str) -> None:
    exists = first(
        db,
        "SELECT 1 FROM activite WHERE id_tache=:tid AND description=:desc",
        {"tid": task_id, "desc": description},
    )
    if not exists:
        svc.log_activity(db, task_id, author_id, type_activity, description)


def add_notification_if_empty(db, user_id: int, message: str, type_notification: str) -> None:
    exists = first(
        db,
        "SELECT 1 FROM notification WHERE id_utilisateur=:uid AND message=:msg",
        {"uid": user_id, "msg": message},
    )
    if not exists:
        svc.notify_user(db, user_id, message, type_notification)


def add_document_if_empty(
    db, user_id: int, name: str, content: str, project_id: int | None = None, task_id: int | None = None
) -> None:
    if project_id is not None:
        exists = first(
            db,
            "SELECT 1 FROM document WHERE nom_fichier=:nom AND id_projet=:pid",
            {"nom": name, "pid": project_id},
        )
    else:
        exists = first(
            db,
            "SELECT 1 FROM document WHERE nom_fichier=:nom AND id_tache=:tid",
            {"nom": name, "tid": task_id},
        )
    if exists:
        return
    svc.create_document(
        db, user_id, name, "text/plain; charset=utf-8", content.encode("utf-8"),
        project_id=project_id, task_id=task_id,
    )


def main() -> None:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL absent : configurez .env avant de lancer le seed.")
    engine = create_engine(svc.normalize_database_url(database_url), pool_pre_ping=True)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        svc.ensure_document_blob_table(db)
        admin_pwd = ensure_credential("ADMIN_PASSWORD")
        demo_pwd = ensure_credential("DEMO_PASSWORD")
        rotate_admin = os.environ.get("ROTATE_ADMIN", "0") == "1"
        reset_demo = os.environ.get("RESET_DEMO_PASSWORDS", "0") == "1"

        admin_id = get_or_create_user(
            db, "admin@example.com", "Admin", "Plateforme", svc.ROLE_ADMIN,
            admin_pwd, telephone="+221700000001", reset_password=rotate_admin,
        )
        chef_id = get_or_create_user(
            db, "chef@example.com", "Diop", "Awa", svc.ROLE_CHEF,
            demo_pwd, telephone="+221700000002", reset_password=reset_demo,
        )
        membre_id = get_or_create_user(
            db, "membre@example.com", "Fall", "Moussa", svc.ROLE_MEMBRE,
            demo_pwd, telephone="+221700000003", reset_password=reset_demo,
        )
        multi_id = get_or_create_user(
            db, "multi@example.com", "Ndiaye", "Fatou", svc.ROLE_MEMBRE,
            demo_pwd, telephone="+221700000004", reset_password=reset_demo,
        )
        chef_ong_id = get_or_create_user(
            db, "chef.ong@example.com", "Mendy", "Jean", svc.ROLE_CHEF,
            demo_pwd, telephone="+221700000005", reset_password=reset_demo,
        )
        membre_ong_id = get_or_create_user(
            db, "membre.ong@example.com", "Ba", "Aïssatou", svc.ROLE_MEMBRE,
            demo_pwd, telephone="+221700000006", reset_password=reset_demo,
        )

        etat_id = get_or_create_org(
            db,
            "Ministère du Numérique et de la Digitalisation",
            "INSTITUTION_PUBLIQUE",
            "Institution publique pilote de la plateforme nationale.",
            "contact@numerique.gouv.sn",
        )
        ong_id = get_or_create_org(
            db,
            "ONG Espoir Numérique",
            "ONG",
            "Organisation partenaire intervenant sur les territoires.",
            "contact@espoir-numerique.org",
        )

        team_digital = get_or_create_team(
            db, "Équipe Transformation Digitale", etat_id,
            "Conception et développement de la plateforme nationale.",
        )
        team_suivi = get_or_create_team(
            db, "Équipe Suivi & Évaluation", etat_id,
            "Indicateurs, rapports et évaluation des projets.",
        )
        team_terrain = get_or_create_team(
            db, "Équipe Terrain ONG", ong_id,
            "Collecte de données et animation communautaire.",
        )

        for team, users in (
            (team_digital, [chef_id, membre_id, multi_id]),
            (team_suivi, [chef_id, multi_id]),
            (team_terrain, [chef_ong_id, membre_ong_id, multi_id]),
        ):
            for user_id in users:
                add_member(db, team, user_id)

        today = date.today()
        p1 = get_or_create_project(
            db, "Plateforme nationale de gestion des projets", team_digital,
            "Conception et déploiement de la plateforme collaborative multi-organisations.",
            25_000_000, today - timedelta(days=60), today + timedelta(days=120),
            "EN_COURS", "HAUTE",
        )
        p2 = get_or_create_project(
            db, "Tableau de bord décisionnel", team_suivi,
            "Indicateurs consolidés pour le pilotage des projets.",
            8_500_000, today - timedelta(days=20), today + timedelta(days=60),
            "EN_PLANIFICATION", "MOYENNE",
        )
        p3 = get_or_create_project(
            db, "Programme d'inclusion numérique", team_terrain,
            "Ateliers et collecte de données dans les communautés partenaires.",
            12_000_000, today - timedelta(days=30), today + timedelta(days=90),
            "EN_COURS", "HAUTE",
        )

        for pid, participants in (
            (p1, [(chef_id, "CHEF_PROJET"), (membre_id, "MEMBRE"), (multi_id, "MEMBRE")]),
            (p2, [(chef_id, "CHEF_PROJET"), (multi_id, "MEMBRE")]),
            (p3, [(chef_ong_id, "CHEF_PROJET"), (membre_ong_id, "MEMBRE"), (multi_id, "MEMBRE")]),
        ):
            for user_id, project_role in participants:
                add_participant(db, pid, user_id, project_role)

        t1 = get_or_create_task(
            db, p1, "Analyse des besoins et règles de gestion",
            "Entretiens, analyse fonctionnelle et règles de gestion.",
            today - timedelta(days=55), today - timedelta(days=10),
            100, "TERMINE", "HAUTE",
        )
        t2 = get_or_create_task(
            db, p1, "MCD / MLD / MPD",
            "Modélisation conceptuelle, logique et physique des données.",
            today - timedelta(days=40), today + timedelta(days=10),
            70, "EN_COURS", "HAUTE",
        )
        t3 = get_or_create_task(
            db, p1, "Développement de l'application web",
            "Implémentation Flask/Streamlit, RBAC et interface.",
            today - timedelta(days=20), today + timedelta(days=45),
            25, "EN_COURS", "HAUTE",
        )
        t4 = get_or_create_task(
            db, p1, "Tests et recette utilisateur",
            "Tests unitaires, intégration et recette avec les parties prenantes.",
            today, today + timedelta(days=70),
            0, "A_FAIRE", "MOYENNE",
        )
        t5 = get_or_create_task(
            db, p2, "Définition des indicateurs",
            "Indicateurs de suivi et règles de consolidation.",
            today - timedelta(days=15), today + timedelta(days=15),
            40, "EN_COURS", "MOYENNE",
        )
        t6 = get_or_create_task(
            db, p2, "Maquette du tableau de bord",
            "Conception des écrans de pilotage.",
            today - timedelta(days=10), today - timedelta(days=3),
            0, "A_FAIRE", "BASSE",
        )
        t7 = get_or_create_task(
            db, p3, "Collecte des données terrain",
            "Enquêtes et entretiens dans les zones d'intervention.",
            today - timedelta(days=20), today + timedelta(days=20),
            50, "EN_COURS", "HAUTE",
        )
        t8 = get_or_create_task(
            db, p3, "Atelier de restitution",
            "Restitution des résultats aux communautés.",
            today - timedelta(days=5), today + timedelta(days=35),
            0, "BLOQUE", "MOYENNE",
        )

        for task_id, user_ids in (
            (t1, [membre_id]),
            (t2, [membre_id, multi_id]),
            (t3, [chef_id]),
            (t5, [multi_id]),
            (t7, [membre_ong_id]),
            (t8, [membre_ong_id]),
        ):
            for user_id in user_ids:
                assign(db, task_id, user_id)

        add_activity_if_empty(db, t1, chef_id, "CREATION", "Création de la tâche d'analyse des besoins.")
        add_activity_if_empty(
            db, t1, membre_id, "COMMENTAIRE",
            "Analyse validée avec les parties prenantes ; compte rendu disponible.",
        )
        add_activity_if_empty(
            db, t1, membre_id, "MISE_A_JOUR_STATUT", "Tâche marquée terminée (100 %).",
        )
        add_activity_if_empty(
            db, t2, multi_id, "COMMENTAIRE",
            "Le MCD et le MLD sont relus ; reste la justification des index.",
        )
        add_activity_if_empty(
            db, t7, membre_ong_id, "COMMENTAIRE",
            "Deux zones déjà couvertes, une troisième planifiée la semaine prochaine.",
        )

        add_notification_if_empty(
            db, chef_id, "La tâche « Analyse des besoins et règles de gestion » est terminée.", "TACHE",
        )
        add_notification_if_empty(
            db, membre_id, "Vous êtes affecté à la tâche « MCD / MLD / MPD ».", "AFFECTATION",
        )
        add_notification_if_empty(
            db, multi_id, "Nouveau commentaire sur la tâche « MCD / MLD / MPD ».", "COMMENTAIRE",
        )
        add_notification_if_empty(
            db, chef_ong_id, "La tâche « Atelier de restitution » est bloquée.", "TACHE",
        )

        add_document_if_empty(
            db, chef_id, "compte_rendu_cadrage.txt",
            "Compte rendu de cadrage — Plateforme nationale de gestion des projets.\n"
            "Participants : Ministère, ONG Espoir Numérique.\n"
            "Décisions : architecture multi-organisations, RBAC, documents persistants.\n",
            project_id=p1,
        )
        add_document_if_empty(
            db, membre_id, "specifications_fonctionnelles.txt",
            "Spécifications fonctionnelles — MCD/MLD/MPD, RBAC, tâches, documents.\n",
            task_id=t2,
        )
        add_activity_if_empty(
            db, t2, membre_id, "AJOUT_DOCUMENT",
            "Ajout du document « specifications_fonctionnelles.txt ».",
        )

        db.commit()
        print("Seed terminé : organisations, équipes, utilisateurs, projets, tâches, activités, notifications, documents.")
        print("Comptes : admin@example.com (ADMIN), chef@example.com (CHEF_PROJET),")
        print("          membre@example.com (MEMBRE), multi@example.com (MEMBRE multi-org),")
        print("          chef.ong@example.com (CHEF_PROJET), membre.ong@example.com (MEMBRE).")
        print("Mots de passe : voir ADMIN_PASSWORD / DEMO_PASSWORD dans .env (non affichés).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
