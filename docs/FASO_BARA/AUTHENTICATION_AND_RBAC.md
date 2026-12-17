---
noteId: "e91b03c0f9b311f19e1eeb5657188fa5"
tags: []

---

# Authentification & RBAC

## Authentification
- Inscription publique: crée un compte `MEMBRE` actif (hash Werkzeug, validation mot de passe).
- Connexion: email + mot de passe; refus si inactif/invalide; throttle 5 échecs/15 min.
- Session Streamlit: état serveur `st.session_state`; expiration 8h.
- Déconnexion: audit LOGOUT puis purge complète de la session.

## RBAC
Rôles: ADMIN, CHEF_PROJET, MEMBRE.
- ADMIN: administration globale.
- CHEF_PROJET: gestion contenu de son organisation.
- MEMBRE: consultation/contribution selon affectations.

Voir `10_RBAC_PERMISSION_MATRIX.md`.

## Onboarding SaaS
Un MEMBRE sans organisation peut créer son espace (organisation + équipe) via "Mon espace"; promotion en CHEF_PROJET uniquement dans ce cas. Aucune auto-attribution ADMIN.
