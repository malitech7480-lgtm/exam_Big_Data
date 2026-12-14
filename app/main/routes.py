from flask import render_template
from flask_login import current_user, login_required

from app import db
from app.main import bp
from app.models import Notification, Projet, Tache
import services as svc


@bp.route("/")
@login_required
def dashboard():
    user_id = current_user.id_utilisateur
    role = current_user.role
    project_ids = svc.visible_project_ids(db.session, user_id, role)
    task_ids = svc.visible_task_ids(db.session, user_id, role)

    nb_projets = Projet.query.filter(Projet.id_projet.in_(project_ids)).count() if project_ids else 0
    nb_taches = Tache.query.filter(Tache.id_tache.in_(task_ids)).count() if task_ids else 0
    nb_notifications = Notification.query.filter_by(
        id_utilisateur=user_id, statut_lecture="NON_LU"
    ).count()
    if project_ids:
        projets = (
            Projet.query.filter(Projet.id_projet.in_(project_ids))
            .order_by(Projet.id_projet.desc())
            .limit(5)
            .all()
        )
    else:
        projets = []
    return render_template(
        "main/dashboard.html",
        nb_projets=nb_projets,
        nb_taches=nb_taches,
        nb_notifications=nb_notifications,
        projets=projets,
    )
