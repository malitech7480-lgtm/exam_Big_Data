"""Tests des services métier : RBAC, isolation multi-organisations, CRUD, documents."""
from __future__ import annotations

import pytest
from sqlalchemy import text
from werkzeug.security import check_password_hash

import services as svc


def _session(seeded):
    return seeded["Session"]()


def test_org_and_project_isolation(seeded):
    db = _session(seeded)
    try:
        assert svc.user_org_ids(db, seeded["member_a"]) == [seeded["org_a"]]
        assert svc.user_org_ids(db, seeded["member_b"]) == [seeded["org_b"]]
        assert set(svc.user_org_ids(db, seeded["multi"])) == {seeded["org_a"], seeded["org_b"]}

        assert svc.visible_project_ids(db, seeded["member_a"], svc.ROLE_MEMBRE) == [seeded["proj_a"]]
        assert svc.visible_project_ids(db, seeded["member_b"], svc.ROLE_MEMBRE) == [seeded["proj_b"]]
        assert set(svc.visible_project_ids(db, seeded["multi"], svc.ROLE_MEMBRE)) == {
            seeded["proj_a"], seeded["proj_b"]
        }
        assert svc.visible_project_ids(db, seeded["admin"], svc.ROLE_ADMIN) == [
            seeded["proj_a"], seeded["proj_b"]
        ]

        assert svc.visible_task_ids(db, seeded["member_a"], svc.ROLE_MEMBRE) == [seeded["task_a"]]
        assert svc.visible_task_ids(db, seeded["member_b"], svc.ROLE_MEMBRE) == [seeded["task_b"]]
        assert seeded["task_b"] not in svc.visible_task_ids(db, seeded["member_a"], svc.ROLE_MEMBRE)
        assert seeded["task_a"] not in svc.visible_task_ids(db, seeded["member_b"], svc.ROLE_MEMBRE)
    finally:
        db.close()


def test_external_participant_sees_only_its_project(seeded):
    db = _session(seeded)
    try:
        external = seeded["external"]
        # Pas membre d'équipe : aucune organisation "large", seulement le projet B.
        assert svc.user_org_ids(db, external) == []
        assert svc.visible_project_ids(db, external, svc.ROLE_MEMBRE) == [seeded["proj_b"]]
        assert svc.visible_task_ids(db, external, svc.ROLE_MEMBRE) == [seeded["task_b"]]
        assert svc.user_can_view_project(db, external, svc.ROLE_MEMBRE, seeded["proj_b"]) is True
        assert svc.user_can_view_project(db, external, svc.ROLE_MEMBRE, seeded["proj_a"]) is False
        assert svc.user_can_manage_org(db, external, svc.ROLE_MEMBRE, seeded["org_b"]) is False
        assert svc.can_manage_org_content(svc.ROLE_MEMBRE) is False
    finally:
        db.close()


