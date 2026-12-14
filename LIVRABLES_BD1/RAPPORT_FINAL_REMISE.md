# Rapport final de remise — Plateforme gestion projets/tâches/activités (BD1)

## 1. Contexte et objectif du sujet (extrait)
- Projet académique M1 IA (DIT) : conception puis réalisation d’une plateforme de gestion collaborative (organisations, équipes, projets, tâches, activités/journal, documents, notifications), base MySQL/PostgreSQL selon directives, livrables modélisation + application web.
- Documents de référence (non modifiés) : `Seujet.docx`, `Dossier_conception_plateforme_gestion_projets_M1_IA.docx`.

## 2. Architecture finale (constatée)
- **Backend** : Flask (Python 3.10), blueprints `auth`, `main`.
- **ORM/Migrations** : Flask-SQLAlchemy, Flask-Migrate (dépendances présentes ; **migrations non initialisées** dans le dépôt).
- **Base de données** : MySQL (FreeDB) via `PyMySQL`, URI dans `.env` (`DATABASE_URL=mysql+pymysql://...`).
- **Frontend** : Jinja2 + Bootstrap (CDN) + CSS léger.
- **Auth** : Flask-Login, hash mots de passe (Werkzeug).

## 3. Technologies
Python, Flask, SQLAlchemy, PyMySQL, cryptography, python-dotenv, Jinja2, Bootstrap 5, pytest (smoke test ajouté).

## 4. Fonctionnalités réalisées (vérifiées)
- Connexion/déconnexion (`/auth/login`, `/auth/logout`), protection du dashboard (`@login_required`).
- Dashboard : compteurs (projets, tâches, notifications non lues) et liste projets récents (requêtes SQLAlchemy).
- Schéma MySQL projet appliqué sur base dédiée (`LIVRABLES_BD1/06_SQL/schema_mysql.sql`) : 11 tables.
- Script création admin (`scripts/create_admin.py`) ; admin de démo créé localement (`admin@example.com`, mot de passe initial `Admin123!` **à changer**).
- Application démarre en local (`python app.py` / `flask run`) — serveur dev vérifié au démarrage.

## 5. Structure base de données (MySQL dédiée)
Base : `sql.freedb.tech:3306/freedb_qBrrljLI` (utilisateur `u_5Uj8hz`). Tables : `organisation, utilisateur, equipe, equipe_membre, projet, projet_utilisateur, tache, tache_assignee, activite, document, notification`. Schéma de référence : `LIVRABLES_BD1/06_SQL/schema_mysql.sql`. Ancienne base `freedb_zTSUbT3l` (14 tables autres) **non modifiée**.

## 6. Modélisation (livrables)
Présents sous `LIVRABLES_BD1/` : audits, études/besoins, MCD/MLD/contraintes/dictionnaire (markdown + Mermaid), SQL (MySQL + archives Postgres), maquettes HTML, extensions, guides. Cohérence globale documentaire fournie ; certains exports binaires (DOCX/PDF) peuvent être incomplets selon environnement (à finaliser manuellement si besoin).

## 7. Tests exécutés
- `python3 -m pytest -q` : **1 passed, 1 warning** (test smoke `tests/test_smoke.py` : import/création app).  
- Connexion DB : `scripts/test_db_connection.py` — **OK**.  
- Lancement app : démarrage Flask dev vérifié (arrêt manuel après démarrage).

## 8. Liens
- **GitHub** : https://github.com/malitech7480-lgtm/exam_Big_Data.git (branche `main`, synchronisée). Commits récents incluent `6d0f6a4` (Streamlit étendu : projets, tâches, mdp, admin lecture) et `fbcd843` (entrée Streamlit initiale).
- **App publique (Flask)** : aucune URL vérifiée (non déployée).
- **App Streamlit** : `streamlit_app.py` présent, pages (dashboard, projets, tâches, changement mdp, utilisateurs admin lecture, création projet simplifiée si ADMIN/CHEF_PROJET). Déploiement Streamlit Community Cloud **non effectué** depuis cet environnement (à faire via l’interface Streamlit avec Secrets `DATABASE_URL`).

