# Rapport final — Projet BD1 (état au 2026-12-13)

## URL / liens
- **GitHub** : https://github.com/malitech7480-lgtm/exam_Big_Data.git (branche `main`, commit initial poussé). Remote local nettoyé (sans token).
- **Application publique (URL)** : **Non déployée / non accessible publiquement** à ce jour. Aucune URL HTTP(S) de production fournie/vérifiée.

## Base de données MySQL (FreeDB) — état réel
- **Connexion testée (locale, avec `.env`)** : OK (`scripts/test_db_connection.py`).
- **Base dédiée projet** : `sql.freedb.tech:3306/freedb_qBrrljLI` (user `u_5Uj8hz`). Ancienne base `freedb_zTSUbT3l` **non modifiée** (conservée).
- **Schéma** : `LIVRABLES_BD1/06_SQL/schema_mysql.sql` appliqué sur la base dédiée → **11 tables** présentes (`organisation`, `utilisateur`, `equipe`, `equipe_membre`, `projet`, `projet_utilisateur`, `tache`, `tache_assignee`, `activite`, `document`, `notification`).
- **Données démo** : admin créé via `scripts/create_admin.py` → `admin@example.com` / mot de passe défini par env (`Admin123!` utilisé lors de la création locale). **À changer immédiatement** après première connexion (aucune fonction “changer mot de passe” UI implémentée dans ce squelette — à prévoir).

## Sécurité (actions effectuées)
- Token GitHub retiré de l’URL du remote (`git remote set-url` vers URL sans credentials).
- `.env` ignoré par Git (`.gitignore`) ; **non présent** dans l’index (`git ls-files .env` vide). Aucun secret committé dans le dépôt poussé (vérification manuelle des fichiers suivis : uniquement code/docs/assets).
- `.env.example` fourni sans valeurs réelles.
- **Reste à faire** : régénérer/révoquer le token GitHub si vous pensez qu’il a été exposé ailleurs ; activer 2FA sur le compte GitHub ; ne jamais coller de secrets dans le chat.

## Application Flask (locale)
- **Démarrage** : non exécuté en mode serveur persistant vérifié ici après les dernières modifications, mais code compile (`py_compile` OK sur modules principaux). Commandes : `pip install -r requirements.txt`, `.env` configuré, `flask run` ou `python app.py`.
- **Fonctionnalités vérifiées (code/revue)** : login/logout, protection route dashboard (`@login_required`), dashboard affiche compteurs/projets récents (requêtes SQLAlchemy). CRUD complets (org/équipes/projets/tâches/documents/notifications UI étendue) **non implémentés** dans ce squelette (hors périmètre minimal livré).
- **Autorisations / isolation multi-org** : **non implémentées** finement (pas de filtrage systématique par organisation/utilisateur au-delà du login). À renforcer avant usage réel.

## Tests
- `pytest` : **aucun test automatisé ajouté** (dossier `tests/` absent). Rapport : `LIVRABLES_BD1/07_TESTS/rapport_tests.md`.
- Tests manuels suggérés : connexion admin, accès dashboard, refus sans login.

## Migrations (Flask-Migrate/Alembic)
- Flask-Migrate présent dans deps mais **pas d’`migrations/` initialisé** dans le repo. Schéma appliqué directement via SQL sur base existante (approche “schema-first”). Pour évoluer sans risquer de recréer/supprimer : init migrations sur une base vide de test, puis `flask db stamp head` si l’état correspond, ou écrire migrations manuelles — **à faire avec précaution**, jamais `upgrade` destructif sur prod sans sauvegarde.

## Déploiement (préparation)
- Guide : `LIVRABLES_BD1/08_DEPLOIEMENT/guide_deploiement.md`.
- **Hébergeur app** (à choisir) : exemple Render/Railway/Fly.io — vérifier compatibilité réseau sortant vers `sql.freedb.tech:3306`, limites gratuit, cold start. **Base FreeDB reste externe**.
- Variables env en prod : `SECRET_KEY` fort, `DATABASE_URL=mysql+pymysql://...`, `FLASK_ENV/DEBUG` désactivés, `UPLOAD_FOLDER` persistant si uploads utilisés (sinon perte sur disque éphémère).
- **Gunicorn** : non ajouté aux `requirements.txt` (à ajouter si déploiement WSGI). Commande type : `gunicorn "app:create_app()"`.
- **Mode debug** : `app.run(debug=True)` uniquement en dev local ; en prod utiliser WSGI sans debug.

## Sauvegarde / restauration (MySQL FreeDB)
- Export : `mysqldump -h sql.freedb.tech -P 3306 -u u_5Uj8hz -p freedb_qBrrljLI > backup.sql` (saisir mot de passe, ne pas le mettre dans l’historique shell partagé).
- Restauration : `mysql -h sql.freedb.tech -P 3306 -u u_5Uj8hz -p freedb_qBrrljLI < backup.sql`
- Limites FreeDB : espace/connexions/durée selon offre — **faire des sauvegardes locales régulières**. Ne pas exécuter de DROP/TRUNCATE sans sauvegarde.

## Limites restantes (honêtes)
- Pas d’URL publique déployée ni test end-to-end en production.
- Pas de tests pytest automatisés.
- Pas de migrations versionnées initialisées.
- Fonctionnalités métier étendues (CRUD complet, rôles granulaires, isolation org stricte, uploads documentés en UI) incomplètes côté application (squelette livré).
- Compte admin démo présent avec mot de passe initial : **doit être changé**.

## Conclusion
Le dépôt GitHub est à jour, la base MySQL dédiée est créée et schématisée, la connexion est validée, et le token a été retiré de l’URL du remote. Le projet **n’est pas déclaré terminé** au sens “application publique déployée et testée en production” : déploiement et durcissement (tests, migrations, RBAC, changement mot de passe, HTTPS/cookies prod) restent à finaliser par un déploiement réel sur un hébergeur choisi.
