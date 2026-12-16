---
noteId: "aba9b060f98411f19e1eeb5657188fa5"
tags: []

---

# Architecture

## Vue d'ensemble
- **Interface principale** : `streamlit_app.py` (application multi-pages, authentification par
  session, navigation par page, composants HTML échappés).
- **Couche métier et sécurité** : `services.py` (RBAC, isolation multi-organisations, audit,
  limitation des connexions, validation des documents et mots de passe).
- **Socle Flask conservé** : `app/` (`app/auth`, `app/main`), protégé par CSRF, cookies durcis
  et en-têtes de sécurité ; utilisé comme socle secondaire.
- **Base de données** : MySQL 8 (FreeDB `freedb_qBrrljLI`) via SQLAlchemy + PyMySQL ; SQLite
  possible en développement local et pour les tests.
- **Scripts** : `scripts/migrate_audit_log.py`, `scripts/seed_demo.py`,
  `scripts/create_admin.py`, `scripts/verify_sql_queries.py`.
- **Déploiement** : `Dockerfile`, `render.yaml`, `Procfile`, `.streamlit/config.toml`.

## Flux applicatif
1. L'utilisateur s'authentifie ; les tentatives sont contrôlées par `login_attempt` et auditées.
2. La session porte l'identité et l'organisation ; chaque action appelle `services.py`.
3. Les contrôles d'accès sont refaits côté serveur avant lecture/écriture.
4. Les actions sensibles écrivent un événement dans `audit_log` (chaîne SHA-256).
5. Les documents sont stockés dans `document_blob` ; les anciens fichiers locaux restent lus
   en repli.

## Pages Streamlit
Tableau de bord, Organisations, Équipes, Projets, Tâches, Activités, Documents, Notifications,
Mot de passe, Utilisateurs (admin), Journal d'audit (admin).

## Documentation détaillée
Voir `LIVRABLES_BD1/01_ARCHITECTURE/`, `LIVRABLES_BD1/02_MODELE_DONNEES/` et
`LIVRABLES_BD1/06_SQL/`.
