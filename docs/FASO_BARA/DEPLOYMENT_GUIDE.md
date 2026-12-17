---
noteId: "e91b2ad2f9b311f19e1eeb5657188fa5"
tags: []

---

# Guide déploiement — FASO-BARA

## Stack cible
Python + Streamlit + MySQL (SQLAlchemy/PyMySQL). Hébergement: Streamlit Community Cloud (compatible) ou VM/Render pour le socle Flask.

## Prérequis
- Repo GitHub `main` à jour.
- Secrets configurés côté plateforme (jamais en Git): `DATABASE_URL`, `SECRET_KEY`, éventuellement `ADMIN_PASSWORD`/`DEMO_PASSWORD` pour seed manuel contrôlé.
- Base MySQL accessible.

## Streamlit Community Cloud
1. Connecter le repo/branche `main` (owner requis).
2. Définir le fichier principal `streamlit_app.py`.
3. Configurer les secrets (DATABASE_URL, SECRET_KEY).
4. Déployer puis vérifier login/dashboard/navigation.
5. Vérifier les logs après déploiement.

## Vérifications post-déploiement
- Page login FASO-BARA s'affiche.
- Connexion admin/membre OK.
- Déconnexion purge session.
- Création espace/projet/tâche sur données autorisées.
- Aucun secret en logs.

## Blocages actuels
- Accès owner Streamlit Cloud/logs/secrets: BLOCKED (action propriétaire).
- Validation publique interactive post-dernier commit: NOT TESTED ici.
