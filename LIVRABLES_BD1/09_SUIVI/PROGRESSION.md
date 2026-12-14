# PROGRESSION — Projet BD1 (maître)

## Étape A — Audit/sources
- [x] Lecture `Seujet.docx` et `Dossier_conception_plateforme_gestion_projets_M1_IA.docx`
- [x] Audit initial (00_AUDIT/AUDIT_INITIAL.md) + audits précédents conservés

## Étape B — Modèle/archi
- [x] Schéma SQL de base présent (`05_SQL/schema_postgresql.sql`)
- [x] 30 requêtes présentes (`05_SQL/30_requetes_sql.sql`)
- [ ] Architecture technique écrite (01_ARCHITECTURE)
- [ ] Modèle final figé et artefacts DOCX/PDF (si outils dispo)

## Étape C — App Flask locale
- [ ] Squelette app + config + DB
- [ ] Migrations
- [ ] Auth + rôles

## Étape D — Modules fonctionnels
- [ ] Organisations/équipes/utilisateurs/projets/tâches/activités/docs/notifications

## Étape E — Tests
- [ ] pytest + vérification 30 requêtes

## Étape F — Git/Déploiement
- [ ] Git init propre, .gitignore, README
- [ ] Guide déploiement + base distante (FreeDB/alternative documentée)

## Notes
- Ne pas committer `.env`, secrets, tokens.
- Toute exécution DB distante doit être faite par l’utilisateur avec `DATABASE_URL` local.
