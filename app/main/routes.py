from flask import render_template
from flask_login import login_required, current_user
from app.main import bp
from app.models import Projet, Tache, Notification


@bp.route("/")
@login_required
def dashboard():
    nb_projets = Projet.query.count()
    nb_taches = Tache.query.count()
    nb_notifications = Notification.query.filter_by(id_utilisateur=current_user.id_utilisateur, statut_lecture="NON_LU").count()
    projets = Projet.query.order_by(Projet.id_projet.desc()).limit(5).all()
    return render_template(
        "main/dashboard.html",
        nb_projets=nb_projets,
        nb_taches=nb_taches,
        nb_notifications=nb_notifications,
        projets=projets,
    )
