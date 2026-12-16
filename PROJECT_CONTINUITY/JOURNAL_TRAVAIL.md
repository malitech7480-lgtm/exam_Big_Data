---
noteId: "f34ba870f76711f196983b9fb0ce4c21"
tags: []

---

# Journal de travail

> Chronologique, append-only.

## 2026-03-12 (session autonomie agents — initialisation continuité)
- **Agent** : coordinateur (assistant)
- **Objectif** : mettre en place `PROJECT_CONTINUITY/` et amorcer la checklist de reprise sans perte.
- **Fichiers** : création de `ETAT_PROJET.md`, `JOURNAL_TRAVAIL.md`, `TASK_BOARD.md`, `DECISIONS.md`, `AGENTS_STATUS.md`, `REPRISE_DEMAIN.md`, `SAUVEGARDE.md`.
- **Résultat** : structure de continuité créée ; travail fonctionnel existant non modifié fonctionnellement sauf fichiers de suivi.
- **Tests** : non exécutés dans cette étape (aucun changement code applicatif).
- **À faire** : audit rapide sujet vs Streamlit, compléter tâches dans le tableau, vérifier `git status`/push si cohérent.

## 2026-03-13 (session nocturne — avancement Streamlit)
- **Agent** : coordinateur (assistant)
- **Objectif** : T04/T05/T06/T09 partiels (UI Streamlit)
- **Fichiers** : `streamlit_app.py` (membres équipe, affectations `tache_assignee`, page Notifications), `PROJECT_CONTINUITY/ETAT_PROJET.md`.
- **Résultat** : `py_compile` OK, `pytest -q` : 4 passed, 1 warning. Modifications locales non committées à ce point (à sauvegarder).
- **Reste** : documents/upload UI, permissions fines par organisation, tests étendus, déploiement Cloud.

## 2026-12-14 (session de finalisation)
- **Objectif** : corriger le crash RBAC, compléter l’application, sécuriser Flask, tester et documenter.
- **Fichiers** : `services.py` (nouveau), `streamlit_app.py` (réécriture), `scripts/seed_demo.py`,
  tests (`conftest.py`, `test_services.py`, `test_app_pages.py`, `test_mysql_integration.py`),
  `app/__init__.py`, `app/models.py`, `app/main/routes.py`, `config.py`, `requirements.txt`,
  `Dockerfile`, `render.yaml`, `Procfile`, docs.
- **Base** : création non destructive de `document_blob` ; seed sur `freedb_qBrrljLI`.
- **Résultats** : `pytest` 19 passed/3 skipped sans MySQL ; 3/3 tests MySQL ; AppTest réel OK.
- **Sécurité** : ancien mot de passe admin rotaté ; purge des mentions en clair dans les docs ;
  CSRF/cookies/en-têtes Flask ; contrôles RBAC serveur.
- **Reste** : déploiement public (accès compte hébergeur requis) et relecture finale des livrables.

## 2026-12-14 (suite) — commit et push
- **Résultat** : commit `96de557` (`feat: complete BD1 app, RBAC, documents, tests and hardening`)
  poussé sur `origin/main` après ré-authentification GitHub (`gh auth login`).
- **Vérifications** : aucun secret dans les fichiers indexés ; `.env` et `secrets.toml` restent ignorés.
- **URL publique** : non fournie par un hébergeur ; les tunnels temporaires gratuits se sont révélés
  non fiables (interstitiels/throttling). Un tunnel cloudflared temporaire a permis un test public
  de connexion admin ; URL non permanente. T13 reste bloquée sans accès à un compte d’hébergement.

## 2026-12-14 (relecture livrables T14)
- **Objectif** : finaliser la relecture des livrables académiques et de la matrice.
- **Fichiers** : `LIVRABLES_BD1/README.md` (structure corrigée), `LIVRABLES_BD1/09_SUIVI/PROGRESSION.md`
  (étapes cochées), `LIVRABLES_BD1/PROGRESS.md`, `LIVRABLES_BD1/RAPPORT_FINAL_REMISE.md`,
  `LIVRABLES_BD1/01_AUDITS/AUDIT_FINAL.md`, `LIVRABLES_BD1/08_BASE_DE_DONNEES/documentation/RAPPORT_TESTS_BASE.md`,
  `PROJECT_CONTINUITY/ETAT_PROJET.md`, `PROJECT_CONTINUITY/TASK_BOARD.md`, `PROJECT_CONTINUITY/AGENTS_STATUS.md`,
  `PROJECT_CONTINUITY/REPRISE_DEMAIN.md`, `AGENTS.md`.
