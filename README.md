# FASO-BARA — Plateforme collaborative de gestion du travail

> Organisez. Collaborez. Avancez.

FASO-BARA est l'évolution produit/professionnelle du projet académique M1 IA & Data Science (DIT, BD1) : une application web de gestion collaborative d’organisations, équipes, projets, tâches, activités, documents et notifications.

- **Interface principale** : Streamlit (`streamlit_app.py`), multi-organisations, RBAC.
- **Socle Flask complémentaire** : authentification, dashboard, changement de mot de passe, CSRF et en-têtes de sécurité (`app/`).
- **Base** : MySQL / FreeDB (`PyMySQL`), schémas SQL dans `LIVRABLES_BD1/06_SQL/`.
- **Journal d'audit** : traçabilité centralisée (`audit_log`, chaîne d'intégrité SHA-256), consultation/export réservés aux administrateurs.
- **Contexte académique** : livrables BD1 conservés dans `LIVRABLES_BD1/` (voir `docs/FASO_BARA/ACADEMIC_COMPLIANCE.md`).
- **État** : fonctionnalités principales opérationnelles et testées localement/CI ; validation publique interactive complète réservée (voir `docs/FASO_BARA/FINAL_RELEASE_REPORT.md`).

## Prérequis
- Python 3.10+
- MySQL 8 (local, Docker ou FreeDB) avec une base dédiée

## Installation locale
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Renseigner DATABASE_URL, SECRET_KEY, ADMIN_PASSWORD, DEMO_PASSWORD dans .env
```

## Base de données
- Schéma complet MySQL : `LIVRABLES_BD1/06_SQL/schema_mysql.sql`
  (**script de recréation avec DROP : ne pas lancer sur une base déjà utilisée**).
- Migration incrémentale non destructive du stockage documentaire :
  `LIVRABLES_BD1/06_SQL/migration_document_blob.sql`.
- Migration non destructive du journal d'audit et du suivi des connexions :
  `LIVRABLES_BD1/06_SQL/migration_audit_log.sql` ou
  `python scripts/migrate_audit_log.py` (crée uniquement les tables manquantes).
- Le seed est idempotent et ne s’exécute que sur la base configurée dans `.env` :
```bash
python scripts/seed_demo.py
# Rotation admin + réinitialisation des comptes de démo :
ROTATE_ADMIN=1 RESET_DEMO_PASSWORDS=1 python scripts/seed_demo.py
```
- Création d’un administrateur sans mot de passe codé en dur :
```bash
ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='<mot de passe fort>' python scripts/create_admin.py
```

## Lancer l’application
```bash
# Interface principale
streamlit run streamlit_app.py

# Socle Flask
export FLASK_APP=app.py
flask run
```

## Tests
```bash
python3 -m pytest -q
# Tests MySQL réels (base de test dédiée, nom terminé par _test) :
TEST_MYSQL_URL='mysql+pymysql://USER:PASSWORD@127.0.0.1:3308/DBNAME_test?charset=utf8mb4' \
  python3 -m pytest tests/test_mysql_integration.py -q
```

Dernier résultat : **27 passed, 3 skipped** (détails dans `TEST_REPORT.md`).

## Comptes de démonstration
Créés par `scripts/seed_demo.py` :
`admin@example.com`, `chef@example.com`, `membre@example.com`, `multi@example.com`,
`chef.ong@example.com`, `membre.ong@example.com`.

Les mots de passe ne sont **pas** versionnés : ils sont définis via `ADMIN_PASSWORD` et
`DEMO_PASSWORD` dans `.env`, jamais affichés dans les rapports.

## Sécurité
- `.env`, `.streamlit/secrets.toml` et les sauvegardes sont ignorés par Git.
- Ne jamais committer de mot de passe, token ou URI de base complète.
- Flask : CSRF Flask-WTF, cookies `HttpOnly`/`SameSite`, verrouillage serveur après
  échecs de connexion, en-têtes de sécurité, contrôles RBAC côté serveur.
- Streamlit : contrôles RBAC côté serveur, documents stockés en base (`document_blob`),
  échappement HTML des contenus utilisateur (XSS), mots de passe complexes, limitation
  serveur des tentatives de connexion (`login_attempt`), erreurs techniques non exposées.
- Journal d'audit : événements d'authentification, CRUD métier, documents, administration ;
  horodatage UTC, acteur côté serveur, chaîne SHA-256 vérifiable, export CSV journalisé.
  Voir `SECURITY.md` et `AUDIT_REPORT.md`.

## Livrables
Voir `LIVRABLES_BD1/` (audit, conception, SQL, interfaces, tests, guide de déploiement)
et `PROJECT_CONTINUITY/` (état, décisions, tâches, reprise).
