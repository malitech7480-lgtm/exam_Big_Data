---
noteId: "e91b51e0f9b311f19e1eeb5657188fa5"
tags: []

---

# Architecture technique — FASO-BARA

## Vue
- **Streamlit** (`streamlit_app.py`) : UI principale, navigation, formulaires, dashboard.
- **Services** (`services.py`) : RBAC, validations, audit, auth helpers, requêtes SQL paramétrées.
- **Flask socle** (`app/`) : auth/routes/templates/CSRF/headers (conservé).
- **MySQL** : données métier + `document_blob` + `audit_log` + `login_attempt`.
- **Plotly** : graphiques dashboard.

## Principes
- Contrôles d'accès côté serveur.
- SQL paramétré (`text()` + binds) ; fragments dynamiques limités aux IDs entiers validés.
- Aucun secret en code.
- Documents en BDD pour compatibilité hébergement éphémère.

## Déploiement
- GitHub Actions CI (pytest). 
- Streamlit Community Cloud pour UI principale.