- **Vérifications réelles prises en compte** : connexion base dédiée `freedb_qBrrljLI` (MySQL 8.0.46,
  12 tables, 6 utilisateurs, 2 organisations, 3 équipes, 3 projets, 8 tâches) ; 30/30 requêtes SQL en
  lecture seule ; `pytest -q` : 19 passed/3 skipped sans MySQL.
- **Résultat** : T14 marquée DONE ; incohérences de chemins/état nettoyées. T13 reste BLOCKED
  (aucun accès compte hébergeur).
- **Nettoyage GitHub** : suppression des doublons SQL (copies de `schema_postgresql.sql`,
  `30_requetes_sql.sql`, `migration_document_blob.sql` hors de `LIVRABLES_BD1/05_SQL` et
  `LIVRABLES_BD1/06_SQL`) et du shim `scripts/create_demo_data.py` (doublon de `scripts/seed_demo.py`).
- **Docker** : build de l'image validé (`docker build -t bd1-exam-check .` → OK).

## 2026-12-14 (validation publique via tunnel cloudflared)
- **Objectif** : vérifier l'URL de démonstration temporaire avec un vrai navigateur (Playwright/Chrome).
- **URL** : `https://flashing-icon-advertisers-achievement.trycloudflare.com/` (tunnel cloudflared
  temporaire, non permanent).
- **Résultats** : `/_stcore/health` → `ok` ; page Streamlit chargée ; login admin
  (`admin@example.com`) OK ; login chef (`chef@example.com`) OK ; menu « Utilisateurs » masqué pour
  un non-admin (RBAC respecté). Aucune erreur console constatée.
- **Limite** : tunnel temporaire (quick tunnel), non une livraison permanente ; T13 reste bloqué
  sans accès à un compte hébergeur.

## 2026-12-16 — audit, sécurité et journal d'audit
- **Objectif** : sécuriser l'application, ajouter une traçabilité réelle et finaliser la documentation de reprise.
- **Code** : `services.py` (audit chaîné SHA-256, `audit_log`, `login_attempt`, throttle serveur,
  complexité mots de passe, validation documents), `streamlit_app.py` (page admin « Journal d'audit »,
  instrumentation audit, échappement HTML/XSS, erreurs génériques, expiration session 8 h),
  `app/auth/routes.py` (audit auth, throttle serveur, complexité).
- **Base réelle** : migration non destructive exécutée sur `freedb_qBrrljLI` via
  `scripts/migrate_audit_log.py` → 14 tables (`audit_log`, `login_attempt`), 3 événements,
  chaîne vérifiée `ok: true`. Base `freedb_zTSUbT3l` non touchée.
- **Tests** : `python3 -m pytest -q` → 27 passed, 3 skipped ; AppTest réel lecture seule →
  10 pages OK ; compilation Python OK.
- **Sécurité config** : `.streamlit/config.toml` `enableCORS=true`, XSRF activé ; devcontainer
  sans désactivation XSRF/CORS ; handoff nettoyé des secrets et ajouté au `.gitignore` ; scan
  des fichiers suivis sans fuite de secrets.
- **Docs** : `PROJECT_EXECUTION_STATUS.md`, `AUDIT_REPORT.md`, `SECURITY.md`, `TEST_REPORT.md`,
  `CHANGELOG.md`, `ARCHITECTURE.md`, `DATABASE.md`, `USER_GUIDE.md`, `ADMIN_GUIDE.md`,
  `DEPLOYMENT.md`, README et livrables mis à jour.
- **Reste bloqué** : validation publique Streamlit Cloud (`303` vers auth viewer), tests MySQL
  d'intégration sans base `_test` autorisée, rotation des secrets ayant circulé.
