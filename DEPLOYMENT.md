---
noteId: "afa40f80f98411f19e1eeb5657188fa5"
tags: []

---

# Déploiement

## Fichiers fournis
- `Dockerfile` (Python 3.11, utilisateur non-root, healthcheck `/_stcore/health`).
- `render.yaml` (blueprint Render, variables secrètes à renseigner).
- `Procfile` (plateformes PaaS compatibles).
- `.streamlit/config.toml` (CORS et XSRF activés, upload limité à 20 Mo).

## Streamlit Community Cloud
1. Se connecter avec le compte GitHub propriétaire du dépôt.
2. Créer l'application sur `malitech7480-lgtm/exam_Big_Data`, branche `main`, fichier
   `streamlit_app.py`.
3. Renseigner les secrets : `DATABASE_URL`, `SECRET_KEY` (et éventuellement `ADMIN_PASSWORD`,
   `DEMO_PASSWORD`).
4. Redéployer et vérifier `/_stcore/health`, puis les parcours ADMIN/CHEF/MEMBRE.

## Render (Docker)
Utiliser `render.yaml` ou configurer un Web Service Docker : port `8501`, healthcheck
`/_stcore/health`, variables `DATABASE_URL`, `SECRET_KEY`, `UPLOAD_FOLDER=/tmp/uploads`.

## État vérifié
- Le code et les configurations sont prêts.
- **Déploiement public non validé** : l'URL publique existante redirige (`303`) vers
  l'authentification viewer de Streamlit Cloud ; aucun compte/API de déploiement n'est accessible
  depuis l'environnement d'exécution. Voir `PROJECT_EXECUTION_STATUS.md`.
- La connectivité MySQL FreeDB depuis l'hébergeur reste à confirmer lors du déploiement.

## Vérifications post-déploiement
- `GET /_stcore/health` retourne `ok`.
- Connexion ADMIN, CHEF_PROJET, MEMBRE.
- Isolation inter-organisations.
- Upload/téléchargement de document et persistance.
- Événements visibles dans le Journal d'audit et chaîne valide.

Voir aussi `LIVRABLES_BD1/08_DEPLOIEMENT/guide_deploiement.md`.
