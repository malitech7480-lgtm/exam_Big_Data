import time

from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import Utilisateur
from app.auth import bp


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        now = time.time()
        locked_until = float(session.get("login_locked_until", 0) or 0)
        if locked_until > now:
            flash("Trop de tentatives. Réessayez dans quelques minutes.", "danger")
            return render_template("auth/login.html"), 429
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = Utilisateur.query.filter_by(email=email).first()
        if user and user.actif and user.check_password(password):
            session.clear()
            login_user(user)
            return redirect(url_for("main.dashboard"))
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
    logout_user()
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
        elif len(new) < 8:
            flash("Le nouveau mot de passe doit contenir au moins 8 caractères.", "danger")
        elif new != confirm:
            flash("La confirmation ne correspond pas.", "danger")
        else:
            current_user.set_password(new)
            db.session.commit()
            flash("Mot de passe modifié avec succès.", "success")
            return redirect(url_for("main.dashboard"))
    return render_template("auth/change_password.html")
