"""Tests d'intégration MySQL réels (base de test dédiée uniquement).

Exécution :
    TEST_MYSQL_URL='mysql+pymysql://root:...@127.0.0.1:3307/bd1_test' pytest tests/test_mysql_integration.py
Le nom de base doit se terminer par `_test` : aucune base de production n'est touchée.
"""
from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import services as svc

ROOT = Path(__file__).resolve().parents[1]
MYSQL_URL = os.environ.get("TEST_MYSQL_URL", "").strip()


def _execute_mysql_script(engine, script: str) -> None:
    with engine.begin() as conn:
        for raw in script.split(";\n"):
            stmt = raw.strip()
            if stmt and not all(line.strip().startswith("--") for line in stmt.splitlines() if line.strip()):
                conn.exec_driver_sql(stmt)


@pytest.fixture(scope="module")
def mysql_engine():
    if not MYSQL_URL:
        pytest.skip("TEST_MYSQL_URL non défini")
    engine = create_engine(MYSQL_URL, pool_pre_ping=True)
    if not engine.url.database or not engine.url.database.endswith("_test"):
        pytest.skip("Sécurité : la base de test doit se terminer par _test")
    schema = (ROOT / "LIVRABLES_BD1" / "06_SQL" / "schema_mysql.sql").read_text(encoding="utf-8")
    _execute_mysql_script(engine, schema)
    with engine.begin() as conn:
        conn.exec_driver_sql(svc.DOCUMENT_BLOB_DDL)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def mysql_seed(mysql_engine):
    Session = sessionmaker(bind=mysql_engine)
    db = Session()
    try:
        org_a = int(db.execute(
            text("INSERT INTO organisation (nom, type_organisation) VALUES ('Org A', 'ONG')")
        ).lastrowid)
        org_b = int(db.execute(
            text("INSERT INTO organisation (nom, type_organisation) VALUES ('Org B', 'INSTITUTION_PUBLIQUE')")
        ).lastrowid)
        admin = svc.create_user(db, "Admin", "MySQL", "admin@mysql.test", "TestPass123!", svc.ROLE_ADMIN)
        chef = svc.create_user(db, "Chef", "MySQL", "chef@mysql.test", "TestPass123!", svc.ROLE_CHEF)
        member = svc.create_user(db, "Member", "MySQL", "member@mysql.test", "TestPass123!", svc.ROLE_MEMBRE)
        team_a = int(db.execute(
            text("INSERT INTO equipe (nom_equipe, id_organisation) VALUES ('Team A', :o)"),
            {"o": org_a},
        ).lastrowid)
        team_b = int(db.execute(
            text("INSERT INTO equipe (nom_equipe, id_organisation) VALUES ('Team B', :o)"),
            {"o": org_b},
        ).lastrowid)
        db.execute(text("INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:e, :u)"), {"e": team_a, "u": chef})
        db.execute(text("INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:e, :u)"), {"e": team_a, "u": member})
        db.execute(text("INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:e, :u)"), {"e": team_b, "u": admin})
        today = date.today()
        proj_a = int(db.execute(
            text(
                "INSERT INTO projet (titre, description, budget_alloue, date_debut, date_fin_prevue, "
                "statut, priorite, id_equipe) VALUES ('Projet A', 'A', 1000, :d1, :d2, 'EN_COURS', 'MOYENNE', :e)"
            ),
            {"d1": today, "d2": today + timedelta(days=10), "e": team_a},
        ).lastrowid)
        proj_b = int(db.execute(
            text(
                "INSERT INTO projet (titre, description, budget_alloue, date_debut, date_fin_prevue, "
                "statut, priorite, id_equipe) VALUES ('Projet B', 'B', 1000, :d1, :d2, 'EN_COURS', 'MOYENNE', :e)"
            ),
            {"d1": today, "d2": today + timedelta(days=10), "e": team_b},
        ).lastrowid)
        task_a = int(db.execute(
            text(
                "INSERT INTO tache (titre, description, date_debut_prevue, date_fin_prevue, avancement, "
                "statut, priorite, id_projet) VALUES ('Tâche A', 'A', :d1, :d2, 10, 'EN_COURS', 'MOYENNE', :p)"
            ),
            {"d1": today, "d2": today + timedelta(days=5), "p": proj_a},
        ).lastrowid)
        db.execute(
            text("INSERT INTO projet_utilisateur (id_projet, id_utilisateur, role_projet) VALUES (:p, :u, 'CHEF_PROJET')"),
            {"p": proj_a, "u": chef},
        )
        db.execute(
            text("INSERT INTO tache_assignee (id_tache, id_utilisateur) VALUES (:t, :u)"),
            {"t": task_a, "u": member},
        )
        db.commit()
        yield {
            "Session": Session, "org_a": org_a, "org_b": org_b, "admin": admin,
            "chef": chef, "member": member, "team_a": team_a, "team_b": team_b,
            "proj_a": proj_a, "proj_b": proj_b, "task_a": task_a,
        }
    finally:
        db.close()


