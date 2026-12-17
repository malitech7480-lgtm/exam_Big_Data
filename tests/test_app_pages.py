"""Tests de l'interface Streamlit (AppTest) : login, navigation, isolation d'affichage."""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _app_test():
    from streamlit.testing.v1 import AppTest

    return AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30)


def _login(at, email: str, password: str):
    at.run()
    assert at.text_input
    at.text_input[0].set_value(email)
    at.text_input[1].set_value(password)
    at.button[0].click().run()
    return at


def test_login_page_and_bad_password(seeded):
    at = _app_test()
    at.run()
    assert not at.exception
    assert at.text_input
    at.text_input[0].set_value("member.a@test.local")
    at.text_input[1].set_value("mauvais-mot-de-passe")
    at.button[0].click().run()
    assert any("Identifiants invalides" in str(e.value) for e in at.error)


def test_admin_pages_load(seeded):
    at = _login(_app_test(), "admin@test.local", seeded["password"])
    assert not at.exception
    menu = at.sidebar.radio[0].options
    assert "Organisations" in menu
    assert "Utilisateurs (admin)" in menu
    for page in ("Tableau de bord", "Projets", "Tâches", "Documents", "Utilisateurs (admin)"):
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, (page, [str(e.value) for e in at.exception])
        assert at.title


def test_member_pages_load_and_org_isolation(seeded):
    at = _login(_app_test(), "member.a@test.local", seeded["password"])
    assert not at.exception
    menu = at.sidebar.radio[0].options
    assert "Organisations" not in menu
    assert "Utilisateurs (admin)" not in menu

    # Régression : ces deux pages plantaient (NameError user_org_id/can_manage_org_content).
    at.sidebar.radio[0].set_value("Projets").run()
    assert not at.exception, [str(e.value) for e in at.exception]
    assert at.dataframe
    projects = at.dataframe[0].value
    assert "Projet A" in projects.to_string()
    assert "Projet B" not in projects.to_string()

    at.sidebar.radio[0].set_value("Tâches").run()
    assert not at.exception, [str(e.value) for e in at.exception]
    tasks = at.dataframe[0].value
    assert "Tâche A" in tasks.to_string()
    assert "Tâche B" not in tasks.to_string()


def test_multi_org_member_sees_both_projects(seeded):
    at = _login(_app_test(), "multi@test.local", seeded["password"])
    assert not at.exception
    at.sidebar.radio[0].set_value("Projets").run()
    assert not at.exception
    projects = at.dataframe[0].value.to_string()
    assert "Projet A" in projects
    assert "Projet B" in projects


def test_cross_org_participant_sees_only_shared_project(seeded):
    at = _login(_app_test(), "external@test.local", seeded["password"])
    assert not at.exception
    at.sidebar.radio[0].set_value("Projets").run()
    assert not at.exception
    projects = at.dataframe[0].value.to_string()
    assert "Projet B" in projects
    assert "Projet A" not in projects
    menu = at.sidebar.radio[0].options
    assert "Organisations" not in menu


def test_signup_form_present_on_login_page():
    at = _app_test()
    at.run()
    assert not at.exception
    labels = [getattr(t, "label", "") for t in at.text_input]
    assert any("Nom *" in l for l in labels)
    assert any("Prénom *" in l for l in labels)
    assert any("Email *" in l for l in labels)
    btn_labels = [getattr(b, "label", "") for b in at.button]
    assert any(l in ("S'inscrire", "Créer mon compte") for l in btn_labels)


def test_signup_creates_user(seeded):
    at = _app_test()
    at.run()
    inputs = {getattr(t, "label", ""): t for t in at.text_input}
    inputs["Nom *"].set_value("Nouveau")
    inputs["Prénom *"].set_value("Signe")
    inputs["Email *"].set_value("signe@test.local")
    pw_key = "Mot de passe *" if "Mot de passe *" in inputs else "Mot de passe (8 min., minuscule + majuscule + chiffre)"
    inputs[pw_key].set_value("MotDePasse123!")
    inputs["Confirmer le mot de passe *"].set_value("MotDePasse123!")
    for b in at.button:
        if getattr(b, "label", "") in ("S'inscrire", "Créer mon compte"):
            b.click().run()
            break
    else:
        pytest.fail("Bouton d'inscription introuvable")
    assert not at.exception
    # inscription active => connexion automatique (ou message de création)
    logged_in = any(getattr(t, "value", "") == "Tableau de bord" for t in at.title) or at.session_state.get("user_id") is not None
    created_msg = any("Compte créé" in str(getattr(e, "value", "")) or "Bienvenue" in str(getattr(e, "value", "")) for e in at.success)
    assert logged_in or created_msg
