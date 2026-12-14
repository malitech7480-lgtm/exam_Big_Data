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
- **GitHub** : https://github.com/malitech7480-lgtm/exam_Big_Data.git (branche `main`). Dernier commit local présent : `d849b19` (non poussé au moment de ce rapport à cause d’une erreur 403 sur le push). Commit précédent : `e4e08ad`.
- **App publique** : **Aucune URL** (non déployée).

## 9. Livrables disponibles (repères)
- `LIVRABLES_BD1/00_AUDIT/*`, `01_ARCHITECTURE/*`, `02_PRESENTATION_PROJET/*`, `03_DOSSIER_TECHNIQUE/*`, `04_MODELISATION/*`, `05_SQL/*`, `06_INTERFACES/*`, `06_SQL/*`, `07_EXTENSIONS/*`, `07_TESTS/*`, `08_DEPLOIEMENT/*`, `09_SUIVI/*`, `RAPPORT_FINAL.md`, ce fichier.

## 10. Limites restantes
- Déploiement public non réalisé ; pas de Gunicorn/Procfile en place par défaut.
- Pas de migrations Alembic initialisées (schéma SQL appliqué manuellement).
- CRUD métier étendu, permissions fines par organisation/rôle au-delà du login, changement de mot de passe UI, gestion documents/notifications côté UI : partiellement absents (squelette minimal).
- Compte `admin@example.com` doit avoir son mot de passe changé immédiatement.
- `gh auth` non configuré sur la machine au moment du rapport (push impossible sans authentification valide).

## 11. Instructions démonstration (rapide)
1. `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
2. Configurer `.env` (MySQL FreeDB dédiée) — ne jamais committer.
3. `python scripts/test_db_connection.py`
4. (Si base vide) appliquer `LIVRABLES_BD1/06_SQL/schema_mysql.sql`, puis `python scripts/create_admin.py`
5. `flask run` → http://127.0.0.1:5000/auth/login
6. Se connecter, vérifier dashboard. Ne pas exposer les identifiants en démo.

## 12. Tableau de conformité (exigences sujet — synthèse honnête)
| Exigence (sujet) | État | Preuve / commentaire |
|---|---|---|
| Analyse besoins / règles de gestion (docs) | Partiellement terminé | Docs dans `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/*`, à aligner finement avec l’app finale |
| MCD/MLD/MPD et dictionnaire | Partiellement terminé | Fichiers markdown/Mermaid/SQL présents ; vérification croisée finale à renforcer |
| Schéma SQL MySQL + scripts | Terminé (base dédiée) | `schema_mysql.sql`, appliqué et vérifié (11 tables) |
| 30 requêtes SQL demandées | Partiellement terminé | Fichiers présents (Postgres/MySQL selon dossiers) ; exécution systématique non rejouée ici |
| Application web Flask | Partiellement terminé | Auth + dashboard fonctionnels ; CRUD métier complet non livré |
| Auth/permissions sécurisées | Partiellement terminé | Login/hash OK ; RBAC/filtrage org à approfondir |
| Tests automatisés | Partiellement terminé | 1 test smoke pytest passé ; couverture insuffisante |
| Dépôt GitHub synchronisé | Non terminé (local OK, push bloqué) | Repo distant existe ; push du dernier commit échoué (403), `gh` non auth |
| Application déployée publiquement + URL testée | Non terminé | Aucune URL |
| Guide de démonstration | Terminé (brouillon) | Section 11 ci-dessus + `AGENTS.md`/guides |

**Conclusion** : socle technique (DB MySQL dédiée, app Flask de base, docs, Git initialisé) en place ; il manque déploiement public, durcissement sécurité/RBAC, tests et couverture fonctionnelle complète pour une remise “clé en main” sans réserves.