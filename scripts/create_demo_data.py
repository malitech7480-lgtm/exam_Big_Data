"""Crée des données de démonstration (idempotent basique). À exécuter avec .env chargé."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Organisation, Utilisateur, Equipe, Projet, Tache
from datetime import date


def main():
    app = create_app()
    with app.app_context():
        if Organisation.query.count() == 0:
            org = Organisation(
                nom="Organisation Demo BD1",
                type_organisation="ONG",
                description="Données de démonstration",
                email="demo@org.test",
            )
            db.session.add(org)
            db.session.commit()
        else:
            org = Organisation.query.first()
        if Equipe.query.filter_by(nom_equipe="Équipe Demo").first() is None:
            eq = Equipe(nom_equipe="Équipe Demo", description="Équipe test", id_organisation=org.id_organisation)
            db.session.add(eq)
            db.session.commit()
        else:
            eq = Equipe.query.filter_by(nom_equipe="Équipe Demo").first()
        if Projet.query.count() == 0:
            p = Projet(
                titre="Projet Démo Streamlit",
                description="Projet créé pour démonstration",
                budget_alloue=1000000,
                date_debut=date.today(),
                date_fin_prevue=date.today(),
                statut="EN_COURS",
                priorite="MOYENNE",
                id_equipe=eq.id_equipe,
            )
            db.session.add(p)
            db.session.commit()
            t = Tache(
                titre="Tâche démo 1",
                description="Exemple",
                date_debut_prevue=date.today(),
                date_fin_prevue=date.today(),
                avancement=10,
                statut="A_FAIRE",
                priorite="HAUTE",
                id_projet=p.id_projet,
            )
            db.session.add(t)
            db.session.commit()
        print("Données de démonstration vérifiées/créées (selon état actuel).")


if __name__ == "__main__":
    main()
