---
noteId: "76ff9392f9af11f19e1eeb5657188fa5"
tags: []

---

# Architecture existante

## Stack
- Front/app: Streamlit (`streamlit_app.py`) — point d'entrée principal.
- Socle Flask: `app/` (auth, main routes, templates) — conservé.
- Services métier: `services.py` (RBAC, validations, audit, auth helpers, SQL paramétré).
- ORM/modèles: SQLAlchemy (`app/models.py`) + SQL direct paramétré dans services/Streamlit.
- DB: MySQL (FreeDB prod), schéma SQL versionné; SQLite isolé pour tests.
- Visualisation: Plotly.
- CI: GitHub Actions pytest.

## Données (multi-organisation)
Tables métier: organisation, utilisateur, equipe, equipe_membre, projet, projet_participant, tache, tache_assignee, activite, document, document_blob, notification, audit_log, login_attempt.
Isolation: contrôles côté service (`require_org_access`, `can_manage_*`, filtrage par `user_org_ids`).

## Auth/session
- Streamlit: `st.session_state` + expiration 8h + logout purge.
- Flask: Flask-Login + CSRF + cookies sécurisés + headers.
- Mots de passe: Werkzeug hash.

## Déploiement
- GitHub `main` -> Streamlit Community Cloud (app publique). Config `.streamlit/config.toml`.
