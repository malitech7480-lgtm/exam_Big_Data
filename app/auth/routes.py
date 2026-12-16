import logging
import secrets
import time

from flask import render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import Utilisateur
from app.auth import bp
import services as svc

logger = logging.getLogger("bd1.flask")


def _audit_kwargs() -> dict:
    return {
        "ip_address": request.remote_addr,
        "user_agent": (request.user_agent.string or "")[:255] or None,
        "session_id": session.get("audit_session_id"),
    }


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        now = time.time()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        locked = False
        try:
            if not getattr(current_app, "_audit_tables_ready", False):
                svc.ensure_audit_tables(db.session)
                current_app._audit_tables_ready = True
            locked, remaining, _ = svc.login_is_locked(db.session, email)
        except Exception:
            db.session.rollback()
            logger.exception("Contrôle serveur des tentatives indisponible.")
            locked = float(session.get("login_locked_until", 0) or 0) > now
            remaining = 0
        if locked:
            try:
                svc.audit_event(
                    db.session, action="LOGIN_BLOCKED", category="AUTH",
                    description="Tentative de connexion pendant le verrouillage temporaire (Flask).",
                    status="DENIED", failure_reason="Trop de tentatives échouées", **_audit_kwargs(),
                )
                db.session.commit()
            except Exception:
                db.session.rollback()
            flash("Trop de tentatives. Réessayez dans quelques minutes.", "danger")
            return render_template("auth/login.html"), 429
        user = Utilisateur.query.filter_by(email=email).first()
        if user and user.actif and user.check_password(password):
            session.clear()
            session["audit_session_id"] = secrets.token_hex(16)
            login_user(user)
            try:
                svc.record_login_attempt(db.session, email, True)
                svc.clear_login_attempts(db.session, email)
                svc.audit_event(
                    db.session, action="LOGIN_SUCCESS", category="AUTH",
                    user_id=user.id_utilisateur, entity_type="utilisateur",
                    entity_id=user.id_utilisateur,
                    description="Connexion réussie (interface Flask).", **_audit_kwargs(),
                )
                db.session.commit()
            except Exception:
                db.session.rollback()
                logger.exception("Audit de connexion Flask impossible.")
            return redirect(url_for("main.dashboard"))
        try:
            svc.record_login_attempt(db.session, email, False)
            svc.audit_event(
                db.session, action="LOGIN_FAILED", category="AUTH",
                user_id=user.id_utilisateur if user else None,
                entity_type="utilisateur", entity_id=user.id_utilisateur if user else None,
                description="Échec de connexion (interface Flask).",
                status="FAILURE", failure_reason="Identifiants invalides ou compte désactivé",
                **_audit_kwargs(),
            )
            db.session.commit()
        except Exception:
            db.session.rollback()
            logger.exception("Audit d'échec de connexion Flask impossible.")
        attempts = int(session.get("login_attempts", 0) or 0) + 1
        session["login_attempts"] = attempts
        if attempts >= 5:
            session["login_locked_until"] = now + 300
            session["login_attempts"] = 0
            flash("Trop de tentatives. Compte temporairement verrouillé 5 minutes.", "danger")
        else:
            flash("Identifiants invalides ou compte désactivé.", "danger")
    return render_template("auth/login.html")


@bp.route("/logout")
@login_required
def logout():
    user_id = current_user.id_utilisateur
    try:
        svc.audit_event(
            db.session, action="LOGOUT", category="AUTH", user_id=user_id,
            entity_type="utilisateur", entity_id=user_id,
            description="Déconnexion (interface Flask).", **_audit_kwargs(),
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        logger.exception("Audit de déconnexion Flask impossible.")
    logout_user()
    session.clear()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("auth.login"))


@bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current = request.form.get("current_password") or ""
        new = request.form.get("new_password") or ""
        confirm = request.form.get("confirm_password") or ""
        if not current_user.check_password(current):
            flash("Mot de passe actuel incorrect.", "danger")
            try:
                svc.audit_event(
                    db.session, action="PASSWORD_CHANGED", category="AUTH",
                    user_id=current_user.id_utilisateur, entity_type="utilisateur",
                    entity_id=current_user.id_utilisateur,
                    description="Échec de changement de mot de passe (mot de passe actuel incorrect).",
                    status="FAILURE", failure_reason="Mot de passe actuel incorrect",
                    **_audit_kwargs(),
                )
                db.session.commit()
            except Exception:
                db.session.rollback()
        elif new != confirm:
            flash("La confirmation ne correspond pas.", "danger")
        else:
            try:
                svc.validate_password(new)
            except svc.ValidationError as exc:
                flash(str(exc), "danger")
                return render_template("auth/change_password.html")
            current_user.set_password(new)
            try:
                svc.audit_event(
                    db.session, action="PASSWORD_CHANGED", category="AUTH",
                    user_id=current_user.id_utilisateur, entity_type="utilisateur",
                    entity_id=current_user.id_utilisateur,
                    description="Changement de mot de passe réussi (interface Flask).",
                    **_audit_kwargs(),
                )
            except Exception:
                logger.exception("Audit de changement de mot de passe Flask impossible.")
            db.session.commit()
            flash("Mot de passe modifié avec succès.", "success")
            return redirect(url_for("main.dashboard"))
    return render_template("auth/change_password.html")