def test_permissions_chef_membre_admin(seeded):
    db = _session(seeded)
    try:
        chef_a = seeded["chef_a"]
        member_a = seeded["member_a"]
        admin = seeded["admin"]
        project_chef = seeded["project_chef"]

        assert svc.user_can_manage_org(db, chef_a, svc.ROLE_CHEF, seeded["org_a"]) is True
        assert svc.user_can_manage_org(db, chef_a, svc.ROLE_CHEF, seeded["org_b"]) is False
        assert svc.user_can_manage_org(db, member_a, svc.ROLE_MEMBRE, seeded["org_a"]) is False
        assert svc.user_can_manage_org(db, admin, svc.ROLE_ADMIN, seeded["org_b"]) is True

        assert svc.user_can_manage_team(db, chef_a, svc.ROLE_CHEF, seeded["team_a"]) is True
        assert svc.user_can_manage_team(db, chef_a, svc.ROLE_CHEF, seeded["team_b"]) is False

        assert svc.user_can_manage_project(db, chef_a, svc.ROLE_CHEF, seeded["proj_a"]) is True
        assert svc.user_can_manage_project(db, chef_a, svc.ROLE_CHEF, seeded["proj_b"]) is False
        assert svc.user_can_manage_project(db, member_a, svc.ROLE_MEMBRE, seeded["proj_a"]) is False
        assert svc.user_can_manage_project(db, project_chef, svc.ROLE_MEMBRE, seeded["proj_a"]) is True
        assert svc.user_can_manage_project(db, admin, svc.ROLE_ADMIN, seeded["proj_b"]) is True

        assert svc.user_can_manage_task(db, chef_a, svc.ROLE_CHEF, seeded["task_a"]) is True
        assert svc.user_can_manage_task(db, chef_a, svc.ROLE_CHEF, seeded["task_b"]) is False
        assert svc.user_can_contribute_task(db, member_a, svc.ROLE_MEMBRE, seeded["task_a"]) is True
        assert svc.user_can_contribute_task(db, member_a, svc.ROLE_MEMBRE, seeded["task_b"]) is False
        assert svc.user_can_contribute_task(db, seeded["member_b"], svc.ROLE_MEMBRE, seeded["task_b"]) is True
        assert svc.user_can_view_task(db, member_a, svc.ROLE_MEMBRE, seeded["task_a"]) is True
        assert svc.user_can_view_task(db, member_a, svc.ROLE_MEMBRE, seeded["task_b"]) is False
    finally:
        db.close()


def test_user_creation_authentication_and_validation(seeded):
    db = _session(seeded)
    try:
        new_id = svc.create_user(
            db, "Nouveau", "Compte", "nouveau@test.local", "MotDePasse123!", role=svc.ROLE_MEMBRE
        )
        db.commit()
        row = db.execute(
            text("SELECT mot_de_passe_hash, role, actif FROM utilisateur WHERE id_utilisateur=:id"),
            {"id": new_id},
        ).fetchone()
        assert row[0] != "MotDePasse123!"
        assert check_password_hash(row[0], "MotDePasse123!")
        assert row[1] == svc.ROLE_MEMBRE
        assert int(row[2]) == 1

        assert svc.authenticate(db, "nouveau@test.local", "MotDePasse123!") is not None
        assert svc.authenticate(db, "nouveau@test.local", "mauvais") is None
        assert svc.authenticate(db, "inactive@test.local", seeded["password"]) is None

        with pytest.raises(svc.ValidationError):
            svc.create_user(db, "X", "Y", "nouveau@test.local", "MotDePasse123!")
        with pytest.raises(svc.ValidationError):
            svc.create_user(db, "X", "Y", "bad-email", "MotDePasse123!")
        with pytest.raises(svc.ValidationError):
            svc.create_user(db, "X", "Y", "x@test.local", "court")
        with pytest.raises(svc.ValidationError):
            svc.create_user(db, "X", "Y", "y@test.local", "MotDePasse123!", role="SUPER_ADMIN")

        assert svc.change_user_password(db, new_id, "MotDePasse123!", "NouveauPass123!") is True
        assert svc.change_user_password(db, new_id, "mauvais", "AutrePass123!") is False
        db.commit()
        assert svc.authenticate(db, "nouveau@test.local", "NouveauPass123!") is not None

        svc.set_user_active(db, new_id, False)
        db.commit()
        assert svc.authenticate(db, "nouveau@test.local", "NouveauPass123!") is None
        with pytest.raises(svc.ValidationError):
            svc.set_user_role(db, new_id, "INVALID")
    finally:
        db.close()


