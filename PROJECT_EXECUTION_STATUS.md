---
noteId: "a11ae650f98411f19e1eeb5657188fa5"
tags: []

---

# Statut d'exécution du projet

- **Date** : 2026-12-16
- **Version / marqueur** : `RELEASE-2026-12-16-AUDIT` (fichier `APP_BUILD_VERSION.txt`)
- **Dépôt** : `https://github.com/malitech7480-lgtm/exam_Big_Data` (branche `main`)
- **Base active** : MySQL FreeDB `freedb_qBrrljLI` (14 tables après migration)
- **Base interdite** : `freedb_zTSUbT3l` (jamais modifiée)

## Réalisé et vérifié

### Audit et sécurité
- Journal d'audit centralisé (`audit_log`) avec chaîne d'intégrité SHA-256 vérifiable.
- Traçabilité des événements d'authentification, CRUD métier, documents, notifications,
  administration et export du journal (`services.py`, `streamlit_app.py`, `app/auth/routes.py`).
- Limitation serveur des tentatives de connexion (`login_attempt`, 5 échecs / 15 min, verrou 15 min).
- Politique de mot de passe : 8 caractères minimum, minuscule, majuscule, chiffre.
- Validation des documents par liste blanche d'extensions et contrôle des signatures binaires.
- Échappement HTML des contenus utilisateur (XSS) et messages d'erreur génériques en production.
- Configuration Streamlit durcie : CORS et protection XSRF activées.
- Suppression des secrets en clair du document de handoff et ajout au `.gitignore`.

### Base de données
- Migration non destructive exécutée sur FreeDB : création de `audit_log` et `login_attempt`.
- Contrôle réel : 14 tables, 3 événements d'audit, chaîne d'intégrité valide (`ok: true`).
- Scripts livrés : `scripts/migrate_audit_log.py`,
  `LIVRABLES_BD1/06_SQL/migration_audit_log.sql`, schéma MySQL complet mis à jour.

### Tests
- `python3 -m pytest -q` : **27 passed, 3 skipped**.
- Compilation Python (`py_compile`) : OK.
- AppTest Streamlit sur la base FreeDB réelle (lecture seule) : 10 pages chargées sans exception.
- Les 3 tests skippés sont les tests MySQL d'intégration nécessitant une base `_test` dédiée ;
  l'utilisateur FreeDB n'a pas le privilège de créer une autre base.

## Bloqué / non vérifiable depuis cet environnement
- **Déploiement public Streamlit Cloud** : l'URL
  `https://exambigdata-uynwbb3dfyjkpo4hrnpqpn.streamlit.app/` répond `303` vers
  `share.streamlit.io` (authentification viewer). Aucun compte/API Streamlit Cloud accessible ;
  la validation fonctionnelle publique reste donc à faire depuis un compte autorisé.
- **Tests MySQL d'intégration** : impossibles sans base `_test` autorisée (privilège manquant).
- **ECC** : non installé dans l'environnement ; méthodologie et agents natifs utilisés.

## Actions recommandées
1. Depuis un compte Streamlit Cloud autorisé : vérifier les secrets (`DATABASE_URL`, `SECRET_KEY`),
   redéployer, tester `/_stcore/health` et les parcours ADMIN/CHEF/MEMBRE.
2. Faire tourner les secrets exposés dans le chat ou d'anciens fichiers : mot de passe FreeDB,
   `ADMIN_PASSWORD`, `DEMO_PASSWORD`, `SECRET_KEY`, et tout token GitHub ayant circulé.
3. Fournir une base MySQL `_test` si l'exécution des tests d'intégration MySQL est souhaitée.

## Fichiers principaux du lot
- `services.py`, `streamlit_app.py`, `app/auth/routes.py`
- `tests/test_audit.py`, `tests/schema_sqlite.sql`, `tests/test_mysql_integration.py`
- `scripts/migrate_audit_log.py`, `scripts/create_admin.py`
- `LIVRABLES_BD1/06_SQL/migration_audit_log.sql`, `LIVRABLES_BD1/06_SQL/schema_mysql.sql`
- `.streamlit/config.toml`, `.devcontainer/devcontainer.json`, `.gitignore`
- Documentation : `AUDIT_REPORT.md`, `SECURITY.md`, `TEST_REPORT.md`, `CHANGELOG.md`,
  `ARCHITECTURE.md`, `DATABASE.md`, `USER_GUIDE.md`, `ADMIN_GUIDE.md`, `DEPLOYMENT.md`, `README.md`
