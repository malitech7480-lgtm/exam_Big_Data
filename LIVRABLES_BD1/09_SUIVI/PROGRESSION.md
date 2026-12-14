# PROGRESSION — Projet BD1 (maître)

## Étape A — Audit/sources
- [x] Lecture `Seujet.docx` et `Dossier_conception_plateforme_gestion_projets_M1_IA.docx`
- [x] Audit initial (00_AUDIT/AUDIT_INITIAL.md) + audits précédents conservés

## Étape B — Modèle/archi
- [x] Schéma SQL de base présent (`05_SQL/schema_postgresql.sql`)
- [x] 30 requêtes présentes (`05_SQL/30_requetes_sql.sql`)
- [x] Architecture technique écrite (`01_ARCHITECTURE/ARCHITECTURE_TECHNIQUE.md`)
- [x] Modèle final figé (MCD/MLD/MPD en `.mmd`/`.md`/`.sql`) ; artefacts DOCX/PDF non générés (pas d'outil disponible)

## Étape C — App Flask locale
- [x] Squelette app + config + DB (`app/`, `config.py`, `.env.example`)
- [x] Migrations (Flask-Migrate + `06_SQL/migration_document_blob.sql`)
- [x] Auth + rôles (`app/auth/`, rôles ADMIN / CHEF_PROJET / MEMBRE)

## Étape D — Modules fonctionnels
- [x] Organisations/équipes/utilisateurs/projets/tâches/activités/docs/notifications

## Étape E — Tests
- [x] pytest + vérification 30 requêtes (19 passed/3 skipped sans MySQL, 30/30 requêtes en lecture seule)

## Étape F — Git/Déploiement
- [x] Git init propre, .gitignore, README
- [x] Guide déploiement + base distante (FreeDB documentée)

## Notes
- Ne pas committer `.env`, secrets, tokens.
- Toute exécution DB distante doit être faite par l’utilisateur avec `DATABASE_URL` local.
