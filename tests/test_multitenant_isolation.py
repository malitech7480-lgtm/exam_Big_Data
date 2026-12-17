"""Tests d'isolation multi-tenant (base SQLite isolée, sans prod)."""
from __future__ import annotations

import services as svc


def test_user_cannot_view_other_org_project(seeded):
    db = seeded["Session"]()
    try:
        # member A ne doit pas voir projet B
        assert svc.user_can_view_project(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["proj_b"]) is False
        assert seeded["proj_b"] not in svc.visible_project_ids(db, seeded["member_a"], svc.ROLE_MEMBRE)
        # membre B voit son projet
        assert svc.user_can_view_project(db, seeded["member_b"], svc.ROLE_MEMBRE, seeded["proj_b"]) is True
    finally:
        db.close()


def test_user_cannot_manage_other_org_project(seeded):
    db = seeded["Session"]()
    try:
        assert svc.user_can_manage_project(db, seeded["chef_a"], svc.ROLE_CHEF, seeded["proj_b"]) is False
        assert svc.user_can_manage_project(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["proj_b"]) is False
        # chef A peut gérer projet A (son org)
        assert svc.user_can_manage_project(db, seeded["chef_a"], svc.ROLE_CHEF, seeded["proj_a"]) is True
    finally:
        db.close()


def test_user_cannot_access_other_org_task(seeded):
    db = seeded["Session"]()
    try:
        assert svc.user_can_view_task(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["task_b"]) is False
        assert svc.user_can_manage_task(db, seeded["chef_a"], svc.ROLE_CHEF, seeded["task_b"]) is False
        assert svc.user_can_contribute_task(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["task_b"]) is False
    finally:
        db.close()


def test_cross_org_document_visibility_and_delete_denied(seeded):
    db = seeded["Session"]()
    try:
        # document lié au projet B
        doc_id = svc.create_document(db, seeded["member_b"], "secret_b.txt", "text/plain", b"secret-b", project_id=seeded["proj_b"])
        db.commit()
        doc = db.execute(svc.text("SELECT id_document, nom_fichier, type_mime, taille_octets, date_upload, chemin_stockage, id_utilisateur, id_projet, id_tache FROM document WHERE id_document=:id"), {"id": doc_id}).fetchone()
        # A ne voit pas le projet B => ne doit pas pouvoir supprimer
        assert svc.user_can_view_project(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["proj_b"]) is False
        assert svc.user_can_delete_document(db, seeded["member_a"], svc.ROLE_MEMBRE, doc) is False
        # owner B peut supprimer
        assert svc.user_can_delete_document(db, seeded["member_b"], svc.ROLE_MEMBRE, doc) is True
        # admin peut supprimer
        assert svc.user_can_delete_document(db, seeded["admin"], svc.ROLE_ADMIN, doc) is True
    finally:
        db.close()


def test_notifications_are_user_scoped(seeded):
    db = seeded["Session"]()
    try:
        svc.notify_user(db, seeded["member_a"], "Message A", "INFO")
        svc.notify_user(db, seeded["member_b"], "Message B", "INFO")
        db.commit()
        rows_a = db.execute(svc.text("SELECT message FROM notification WHERE id_utilisateur=:uid"), {"uid": seeded["member_a"]}).fetchall()
        rows_b = db.execute(svc.text("SELECT message FROM notification WHERE id_utilisateur=:uid"), {"uid": seeded["member_b"]}).fetchall()
        assert [r[0] for r in rows_a] == ["Message A"]
        assert [r[0] for r in rows_b] == ["Message B"]
    finally:
        db.close()


def test_require_org_access_denies_other_org(seeded):
    db = seeded["Session"]()
    try:
        assert svc.require_org_access(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["org_a"]) == seeded["org_a"]
        denied = False
        try:
            svc.require_org_access(db, seeded["member_a"], svc.ROLE_MEMBRE, seeded["org_b"])
        except svc.PermissionDenied:
            denied = True
        assert denied is True
    finally:
        db.close()
