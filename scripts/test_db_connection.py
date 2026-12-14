"""Teste la connexion MySQL via DATABASE_URL (ne log pas le mot de passe)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from sqlalchemy import text


def main():
    app = create_app()
    with app.app_context():
        url = app.config.get("SQLALCHEMY_DATABASE_URI", "")
        # Masquer le mot de passe dans l’affichage
        safe = url
        if "@" in safe and "://" in safe:
            try:
                prefix, rest = safe.split("://", 1)
                creds_host = rest
                if "@" in creds_host:
                    creds, hostpart = creds_host.rsplit("@", 1)
                    if ":" in creds:
                        user, _pwd = creds.split(":", 1)
                        safe = f"{prefix}://{user}:***@{hostpart}"
            except Exception:
                safe = "(URL masquée)"
        print("URI (masquée):", safe)
        try:
            db.session.execute(text("SELECT 1"))
            print("OK: connexion base de données réussie.")
        except Exception as e:
            print("ECHEC connexion:", type(e).__name__)
            print("Détail (sans credentials): vérifiez hôte, port, nom base, utilisateur, mot de passe, accès réseau.")
            raise SystemExit(1)


if __name__ == "__main__":
    main()
