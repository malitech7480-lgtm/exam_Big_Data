# PROGRESS — Projet BD1 (MySQL + FreeDB)

## Fait (2026-12-14)
- Audit initial, correction du crash RBAC (`user_org_id`/`can_manage_org_content` non définis).
- Création de `services.py` : RBAC multi-organisations, participants, affectations, documents,
  notifications, activités, validation, normalisation d’URI MySQL.
- Application Streamlit réécrite : dashboard, organisations, équipes/membres, projets/participants,
  tâches/affectations, activités, documents, notifications, mot de passe, administration utilisateurs.
- Stockage documentaire persistant en base (`document_blob`), migration non destructive appliquée
  sur `freedb_qBrrljLI`. Base `freedb_zTSUbT3l` non modifiée.
- Seed idempotent `scripts/seed_demo.py`, comptes de démonstration, rotation du mot de passe admin.
- Durcissement Flask : CSRF Flask-WTF, cookies, en-têtes de sécurité, verrouillage login,
  dashboard filtré par organisation, modèles associatifs/document.
- Tests : 19 passed/3 skipped sans MySQL ; 3/3 tests MySQL Docker ; AppTest base réelle OK.
- Déploiement préparé : `Dockerfile`, `render.yaml`, `Procfile`, `.dockerignore`.
- Relecture finale des livrables académiques et de la matrice (T14) : structure des livrables
  corrigée (`LIVRABLES_BD1/README.md`), progression `09_SUIVI/PROGRESSION.md` à jour,
  rapports mis en cohérence avec les vérifications réelles (connexion FreeDB, 30/30 requêtes).

## Reste
- Déploiement public : aucun accès authentifié à un hébergeur (Streamlit Cloud/Render/etc.).

## Sécurité
- Aucun mot de passe/URI secret committé. `.env` et `secrets.toml` ignorés.
- Ancien mot de passe admin rotaté ; ses mentions documentaires sont purgées.
