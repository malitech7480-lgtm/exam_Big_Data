---
noteId: "0f9f54a1f9ab11f19e1eeb5657188fa5"
tags: []

---

# Authentication & Session Audit

## BUG-001 Déconnexion (P0) — PASS
- Cause: `NameError: logout_user` (fonction inexistante).
- Correction: appel `logout()` + purge `st.session_state` (sauf tentative login verrouillage), reset état, rerun.
- Preuves: py_compile PASS; pytest 27/0/3; AppTest DB SQLite isolée:
  - admin login OK -> clic Déconnexion -> retour écran connexion, `user_id=None`.
  - login membre après déconnexion OK; menus admin absents (pas Organisations/Utilisateurs admin/Journal d'audit).

## Scénarios demandés
- Connexion ADMIN/CHEF_PROJET/MEMBRE -> déconnexion: PARTIAL (ADMIN/MEMBRE vérifiés AppTest; CHEF_PROJET non rejoué cette passe mais même chemin code).
- Déconnexion -> nouvelle connexion autre compte: PASS (admin puis membre).
- Déconnexion -> accès page protégée/refresh/back/double clic/session expirée/erreur réseau: NOT TESTED (E2E navigateur complet non exécuté cette passe).
- Sessions expirées: code présent (8h) — NOT TESTED E2E.

## Sécurité session
- Purge état session au logout: PASS (code + test).
- RBAC côté serveur: PASS (tests existants).
