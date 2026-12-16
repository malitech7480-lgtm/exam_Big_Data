---
noteId: "a85f6761f98411f19e1eeb5657188fa5"
tags: []

---

# Changelog

## [RELEASE-2026-12-16-AUDIT] — 2026-12-16

### Ajouté
- Journal d'audit `audit_log` avec chaîne d'intégrité SHA-256 (`services.audit_event`,
  `verify_audit_chain`) et page administrateur « Journal d'audit » (filtres, pagination,
  export CSV, vérification de chaîne).
- Table `login_attempt` et limitation serveur des tentatives de connexion (5 échecs / 15 min).
- Instrumentation d'audit de l'authentification, du CRUD métier, des documents, des
  notifications, des actions d'administration et de l'export du journal.
- `tests/test_audit.py` (6 tests), migration `LIVRABLES_BD1/06_SQL/migration_audit_log.sql`,
  script `scripts/migrate_audit_log.py`.
- Documentation : `PROJECT_EXECUTION_STATUS.md`, `AUDIT_REPORT.md`, `SECURITY.md`,
  `TEST_REPORT.md`, `ARCHITECTURE.md`, `DATABASE.md`, `USER_GUIDE.md`, `ADMIN_GUIDE.md`,
  `DEPLOYMENT.md`.

### Sécurisé
- Échappement HTML (XSS stocké) des contenus utilisateur dans l'interface Streamlit.
- Validation des documents par liste blanche d'extensions et signatures binaires.
- Politique de complexité des mots de passe (Streamlit, Flask, CLI admin).
- Messages d'erreur génériques côté utilisateur ; détails réservés aux logs serveur.
- `enableCORS=true` et protection XSRF Streamlit ; suppression des options insécurisées du
  devcontainer.
- Nettoyage des secrets du handoff et ajout au `.gitignore`.

### Modifié
- `schema_mysql.sql` et `tests/schema_sqlite.sql` incluent `audit_log` et `login_attempt`.
- Test d'intégration MySQL : document de test renommé en `.txt` conforme à la liste blanche.
- Marqueur de version `APP_BUILD_VERSION.txt` : `RELEASE-2026-12-16-AUDIT`.
- `README.md` actualisé (audit, sécurité, migration).

### Exploitation
- Migration non destructive exécutée sur FreeDB `freedb_qBrrljLI` : 14 tables, chaîne d'audit
  valide. Base `freedb_zTSUbT3l` non touchée.

## [RELEASE-2026-12-14-FINAL] — 2026-12-14
- Livraison académique initiale : interface Streamlit complète, socle Flask durci, schéma MySQL
  12 tables avec `document_blob`, tests initiaux (21 passed, 3 skipped), livrables DOCX/PDF et
  maquettes.
