# Architecture technique (proposée)

## Stack
- **Backend** : Python 3.x, Flask
- **ORM/Migrations** : Flask-SQLAlchemy, Flask-Migrate (Alembic)
- **DB** : PostgreSQL (local dev + distant FreeDB/managed). `DATABASE_URL` via env.
- **Auth** : Flask-Login, mots de passe hashés (Werkzeug `generate_password_hash`).
- **Frontend** : Jinja2, Bootstrap 5, CSS custom, JS léger.
- **Uploads** : dossier `uploads/` (dev) ; en prod privilégier stockage persistant (volume/S3) — documenté.

## Structure cible (racine projet app)
```
app.py / wsgi.py
config.py
requirements.txt
.env.example
.gitignore
migrations/
app/
  __init__.py
  models.py
  auth/
  main/
  projects/
  tasks/
  ...
templates/
static/
uploads/ (gitignored)
tests/
```

## Sécurité (minimum)
- Pas de secrets en code ; `.env` local uniquement.
- CSRF via Flask-WTF recommandé (à ajouter si temps) ; sinon formulaires contrôlés — noter limitation.
- Contrôle d’accès par rôle (décorateurs) côté serveur.
- Validation entrées, requêtes paramétrées via ORM.

## Diagramme (texte)
Navigateur → Flask (routes blueprints) → SQLAlchemy → PostgreSQL. Fichiers → disque/stockage persistant.

## Décisions
- Journal unifié `activite` (type COMMENTAIRE) pour cohérence avec schéma livré.
- Rôles globaux : ADMIN, CHEF_PROJET, MEMBRE (table `utilisateur.role`).