def test_mysql_rbac_and_isolation(mysql_seed):
    db = mysql_seed["Session"]()
    try:
        assert svc.user_org_ids(db, mysql_seed["member"]) == [mysql_seed["org_a"]]
        assert svc.visible_project_ids(db, mysql_seed["member"], svc.ROLE_MEMBRE) == [mysql_seed["proj_a"]]
        assert svc.visible_project_ids(db, mysql_seed["admin"], svc.ROLE_ADMIN) == [
            mysql_seed["proj_a"], mysql_seed["proj_b"]
        ]
        assert svc.user_can_manage_project(db, mysql_seed["chef"], svc.ROLE_CHEF, mysql_seed["proj_a"])
        assert not svc.user_can_manage_project(db, mysql_seed["chef"], svc.ROLE_CHEF, mysql_seed["proj_b"])
        assert svc.user_can_contribute_task(db, mysql_seed["member"], svc.ROLE_MEMBRE, mysql_seed["task_a"])
    finally:
        db.close()


def test_mysql_document_blob_roundtrip(mysql_seed):
    db = mysql_seed["Session"]()
    try:
        payload = b"Document MySQL LONGBLOB \x00\x01\x02"
        doc_id = svc.create_document(
            db, mysql_seed["member"], "mysql_test.bin", "application/octet-stream",
            payload, task_id=mysql_seed["task_a"],
        )
        db.commit()
        assert svc.get_document_blob(db, doc_id) == payload
        row = db.execute(
            text("SELECT taille_octets, id_tache, chemin_stockage FROM document WHERE id_document=:id"),
            {"id": doc_id},
        ).fetchone()
        assert int(row[0]) == len(payload)
        assert int(row[1]) == mysql_seed["task_a"]
        assert str(row[2]).startswith("db://")
        svc.delete_document(db, doc_id)
        db.commit()
        assert svc.get_document_blob(db, doc_id) is None
    finally:
        db.close()


def test_mysql_authentication_and_dates(mysql_seed):
    db = mysql_seed["Session"]()
    try:
        assert svc.authenticate(db, "member@mysql.test", "TestPass123!") is not None
        user_id = svc.create_user(db, "Date", "Test", "date@mysql.test", "TestPass123!")
        svc.notify_user(db, user_id, "Message MySQL", "INFO")
        svc.log_activity(db, mysql_seed["task_a"], user_id, "COMMENTAIRE", "Activité MySQL")
        db.commit()
        assert db.execute(
            text("SELECT COUNT(*) FROM notification WHERE id_utilisateur=:u"), {"u": user_id}
        ).scalar() == 1
        assert db.execute(
            text("SELECT COUNT(*) FROM activite WHERE id_utilisateur=:u"), {"u": user_id}
        ).scalar() == 1
    finally:
        db.close()
