"""Tests du parcours SaaS: création d'espace de travail."""
from __future__ import annotations

import services as svc


def test_create_workspace_for_new_member_promotes_to_chef(seeded):
    db = seeded["Session"]()
    try:
        uid = svc.create_user(db, "Nouveau", "Membre", "nouveau.membre@test.local", seeded["password"], role=svc.ROLE_MEMBRE)
        out = svc.create_workspace_for_user(db, uid, "Espace Nouveau", org_type="ONG", team_name="Equipe Nouveau")
        db.commit()
        row = db.execute(svc.text("SELECT role FROM utilisateur WHERE id_utilisateur=:uid"), {"uid": uid}).fetchone()
        assert row[0] == svc.ROLE_CHEF
        assert out["role"] == svc.ROLE_CHEF
        org_ids = svc.user_org_ids(db, uid)
        assert out["organization_id"] in org_ids
    finally:
        db.close()


def test_create_workspace_refused_when_already_in_org(seeded):
    db = seeded["Session"]()
    try:
        try:
            svc.create_workspace_for_user(db, seeded["member_a"], "Autre espace")
            assert False, "should have raised"
        except svc.ValidationError:
            pass
    finally:
        db.close()


def test_create_workspace_does_not_promote_admin(seeded):
    db = seeded["Session"]()
    try:
        # admin sans org dans seed? admin has no team membership; create workspace allowed but role stays ADMIN
        out = svc.create_workspace_for_user(db, seeded["admin"], "Espace Admin")
        db.commit()
        row = db.execute(svc.text("SELECT role FROM utilisateur WHERE id_utilisateur=:uid"), {"uid": seeded["admin"]}).fetchone()
        assert row[0] == svc.ROLE_ADMIN
        assert out["role"] == svc.ROLE_ADMIN
    finally:
        db.close()
