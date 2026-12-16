# Tableau des tâches (TASK_BOARD)

Statuts : `TODO` | `IN_PROGRESS` | `BLOCKED` | `TESTING` | `DONE` | `VERIFIED`

| ID | Description | Statut | Fichiers / zone | Validation |
|----|-------------|--------|-----------------|------------|
| T01 | Créer `PROJECT_CONTINUITY/` et fichiers de base | VERIFIED | PROJECT_CONTINUITY/* | Revue manuelle |
| T02 | Synchroniser état Git (log, status, remote) | VERIFIED | repo, ETAT_PROJET | `git status` |
| T03 | Relire le sujet et lister les écarts | DONE | Seujet.docx, matrice | Matrice mise à jour |
| T04 | Organisations/équipes/membres complets | VERIFIED | streamlit_app.py, services.py | AppTest + RBAC |
| T05 | Projets : CRUD, participants, filtres, suppression admin | VERIFIED | streamlit_app.py, services.py | AppTest + tests services |
| T06 | Affectations `tache_assignee` en UI | VERIFIED | streamlit_app.py | AppTest |
| T07 | Activités/commentaires et journal | VERIFIED | activite, streamlit_app.py | AppTest |
| T08 | Documents : upload/list/download/suppression contrôlée | VERIFIED | document, document_blob, services.py | Tests + AppTest |
| T09 | Notifications UI | VERIFIED | notification, streamlit_app.py | AppTest |
| T10 | Permissions / isolation organisations | VERIFIED | services.py, tests | Tests d’isolation |
| T11 | Suite pytest élargie (services, AppTest, MySQL) | VERIFIED | tests/ | 22 tests avec MySQL |
| T12 | Données de démo sans mot de passe connu en dur | VERIFIED | scripts/, .env.example, docs | Seed + rotation |
| T13 | Déploiement public avec URL testée | BLOCKED | Dockerfile, render.yaml, Procfile | Authentification hébergeur requise ; URL temporaire cloudflared testée |
| T14 | Documentation académique et matrice conformité | DONE | LIVRABLES_BD1, README | Relecture finale (structure, progression 09_SUIVI, incohérences nettoyées) |
| T15 | Nettoyage secrets/historique documentaire | VERIFIED | docs, .gitignore | `git grep` + rotation |
| T16 | Journal d'audit chaîné SHA-256 + page admin | VERIFIED | services.py, streamlit_app.py, tests/test_audit.py | 6 tests + AppTest réel |
| T17 | Durcissement sécurité (throttle serveur, mots de passe, documents, XSS, erreurs) | VERIFIED | services.py, streamlit_app.py, app/auth/routes.py | 27 passed / 3 skipped |
| T18 | Migration non destructive audit sur FreeDB | VERIFIED | migration_audit_log.sql, scripts/migrate_audit_log.py | 14 tables, chaîne valide |
| T19 | Documentation audit/sécurité/statut + nettoyage secrets handoff | VERIFIED | docs racine, PROJECT_EXECUTION_STATUS.md, .gitignore | Relecture + scan secrets |
