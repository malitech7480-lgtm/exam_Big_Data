# Plateforme nationale de gestion des projets, tâches et activités (BD1 — M1 IA DIT)

Application web Flask + PostgreSQL pour la gestion collaborative (organisations, équipes, projets, tâches, activités, documents, notifications) — **conception + implémentation minimale**.

## Prérequis
- Python 3.10+
- PostgreSQL (local ou distant, ex. FreeDB)

## Installation (local)
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
cp .env.example .env
# Éditer .env (SECRET_KEY, DATABASE_URL)
```

## Base de données
- Schéma de référence : `LIVRABLES_BD1/05_SQL/schema_postgresql.sql` (ou `LIVRABLES_BD1/06_SQL/schema_postgresql.sql`)
- Avec Flask-Migrate (après `flask db init` si pas fait) :
```bash
export FLASK_APP=app.py
flask db migrate -m "init"
flask db upgrade
```
- Ou créer les tables via SQL direct sur PostgreSQL, puis utiliser l’app.

Créer un admin de démo :
```bash
export ADMIN_EMAIL=admin@example.com
export ADMIN_PASSWORD='Admin123!'
python scripts/create_admin.py
```

## Lancer
```bash
flask run
# ou
python app.py
```

## Sécurité
- Ne **jamais** committer `.env`.
- En production : `DEBUG=False`, `SECRET_KEY` fort, HTTPS, cookies sécurisés (à configurer).

## Livrables académiques
Voir dossier `LIVRABLES_BD1/` (audits, modélisation, SQL, maquettes, guides).

## Déploiement
Voir `LIVRABLES_BD1/08_DEPLOIEMENT/guide_deploiement.md` (à compléter selon fournisseur choisi).
