# État du projet (source de vérité)

- **Date de mise à jour** : 2026-12-16
- **Projet** : Plateforme de gestion collaborative de projets/tâches/activités (BD1, M1 IA & Data Science, DIT)
- **Répertoire** : `/home/anonymous/Documents/data_base/Examen`
- **Dépôt** : `https://github.com/malitech7480-lgtm/exam_Big_Data.git`
- **Branche** : `main`
- **Base de référence des commits avant ce lot** : `f0a38b2`, `1bfe652`.
- **Dernier commit (à mettre à jour après push final)** : inscription dynamique + livrables académiques (DOCX/PDF, MCD PNG/PDF, 10 maquettes, UC13-UC15).

## Architecture actuelle
- **Interface principale** : `streamlit_app.py` (auth, dashboard, organisations, équipes, projets,
  tâches, activités, documents, notifications, changement de mot de passe, administration utilisateurs).
- **RBAC** : `services.py` (périmètres multi-organisations, participants projets, affectations,
  documents, notifications, contrôles serveur).
- **Socle Flask conservé** : `app/` (login/logout, dashboard filtré, changement de mot de passe),
  CSRF Flask-WTF, cookies `HttpOnly`/`SameSite`, en-têtes de sécurité, verrouillage après échecs.
- **Base** : MySQL 8 / FreeDB, base dédiée `freedb_qBrrljLI` (14 tables avec `document_blob`,
  `audit_log` et `login_attempt`). La base étrangère `freedb_zTSUbT3l` n’est pas modifiée.
- **Audit / sécurité** : journal `audit_log` chaîné SHA-256, limitation serveur des connexions
  (`login_attempt`), complexité des mots de passe, validation des documents par liste blanche,
  échappement HTML (XSS), page admin « Journal d'audit » avec export CSV et vérification de chaîne.
- **Configuration** : `.env` local non versionné ; `DATABASE_URL`, `SECRET_KEY`, `UPLOAD_FOLDER`,
  `ADMIN_PASSWORD`, `DEMO_PASSWORD`. Les secrets Streamlit peuvent venir de `st.secrets`.

## État fonctionnel vérifié
- Comptes de démonstration seedés : 6 utilisateurs, 2 organisations, 3 équipes, 3 projets,
  8 tâches, activités, notifications et 2 documents en base.
- CRUD Streamlit opérationnel : organisations (admin), équipes/membres, projets/participants,
  tâches/affectations, activités/commentaires, documents (stockage `document_blob`), notifications.
- Isolation des projets/tâches/documents par organisation et participation, avec contrôles serveur.
- Menus Organisations et Utilisateurs masqués aux non-administrateurs.
- Mot de passe admin historique rotaté ; aucun mot de passe en clair dans les fichiers versionnés.

## Tests vérifiés
- `python3 -m pytest -q` : **27 passed, 3 skipped** (les 3 tests MySQL sont ignorés sans `TEST_MYSQL_URL`).
- `TEST_MYSQL_URL=... python3 -m pytest tests/test_mysql_integration.py -q` : **3 passed** (contrôle
  antérieur sur base `_test` Docker) ; impossible sur FreeDB faute de privilège de création de base.
- AppTest Streamlit sur la base FreeDB réelle (lecture seule) : 10 pages chargées sans exception,
  dont « Journal d'audit ».
- Chaîne d'audit base réelle : 3 événements, `verify_audit_chain` → `ok: true`.
- `python3 scripts/verify_sql_queries.py` : **30/30 requêtes SQL** exécutées en lecture seule.

## Suivi
- T14 (relecture des livrables académiques et de la matrice) : **terminée** (structure des
  livrables corrigée dans `LIVRABLES_BD1/README.md`, progression `LIVRABLES_BD1/09_SUIVI/PROGRESSION.md`
  à jour, sections incohérentes nettoyées).

## Risques / blocages connus
- **Déploiement public non finalisé** : aucun accès authentifié à Streamlit Community Cloud,
  Render, Railway, Fly, Heroku ou Vercel. Les fichiers `Dockerfile`, `render.yaml` et `Procfile`
  sont préparés ; une connexion au compte d’hébergement reste nécessaire.
- **URL de démonstration temporaire (cloudflared)** : `https://flashing-icon-advertisers-achievement.trycloudflare.com/`
  (test public de connexion admin réussi ; test navigateur : page chargée, login admin OK,
  login chef OK, menu « Utilisateurs » masqué pour un non-admin ; URL non permanente, ne pas
  considérer comme livraison).
- Connectivité FreeDB depuis certains hébergeurs à confirmer (le port MySQL doit être joignable).
- Ne jamais committer `.env`, `.streamlit/secrets.toml`, sauvegardes ou tokens.
