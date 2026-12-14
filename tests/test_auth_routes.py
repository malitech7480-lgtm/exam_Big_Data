"""Tests routes auth Flask : pages, CSRF, connexion réelle."""
import re

from app import db
from app.models import Utilisateur


def _csrf_token(client) -> str:
    html = client.get("/auth/login").get_data(as_text=True)
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match, "Jeton CSRF absent du formulaire de connexion"
    return match.group(1)


def test_login_page_loads(client):
    r = client.get("/auth/login")
    assert r.status_code == 200
    assert "Connexion" in r.get_data(as_text=True)


def test_dashboard_redirects_if_not_logged(client):
    r = client.get("/", follow_redirects=False)
    assert r.status_code in (302, 301)


def test_change_password_requires_login(client):
    r = client.get("/auth/change-password", follow_redirects=False)
    assert r.status_code in (302, 301)


def test_login_post_without_csrf_is_rejected(client):
    r = client.post(
        "/auth/login",
        data={"email": "x@example.com", "password": "MotDePasse123!"},
    )
    assert r.status_code == 400


def test_login_post_with_csrf_succeeds(app, client):
    with app.app_context():
        user = Utilisateur(nom="Test", prenom="Flask", email="flask@test.local", role="MEMBRE")
        user.set_password("MotDePasse123!")
        db.session.add(user)
        db.session.commit()
    token = _csrf_token(client)
    r = client.post(
        "/auth/login",
        data={"email": "flask@test.local", "password": "MotDePasse123!", "csrf_token": token},
        follow_redirects=False,
    )
    assert r.status_code in (302, 303)
    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert "Tableau de bord" in dashboard.get_data(as_text=True)
