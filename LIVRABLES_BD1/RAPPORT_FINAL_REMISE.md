# Rapport final de remise — Plateforme gestion projets/tâches/activités (BD1)

## 1. Objet
Projet académique M1 IA & Data Science (DIT) : conception et réalisation d’une plateforme
collaborative de gestion d’organisations, équipes, projets, tâches, activités, documents et
notifications. Documents de référence non modifiés : `Seujet.docx`,
`Dossier_conception_plateforme_gestion_projets_M1_IA.docx`.

## 2. Architecture livrée
- **Interface principale** : Streamlit (`streamlit_app.py`).
- **Services métier partagés** : `services.py` (RBAC, périmètres multi-organisations, documents,
  notifications, activités, validation).
- **Socle Flask conservé et durci** : `app/` (auth, dashboard filtré, changement de mot de passe,
  CSRF Flask-WTF, cookies, en-têtes de sécurité, verrouillage après échecs).
- **Base** : MySQL 8 / FreeDB, base dédiée `freedb_qBrrljLI`, 12 tables (dont `document_blob`).
- **Déploiement préparé** : `Dockerfile`, `render.yaml`, `Procfile`, `.dockerignore`.

## 3. Fonctionnalités réalisées
- Authentification, rôles ADMIN / CHEF_PROJET / MEMBRE, comptes actifs/inactifs.
- Organisations, équipes et membres ; création/édition/suppression contrôlées.
- Projets : CRUD, budget, dates, statut, priorité, équipe, participants.
- Tâches : CRUD, avancement, statut, priorité, affectations multiples ; mise à jour par les
  membres affectés.
- Activités/journal et commentaires horodatés.
- Documents : téléversement, téléchargement, suppression, stockage persistant en base.
- Notifications : génération métier, lecture, marquage lu, suppression des lues.
- Isolation des projets/tâches/documents par organisation, participation ou affectation.
- Administration utilisateurs : création, rôle, activation, réinitialisation de mot de passe.
- Changement de mot de passe (Streamlit et Flask).

## 4. Base de données et données de démonstration
- Base : `sql.freedb.tech:3306/freedb_qBrrljLI` (identifiants uniquement dans `.env`).
- La base étrangère `freedb_zTSUbT3l` n’a pas été modifiée.
- Migration non destructive : `LIVRABLES_BD1/06_SQL/migration_document_blob.sql`.
- Seed idempotent : `scripts/seed_demo.py` ; 6 utilisateurs, 2 organisations, 3 équipes,
  3 projets, 8 tâches, activités, notifications et 2 documents.
- Comptes : `admin@example.com`, `chef@example.com`, `membre@example.com`, `multi@example.com`,
  `chef.ong@example.com`, `membre.ong@example.com`. Mots de passe dans `.env` uniquement.

## 5. Tests exécutés
- `python3 -m pytest -q` → **19 passed, 3 skipped** (tests MySQL ignorés sans variable dédiée).
- `TEST_MYSQL_URL=... python3 -m pytest tests/test_mysql_integration.py -q` → **3 passed**.
- Total avec MySQL : **22 tests passés**.
- Couverture : RBAC et isolation, validations, documents, notifications, Flask/CSRF,
  pages Streamlit (AppTest), schéma et requêtes MySQL réelles.
- `python3 scripts/verify_sql_queries.py` → **30/30 requêtes SQL** exécutées en lecture seule.
- AppTest sur la base FreeDB réelle : pages principales admin/chef/membre chargées sans exception.

## 6. Sécurité
- Mots de passe hashés (Werkzeug), aucune valeur secrète dans le dépôt.
- CSRF Flask-WTF, cookies `HttpOnly`/`SameSite`, cookies sécurisés en production.
- En-têtes `X-Content-Type-Options`, `X-Frame-Options`, CSP, HSTS en HTTPS.
- Verrouillage temporaire après échecs de connexion Flask.
- Contrôles d’autorisation côté serveur pour les mutations critiques.
- Ancien mot de passe admin rotaté ; ses mentions documentaires ont été supprimées.
- `.env`, `.streamlit/secrets.toml`, sauvegardes et tokens exclus par `.gitignore`.

## 7. Déploiement
- Configurations prêtes pour Streamlit Cloud, Render (Docker) et Procfile.
- **Aucune URL publique validée** : aucun accès authentifié à un compte d’hébergement n’était
  disponible dans l’environnement d’exécution. Cette étape ne peut pas être déclarée terminée
  sans connexion au compte cloud et vérification réelle de l’URL.
- Variables à configurer chez l’hébergeur : `DATABASE_URL`, `SECRET_KEY` ; éventuellement
  `ADMIN_PASSWORD`/`DEMO_PASSWORD` pour le seed.

## 8. Livrables et reprise
- `README.md` : installation, tests, comptes, sécurité.
- `LIVRABLES_BD1/` : audits, conception, SQL, interfaces, tests, déploiement.
- `PROJECT_CONTINUITY/` : état, décisions, journal, tâches, sauvegarde, reprise.
- `tests/` : suite pytest complète (SQLite, Flask, AppTest, MySQL).

## 9. Limites restantes
- Déploiement public non finalisé (authentification hébergeur requise).
- Aucune : les 30 requêtes SQL ont été exécutées en lecture seule sur la base finale.
- Vérification de la connectivité MySQL FreeDB depuis l’hébergeur choisi.

## 10. Conclusion
La plateforme est fonctionnelle localement, couverte par 22 tests avec MySQL et reliée à la base
dédiée. La livraison est complète sur le plan fonctionnel et documentaire ; seule la mise en
ligne publique reste bloquée par l’absence d’accès à un compte d’hébergement.
