# AUDIT INITIAL — État réel du projet (avant actions)

Date : 2026-12-13

## 1) Documents de référence (présents)
- `Seujet.docx` (sujet officiel, priorité)
- `Dossier_conception_plateforme_gestion_projets_M1_IA.docx` (proposition initiale)

## 2) Arborescence (extrait pertinent)
- Racine app Flask : `app.py`, `config.py`, `requirements.txt`, `.env.example`, `.gitignore`, `README.md`, `AGENTS.md`
- Code : `app/__init__.py`, `app/models.py`, blueprints `app/auth`, `app/main`
- Templates : `templates/base.html`, `templates/auth/login.html`, `templates/main/dashboard.html`
- Scripts : `scripts/create_admin.py`
- Livrables : `LIVRABLES_BD1/` (audits, modélisation, SQL, maquettes, guides, prépa FreeDB MySQL/Postgres docs selon itérations)
- Aucun dossier `migrations/` présent pour l’instant (Flask-Migrate importé mais non initialisé ici).
- Pas de `.git` initialisé dans le dossier courant (`git status` échoue : not a repo).

## 3) Stack actuelle (code)
- Flask 3, Flask-Login, Flask-SQLAlchemy, Flask-Migrate, python-dotenv
- Config : `config.Config` lit `DATABASE_URL` (défaut `sqlite:///dev.db`), `SECRET_KEY`, `UPLOAD_FOLDER`
- Modèles (`app/models.py`) : `Organisation`, `Utilisateur` (UserMixin), `Equipe`, `Projet`, `Tache`, `Activite`, `Notification` (pas de `EquipeMembre`, `ProjetUtilisateur`, `TacheAssignee`, `Document` implémentés côté ORM malgré le schéma SQL livré)
- Routes : login/logout + dashboard (stats simples)
- Auth : hash via `werkzeug.security`

## 4) Constat “MySQL / FreeDB”
- `.env.example` actuel mentionne `postgresql+psycopg://...` (obsolète par rapport à la nouvelle directive).
- Aucun `mysqlclient`/`PyMySQL` dans `requirements.txt`.
- `config.py` n’impose rien de spécifique MySQL (URI libre via env).
- Livrables contiennent encore des traces PostgreSQL (`schema_postgresql.sql`, guides FreeDB PostgreSQL dans certaines parties) — à harmoniser vers MySQL pour la cible.

## 5) Problèmes / risques
- Incohérence modèle ORM vs schéma SQL complet (tables associatives et `Document` manquants en ORM).
- Pas de migrations versionnées dans le repo.
- Pas de tests automatisés exécutables décrits (dossier `tests/` absent).
- Sécurité : pas de protection CSRF explicite (WTForms importé mais non utilisé dans les formulaires actuels) — à évaluer.
- Uploads : dossier `uploads/` prévu mais pas de fonctionnalité document upload implémentée.

## 6) Éléments à conserver
- Documents sources `.docx`, dossier `LIVRABLES_BD1` (contenu académique), structure Flask de base, templates de base.

## 7) Éléments à corriger / ajouter (priorisé)
1. **Migration cible MySQL (PyMySQL)** : deps, `.env.example`, docs, config.
2. **Modèles SQLAlchemy alignés** sur le schéma MySQL cible (ou schéma validé) : ajouter tables manquantes + relations.
3. **Schéma SQL MySQL** (remplacer/compléter la référence PostgreSQL) et scripts de vérification/démo adaptés.
4. **Migrations Flask-Migrate** initialisées et générées après alignement.
5. **Connexion FreeDB testée** (si `DATABASE_URL` fournie localement) : `SELECT 1`, inspection, création tables — sans secrets en dépôt.
6. Nettoyage : caches `__pycache__` si présents (à vérifier), fichiers temporaires, docs obsolètes à signaler (ne pas supprimer brutalement sans valeur).

## 8) Plan d’intervention (réalisé ici)
- Écrire cet audit et `NETTOYAGE.md`, `PROGRESS.md` mis à jour.
- Adapter projet vers MySQL : deps + `.env.example` + notes.
- Produire schéma SQL MySQL cible + scripts démo/vérif MySQL dans `LIVRABLES_BD1`.
- Initialiser migrations (si possible) et documenter commandes.
- Ajouter garde-fous : ne jamais committer `.env`.
- Ne pas exécuter de `DROP` sur base distante.
- Si push GitHub demandé : vérifier repo, `.gitignore`, préparer commits (pas de secrets). 

## 9) Secrets (rappel)
L’utilisateur a partagé une URI MySQL dans le chat. Elle ne doit **jamais** être écrite dans des fichiers du dépôt. Utiliser uniquement `.env` local.
