"""Tests routes auth (smoke)."""
def test_login_page_loads(client):
    r = client.get("/auth/login")
    assert r.status_code == 200


def test_dashboard_redirects_if_not_logged(client):
    r = client.get("/", follow_redirects=False)
    assert r.status_code in (302, 301)


def test_change_password_requires_login(client):
    r = client.get("/auth/change-password", follow_redirects=False)
    assert r.status_code in (302, 301)
