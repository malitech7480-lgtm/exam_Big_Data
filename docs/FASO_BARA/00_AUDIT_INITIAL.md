---
noteId: "76ff9390f9af11f19e1eeb5657188fa5"
tags: []

---

# Audit initial (FASO-BARA / ex-EXAM BIG DATA)

## Périmètre audité
- UI: `streamlit_app.py` (Streamlit, RBAC, dashboard, CRUD, auth).
- Backend: `services.py` (RBAC serveur, audit SHA-256, validations, login throttle).
- Flask parallèle: `app/` (auth/dashboard/CSRF/headers).
- DB: `LIVRABLES_BD1/06_SQL/schema_mysql.sql`, migration audit.
- Tests: `tests/` (pytest + AppTest + intégration MySQL skippée sans base _test).
- Config/déploiement: `.streamlit/config.toml`, `.devcontainer/devcontainer.json`, workflows GitHub.

## Ce qui fonctionne (preuves)
- Authentification, rôles ADMIN/CHEF_PROJET/MEMBRE, RBAC serveur.
- CRUD organisations/équipes/projets/tâches/activités/documents/notifications.
- Journal d'audit append-only + chaîne SHA-256 vérifiable.
- Dashboard stats réelles SQL + graphiques Plotly.
- 27 tests passés, 3 skips MySQL intégration (pas de base _test FreeDB).
- CI GitHub Actions verte. URL publique répond (200).

## Incomplet / risques
- Déploiement owner Streamlit/logs/secrets: BLOCKED (accès propriétaire).
- Rebranding visible incomplet ("EXAM BIG DATA" encore présent dans UI/docs).
- Tests MySQL réels non exécutés (pas de base isolée autorisée).
- E2E Playwright public post-changements: NOT TESTED.
- Performance: pas de mesures avant/après; caches non isolés à auditer.
- Récupération mot de passe: non implémentée (pas d'email service configuré).
- Secrets historiques exposés: rotation humaine requise.

## Conservé / non modifié
- Python/Streamlit/MySQL/SQLAlchemy/PyMySQL/Plotly.
- Base prod `freedb_qBrrljLI` non réinitialisée; `freedb_zTSUbT3l` intacte.
- Aucun DROP/TRUNCATE sur prod.
