"""Fixtures pytest : application Flask, base SQLite isolée, jeu de données RBAC."""
from __future__ import annotations

import os
import sqlite3
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# SQLite ne connaît pas nativement les objets date/datetime passés en SQL brut.
sqlite3.register_adapter(date, lambda d: d.isoformat())
sqlite3.register_adapter(datetime, lambda dt: dt.isoformat(" "))

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret")

from sqlalchemy import create_engine, event, text  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

import services as svc  # noqa: E402
from app import create_app, db as flask_db  # noqa: E402

SCHEMA_PATH = Path(__file__).with_name("schema_sqlite.sql")
TEST_PASSWORD = "TestPass123!"


@pytest.fixture
def app():
    application = create_app()
    application.config.update(TESTING=True)
    with application.app_context():
        flask_db.create_all()
        yield application
        flask_db.session.remove()
        flask_db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _create_sqlite_engine(path: Path):
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _record):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    raw = engine.raw_connection()
    try:
        raw.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        raw.commit()
    finally:
        raw.close()
    return engine


def _seed_base(db) -> dict:
    today = date.today()
    ids: dict = {}
    for key, nom, kind in (
        ("org_a", "Organisation A", "INSTITUTION_PUBLIQUE"),
        ("org_b", "Organisation B", "ONG"),
    ):
        res = db.execute(
            text(
                "INSERT INTO organisation (nom, type_organisation, description) "
                "VALUES (:nom, :type, :desc)"
            ),
            {"nom": nom, "type": kind, "desc": nom},
        )
        ids[key] = int(res.lastrowid)

    users = (
        ("admin", "Admin", "Global", "admin@test.local", svc.ROLE_ADMIN),
        ("chef_a", "Chef", "Alpha", "chef.a@test.local", svc.ROLE_CHEF),
        ("member_a", "Membre", "Alpha", "member.a@test.local", svc.ROLE_MEMBRE),
        ("chef_b", "Chef", "Beta", "chef.b@test.local", svc.ROLE_CHEF),
        ("member_b", "Membre", "Beta", "member.b@test.local", svc.ROLE_MEMBRE),
        ("multi", "Multi", "Org", "multi@test.local", svc.ROLE_MEMBRE),
        ("external", "Externe", "Projet", "external@test.local", svc.ROLE_MEMBRE),
        ("project_chef", "Chef", "Projet", "project.chef@test.local", svc.ROLE_MEMBRE),
        ("inactive", "Inactif", "Compte", "inactive@test.local", svc.ROLE_MEMBRE),
    )
    for key, nom, prenom, email, role in users:
        ids[key] = svc.create_user(db, nom, prenom, email, TEST_PASSWORD, role=role)
    svc.set_user_active(db, ids["inactive"], False)

    for key, nom, org in (
        ("team_a", "Équipe A", "org_a"),
        ("team_b", "Équipe B", "org_b"),
    ):
        res = db.execute(
            text("INSERT INTO equipe (nom_equipe, description, id_organisation) VALUES (:n, :d, :o)"),
            {"n": nom, "d": nom, "o": ids[org]},
        )
        ids[key] = int(res.lastrowid)

    for team_key, user_key in (
        ("team_a", "chef_a"),
        ("team_a", "member_a"),
        ("team_a", "multi"),
        ("team_b", "chef_b"),
        ("team_b", "member_b"),
        ("team_b", "multi"),
    ):
        db.execute(
            text("INSERT INTO equipe_membre (id_equipe, id_utilisateur) VALUES (:e, :u)"),
            {"e": ids[team_key], "u": ids[user_key]},
        )

    for key, titre, team, d1, d2 in (
        ("proj_a", "Projet A", "team_a", today - timedelta(days=20), today + timedelta(days=30)),
        ("proj_b", "Projet B", "team_b", today - timedelta(days=10), today + timedelta(days=40)),
    ):
        res = db.execute(
            text(
                "INSERT INTO projet (titre, description, budget_alloue, date_debut, date_fin_prevue, "
                "statut, priorite, id_equipe) VALUES (:t, :d, 1000, :d1, :d2, 'EN_COURS', 'MOYENNE', :e)"
            ),
            {"t": titre, "d": titre, "d1": d1, "d2": d2, "e": ids[team]},
        )
        ids[key] = int(res.lastrowid)

    for key, task, project, statut in (
        ("task_a", "Tâche A", "proj_a", "EN_COURS"),
        ("task_b", "Tâche B", "proj_b", "A_FAIRE"),
    ):
        res = db.execute(
            text(
                "INSERT INTO tache (titre, description, date_debut_prevue, date_fin_prevue, "
                "avancement, statut, priorite, id_projet) "
                "VALUES (:t, :d, :d1, :d2, 10, :s, 'MOYENNE', :p)"
            ),
            {
                "t": task, "d": task, "d1": today - timedelta(days=5),
                "d2": today + timedelta(days=10), "s": statut, "p": ids[project],
            },
        )
        ids[key] = int(res.lastrowid)

    for project_key, user_key, role in (
        ("proj_a", "chef_a", "CHEF_PROJET"),
        ("proj_a", "member_a", "MEMBRE"),
        ("proj_a", "project_chef", "CHEF_PROJET"),
        ("proj_b", "chef_b", "CHEF_PROJET"),
        ("proj_b", "member_b", "MEMBRE"),
        ("proj_b", "external", "MEMBRE"),
        ("proj_b", "multi", "MEMBRE"),
    ):
        db.execute(
            text(
                "INSERT INTO projet_utilisateur (id_projet, id_utilisateur, role_projet) "
                "VALUES (:p, :u, :r)"
            ),
            {"p": ids[project_key], "u": ids[user_key], "r": role},
        )

    for task_key, user_key in (("task_a", "member_a"), ("task_b", "member_b")):
        db.execute(
            text("INSERT INTO tache_assignee (id_tache, id_utilisateur) VALUES (:t, :u)"),
            {"t": ids[task_key], "u": ids[user_key]},
        )
    return ids


@pytest.fixture
def seeded(tmp_path, monkeypatch):
    db_path = tmp_path / "bd1_test.db"
    engine = _create_sqlite_engine(db_path)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        ids = _seed_base(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    payload = {"engine": engine, "Session": Session, "url": f"sqlite:///{db_path}", "password": TEST_PASSWORD}
    payload.update(ids)
    yield payload
    engine.dispose()