def test_documents_persisted_in_database(seeded):
    db = _session(seeded)
    try:
        content = b"Compte rendu de test\nContenu persistant."
        doc_id = svc.create_document(
            db, seeded["member_a"], "compte_rendu.txt", "text/plain", content,
            task_id=seeded["task_a"],
        )
        db.commit()
        assert svc.get_document_blob(db, doc_id) == content
        row = db.execute(
            text("SELECT nom_fichier, taille_octets, id_tache, chemin_stockage FROM document WHERE id_document=:id"),
            {"id": doc_id},
        ).fetchone()
        assert row[0] == "compte_rendu.txt"
        assert int(row[1]) == len(content)
        assert int(row[2]) == seeded["task_a"]
        assert str(row[3]).startswith("db://")

        doc_dict = {
            "id_document": doc_id,
            "id_utilisateur": seeded["member_a"],
            "id_projet": None,
            "id_tache": seeded["task_a"],
        }
        assert svc.user_can_delete_document(db, seeded["member_a"], svc.ROLE_MEMBRE, doc_dict) is True
        assert svc.user_can_delete_document(db, seeded["member_b"], svc.ROLE_MEMBRE, doc_dict) is False
        assert svc.user_can_delete_document(db, seeded["chef_a"], svc.ROLE_CHEF, doc_dict) is True
        assert svc.user_can_delete_document(db, seeded["admin"], svc.ROLE_ADMIN, doc_dict) is True

        svc.delete_document(db, doc_id)
        db.commit()
        assert svc.get_document_blob(db, doc_id) is None
        assert db.execute(
            text("SELECT COUNT(*) FROM document_blob WHERE id_document=:id"), {"id": doc_id}
        ).scalar() == 0
    finally:
        db.close()


def test_document_validation(seeded):
    db = _session(seeded)
    try:
        with pytest.raises(svc.ValidationError):
            svc.create_document(db, seeded["member_a"], "x.txt", "text/plain", b"", task_id=seeded["task_a"])
        with pytest.raises(svc.ValidationError):
            svc.create_document(db, seeded["member_a"], "virus.exe", "application/octet-stream", b"x", task_id=seeded["task_a"])
        with pytest.raises(svc.ValidationError):
            svc.create_document(db, seeded["member_a"], "x.txt", "text/plain", b"x")
        with pytest.raises(svc.ValidationError):
            svc.create_document(
                db, seeded["member_a"], "x.txt", "text/plain", b"x",
                project_id=seeded["proj_a"], task_id=seeded["task_a"],
            )
        assert svc.sanitize_filename("../secret.txt") == "secret.txt"
        assert svc.sanitize_filename("..\\secret.txt") == "secret.txt"
    finally:
        db.close()


def test_notifications_and_activity_history(seeded):
    db = _session(seeded)
    try:
        svc.notify_user(db, seeded["member_a"], "Message de test", "INFO")
        db.commit()
        unread = db.execute(
            text(
                "SELECT COUNT(*) FROM notification WHERE id_utilisateur=:uid AND statut_lecture='NON_LU'"
            ),
            {"uid": seeded["member_a"]},
        ).scalar()
        assert int(unread) >= 1

        svc.log_activity(db, seeded["task_a"], seeded["member_a"], "COMMENTAIRE", "Commentaire de test")
        db.commit()
        count = db.execute(
            text("SELECT COUNT(*) FROM activite WHERE id_tache=:tid AND type_activite='COMMENTAIRE'"),
            {"tid": seeded["task_a"]},
        ).scalar()
        assert int(count) >= 1
        with pytest.raises(svc.ValidationError):
            svc.log_activity(db, seeded["task_a"], seeded["member_a"], "TYPE_INVALIDE", "x")
        with pytest.raises(svc.ValidationError):
            svc.log_activity(db, seeded["task_a"], seeded["member_a"], "COMMENTAIRE", "   ")
    finally:
        db.close()


def test_sql_id_list_is_injection_safe():
    assert svc.sql_id_list([3, 1, 2, 3]) == "(1,2,3)"
    assert svc.sql_id_list([]) == "(NULL)"
    with pytest.raises((TypeError, ValueError)):
        svc.sql_id_list(["1; DROP TABLE utilisateur"])
