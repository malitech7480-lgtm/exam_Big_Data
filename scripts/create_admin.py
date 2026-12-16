"""Crée un compte administrateur de façon sûre.

Usage :
    ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='<mot de passe fort>' python scripts/create_admin.py

Le mot de passe n'est jamais écrit en clair dans le dépôt ni affiché.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Utilisateur
from services import ValidationError, validate_password


def main():
    password = os.environ.get("ADMIN_PASSWORD", "")
    if len(password) < 12:
        print("ADMIN_PASSWORD est requis (12 caractères minimum).")
        print("Exemple : ADMIN_PASSWORD='<valeur forte>' python scripts/create_admin.py")
        raise SystemExit(2)
    try:
        validate_password(password, minimum=12)
    except ValidationError as exc:
        print(f"ADMIN_PASSWORD invalide : {exc}")
        raise SystemExit(2)

    app = create_app()
    with app.app_context():
        db.create_all()
        email = os.environ.get("ADMIN_EMAIL", "admin@example.com").strip().lower()
        if Utilisateur.query.filter_by(email=email).first():
            print(f"Utilisateur déjà existant : {email} (aucune modification).")
            return
        user = Utilisateur(
            nom=os.environ.get("ADMIN_NOM", "Admin"),
            prenom=os.environ.get("ADMIN_PRENOM", "Plateforme"),
            email=email,
            role="ADMIN",
            actif=True,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print(f"Administrateur créé : {email}")
        print("Conservez le mot de passe dans un gestionnaire de secrets ; il n'est pas affiché.")


if __name__ == "__main__":
    main()
