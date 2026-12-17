---
noteId: "0f9f54a2f9ab11f19e1eeb5657188fa5"
tags: []

---

# Bugs & Fixes

| ID | Gravité | Module | Reproduction | Cause racine | Correction | Test non-régression | Statut |
|---|---|---|---|---|---|---|---|
| BUG-001 | P0 | Auth/Session (`streamlit_app.py`) | Connexion puis clic « Déconnexion » => `NameError: name 'logout_user' is not defined` (render_sidebar/main) | Bouton appelait `logout_user()` inexistant; la fonction définie était `logout()` | `logout_user()` remplacé par `logout()`; `logout()` purge les clés session (anti-fuite inter-utilisateur), réinitialise l’état puis `st.rerun()` | pytest 27 passed/0 failed/3 skipped; AppTest isolé: admin login->logout->session user_id None->login membre->menus admin absents | PASS (local/CI) |

## Bugs ouverts
- Aucun bug P0/P1 reproduit dans cette passe. PARTIAL (audit exhaustif non terminé).