## 9. Livrables disponibles (repères)
- `LIVRABLES_BD1/00_AUDIT/*`, `01_ARCHITECTURE/*`, `02_PRESENTATION_PROJET/*`, `03_DOSSIER_TECHNIQUE/*`, `04_MODELISATION/*`, `05_SQL/*`, `06_INTERFACES/*`, `06_SQL/*` (dont `schema_mysql.sql`), `07_EXTENSIONS/*`, `07_TESTS/*`, `08_DEPLOIEMENT/*`, `09_SUIVI/*`, scripts `scripts/create_admin.py`, `scripts/create_demo_data.py`, `RAPPORT_FINAL.md`, ce fichier.

## 10. Limites restantes
- Déploiement public (URL) non réalisé/testé.
- Pas de migrations Alembic versionnées initialisées (schéma SQL appliqué manuellement).
- CRUD/complet côté Streamlit limité (ex. pas d’édition avancée projets/tâches, pas de gestion complète équipes/orgs/commentaires/documents en UI) — à approfondir selon priorités sujet.
- Mot de passe admin historique à changer (`/auth/change-password` ou équivalent Streamlit).
- Couverture tests automatique limitée (4 tests Flask) ; pas de tests Streamlit automatisés complets dans ce dépôt.
- Accès réseau FreeDB depuis certains hébergeurs cloud doit être vérifié au déploiement.

## 11. Instructions démonstration (rapide)
1. `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
2. Configurer `.env` (MySQL FreeDB dédiée `freedb_qBrrljLI`) — ne jamais committer.
3. `python scripts/test_db_connection.py`
4. Appliquer `LIVRABLES_BD1/06_SQL/schema_mysql.sql` si base vide, puis `python scripts/create_admin.py` (optionnel) ; un admin peut aussi exister.
5. `flask run` → http://127.0.0.1:5000/auth/login
6. Se connecter, utiliser “Mot de passe” pour changer le secret, vérifier dashboard.

## 12. Tableau de conformité (exigences sujet — synthèse honnête)
| Exigence (sujet) | État | Preuve / commentaire |
|---|---|---|
| Analyse besoins / règles de gestion (docs) | Partiellement terminé | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/*`, à aligner avec l’implémentation finale |
| MCD/MLD/MPD et dictionnaire | Partiellement terminé | Markdown/Mermaid/SQL présents |
| Schéma SQL MySQL + scripts | Terminé (base dédiée) | `LIVRABLES_BD1/06_SQL/schema_mysql.sql`, 11 tables sur `freedb_qBrrljLI` |
| 30 requêtes SQL demandées | Partiellement terminé | Fichiers présents ; exécution exhaustive non refaite ici |
| Application web Flask | Partiellement terminé | Auth, logout, changement mdp, dashboard ; CRUD complet non exhaustif |
| Auth/permissions sécurisées | Partiellement terminé | Hash, login requis, sessions Flask-Login ; RBAC fin à renforcer |
| Tests automatisés | Partiellement terminé | `pytest` : 4 passed (smoke + routes auth) |
| Dépôt GitHub synchronisé | Terminé | Push effectué vers `main` (commits jusqu’à `0541713`) |
| Application déployée publiquement + URL testée | Non terminé | Pas d’URL |
| Guide de démonstration | Terminé (brouillon) | Section 11 + `AGENTS.md`, `08_DEPLOIEMENT/guide_deploiement.md` |

**Conclusion** : dépôt synchronisé, base MySQL dédiée en place, app Flask minimale améliorée (changement de mot de passe, tests de base, Procfile/gunicorn prêts). Il manque déploiement public vérifié, couverture fonctionnelle/RBAC complète et migrations versionnées pour une livraison sans réserve.