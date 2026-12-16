"""Tests du journal d'audit, de la limitation des connexions et du durcissement."""
from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import text

import services as svc

ROOT = Path(__file__).resolve().parents[1]


def _session(seeded):
    return seeded["Session"]()


def test_audit_event_chain_and_filters(seeded):
    db = _session(seeded)
    try:
        assert svc.audit_event(
            db, action="ORG_CREATED", category="ORGANISATION",
            user_id=seeded["admin"], organization_id=seeded["org_a"],
            entity_type="organisation", entity_id=seeded["org_a"],
            description="Création de test A", new_values={"nom": "A"},
        )
        assert svc.audit_event(
            db, action="PROJECT_UPDATED", category="PROJET",
            user_id=seeded["chef_a"], organization_id=seeded["org_a"],
            entity_type="projet", entity_id=seeded["proj_a"],
            description="Mise à jour de test B",
            old_values={"statut": "EN_COURS"}, new_values={"statut": "TERMINE"},
        )
        assert svc.audit_event(
            db, action="LOGIN_FAILED", category="AUTH",
            description="Échec de test", status="FAILURE", failure_reason="Identifiants invalides",
        )
        db.commit()

        rows = svc.list_audit_logs(db, limit=10)
        assert len(rows) >= 3
        assert svc.count_audit_logs(db, category="ORGANISATION") >= 1
        assert svc.count_audit_logs(db, action="LOGIN_FAILED", status="FAILURE") >= 1
        assert svc.count_audit_logs(db, keyword="Mise à jour de test B") >= 1
        assert svc.count_audit_logs(db, user_id=seeded["admin"]) >= 1

        verification = svc.verify_audit_chain(db)
        assert verification["ok"] is True
        assert verification["checked"] >= 3

        last_id = int(rows[0][0])
        db.execute(
            text("UPDATE audit_log SET description='description falsifiée' WHERE id=:id"),
            {"id": last_id},
        )
        db.commit()
        verification = svc.verify_audit_chain(db)
        assert verification["ok"] is False
        assert verification["broken_at"] == last_id
    finally:
        db.close()


def test_login_throttle_server_side(seeded):
    db = _session(seeded)
    try:
        email = "throttle@test.local"
        assert svc.login_is_locked(db, email)[0] is False
        for _ in range(svc.LOGIN_MAX_FAILURES):
            svc.record_login_attempt(db, email, False)
        db.commit()
        locked, remaining, failures = svc.login_is_locked(db, email)
        assert locked is True
        assert remaining > 0
        assert failures >= svc.LOGIN_MAX_FAILURES
        svc.clear_login_attempts(db, email)
        db.commit()
        assert svc.login_is_locked(db, email)[0] is False
    finally:
        db.close()


def test_password_complexity_enforced(seeded):
    db = _session(seeded)
    try:
        for weak in ("motdepasse", "MOTDEPASSE123", "MotDePasse", "Court1"):
            with pytest.raises(svc.ValidationError):
                svc.create_user(db, "Faible", "Test", f"{weak}@test.local".lower(), weak)
        new_id = svc.create_user(
            db, "Solide", "Test", "solide@test.local", "SolidePass123!"
        )
        assert new_id
        with pytest.raises(svc.ValidationError):
            svc.reset_user_password(db, new_id, "faiblepass")
    finally:
        db.close()


def test_document_type_and_magic_validation(seeded):
    db = _session(seeded)
    try:
        with pytest.raises(svc.ValidationError):
            svc.create_document(
                db, seeded["member_a"], "page.html", "text/html", b"<script>alert(1)</script>",
                task_id=seeded["task_a"],
            )
        with pytest.raises(svc.ValidationError):
            svc.create_document(
                db, seeded["member_a"], "faux.pdf", "application/pdf", b"not a pdf",
                task_id=seeded["task_a"],
            )
        with pytest.raises(svc.ValidationError):
            svc.create_document(
                db, seeded["member_a"], "note.txt", "text/plain", b"MZ\x90\x00executable",
                task_id=seeded["task_a"],
            )
        doc_id = svc.create_document(
            db, seeded["member_a"], "note.txt", "text/plain", b"contenu texte",
            task_id=seeded["task_a"],
        )
        assert doc_id
        doc_id2 = svc.create_document(
            db, seeded["member_a"], "archive.docx", "application/octet-stream",
            b"PK\x03\x04contenu", task_id=seeded["task_a"],
        )
        assert doc_id2
    finally:
        db.close()


def test_streamlit_login_audited_and_xss_escaped(seeded):
    from streamlit.testing.v1 import AppTest

    db = _session(seeded)
    try:
        svc.create_user(
            db, "<img src=x onerror=alert(1)>", "Xss", "xss@test.local", "TestPass123!"
        )
        db.commit()
        count_before = int(db.execute(text("SELECT COUNT(*) FROM audit_log")).scalar() or 0)
    finally:
        db.close()

    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30)
    at.run()
    at.text_input[0].set_value("xss@test.local")
    at.text_input[1].set_value("TestPass123!")
    at.button[0].click().run()
    assert not at.exception
    markdown = "\n".join(str(m.value) for m in at.markdown)
    assert "<img src=x onerror=alert(1)>" not in markdown
    assert "&lt;img src=x onerror=alert(1)&gt;" in markdown

    db = _session(seeded)
    try:
        count_after = int(db.execute(text("SELECT COUNT(*) FROM audit_log")).scalar() or 0)
        assert count_after >= count_before + 1
        login_events = db.execute(
            text("SELECT COUNT(*) FROM audit_log WHERE action='LOGIN_SUCCESS'")
        ).scalar()
        assert int(login_events) >= 1
    finally:
        db.close()


def test_admin_audit_page_loads_and_chain_verifies(seeded):
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30)
    at.run()
    at.text_input[0].set_value("admin@test.local")
    at.text_input[1].set_value(seeded["password"])
    at.button[0].click().run()
    assert not at.exception
    assert "Journal d'audit" in at.sidebar.radio[0].options
    at.sidebar.radio[0].set_value("Journal d'audit").run()
    assert not at.exception, [str(e.value) for e in at.exception]
    assert at.title
    assert at.dataframe
    assert "LOGIN_SUCCESS" in at.dataframe[0].value.to_string()
    for button in at.button:
        if getattr(button, "label", "") == "Vérifier l'intégrité de la chaîne":
            button.click().run()
            break
    else:
        pytest.fail("Bouton de vérification d'intégrité introuvable")
    assert not at.exception
    assert any("Chaîne vérifiée" in str(s.value) for s in at.success)
