---
noteId: "e91b2ad1f9b311f19e1eeb5657188fa5"
tags: []

---

# Audit sécurité (synthèse)

## Contrôles en place
- Hash mots de passe Werkzeug; pas de mot de passe clair.
- RBAC serveur (`services.py`) + rôles ADMIN/CHEF_PROJET/MEMBRE.
- Isolation multi-tenant: filtrage périmètre et contrôles `can_*`/`require_org_access`.
- Sessions: purge complète à la déconnexion; expiration 8h.
- Throttle login (5 échecs / 15 min) + audit.
- Validation mots de passe et documents (taille/extension/signature).
- Audit append-only SHA-256.
- CORS/XSRF Streamlit durcis; headers sécurité Flask.

## Vérifications
- Scan secrets fichiers suivis: aucun motif secret trouvé.
- Tests sécurité/isolation automatisés: PASS (SQLite isolé).

## Risques résiduels
- Secrets historiquement exposés dans échanges: rotation propriétaire requise.
- Pas d'accès logs/console Streamlit owner.
- E2E public post-deploy non exécuté.
- Intégration MySQL réelle non exécutée faute de base `_test`.
- Récupération mot de passe non implémentée (pas d'email service).

## Recommandations
- Rotation DB/SECRET_KEY/mots de passe seed/token GitHub.
- Activer MFA sur comptes GitHub/Streamlit.
- Ajouter tests MySQL CI sur base éphémère dédiée.
