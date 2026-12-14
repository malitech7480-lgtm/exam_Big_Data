"""Usage: python scripts/create_admin.py
Crée un utilisateur admin (demo). Ne pas utiliser en production sans mot de passe fort.
"""
import os
import sys

# Ensure project root on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Utilisateur


def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        email = os.environ.get("ADMIN_EMAIL", "admin@example.com").strip().lower()
        if Utilisateur.query.filter_by(email=email).first():
            print(f"Utilisateur existe déjà: {email}")
            return
        u = Utilisateur(
            nom="Admin",
            prenom="Demo",
            email=email,
            role="ADMIN",
            actif=True,
        )
        u.set_password(os.environ.get("ADMIN_PASSWORD", "Admin123!"))
        db.session.add(u)
        db.session.commit()
        print(f"Admin créé: {email}")


if __name__ == "__main__":
    main()
