# Guide de déploiement (indicatif)

## Objectif
Déployer l’application Flask + PostgreSQL distant (ex. FreeDB ou PostgreSQL managé) avec URL publique.

## Étapes générales
1. **Code** : pousser sur GitHub (sans `.env`, sans secrets).
2. **Base** : créer une base PostgreSQL distante, exécuter `schema_postgresql.sql`, créer un admin (script adapté ou SQL).
3. **Hébergeur app** (exemples à vérifier au moment du déploiement) : Render, Railway, Fly.io, PythonAnywhere (selon contraintes gratuites).
4. **Variables d’environnement** sur l’hébergeur :
   - `SECRET_KEY` (fort, aléatoire)
   - `DATABASE_URL` (format `postgresql+psycopg://...` ou `postgresql://...` selon driver ; avec psycopg3 souvent `postgresql+psycopg://`)
   - `FLASK_ENV=production` (et désactiver debug)
5. **Démarrage** : `gunicorn app:app` (ajouter gunicorn aux dépendances si utilisé).
6. **HTTPS** : activé par le fournisseur en général.
7. **Fichiers uploadés** : sur PaaS avec disque éphémère, prévoir stockage persistant (volume) ou S3-compatible ; sinon les fichiers peuvent être perdus au redéploiement.

## Vérifications post-déploiement
- Connexion `/auth/login`
- Dashboard accessible après login
- Données persistantes après redémarrage (test CRUD minimal)

## Avertissement
Les offres gratuites peuvent avoir des limites (sommeil, quota DB, durée). Documenter la solution retenue et ses limites dans `AUDIT_FINAL` / rapport.
