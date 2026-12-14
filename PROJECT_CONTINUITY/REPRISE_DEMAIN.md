# Reprise demain (à lire en premier)

## INSTRUCTIONS POUR LA PROCHAINE SESSION

1. Lire `PROJECT_CONTINUITY/ETAT_PROJET.md`, `TASK_BOARD.md`, `JOURNAL_TRAVAIL.md`.
2. Vérifier `git status`, `git log --oneline -10`, `git remote -v`.
3. Relancer `python3 -m pytest -q` puis les tests MySQL avec une base `_test`.
4. Ne pas modifier `freedb_zTSUbT3l`. Ne jamais committer `.env`/secrets.

### État au 2026-12-14
- Application Streamlit complète et testée sur FreeDB (RBAC multi-organisations, projets, tâches,
  affectations, activités, documents persistés en base, notifications).
- Socle Flask durci (CSRF, cookies, en-têtes, verrouillage login, dashboard filtré).
- **22 tests** attendus avec MySQL (`19 passed, 3 skipped` sans `TEST_MYSQL_URL`).
- Fichiers de déploiement prêts : `Dockerfile`, `render.yaml`, `Procfile`.

### Prochaine priorité
- Débloquer T13 : authentification sur un hébergeur (Streamlit Community Cloud ou Render),
  configurer `DATABASE_URL` et `SECRET_KEY`, puis vérifier l’URL publique et les parcours.
- T14 (relecture finale des livrables académiques et de la matrice) : terminée.

### Dernier état publié
- Commit `8ec2d62` sur `origin/main` (2026-12-14 ; nettoyage GitHub, relecture T14, matrice de conformité complète).
- Aucune URL publique permanente : T13 bloquée sans accès au compte d’hébergement.
- URL de démonstration temporaire (cloudflared) : `https://flashing-icon-advertisers-achievement.trycloudflare.com/`
  (connexion admin testée ; non permanente).

### Commandes utiles
```bash
python3 -m pytest -q
TEST_MYSQL_URL='mysql+pymysql://USER:PASSWORD@127.0.0.1:3308/DBNAME_test?charset=utf8mb4' \
  python3 -m pytest tests/test_mysql_integration.py -q
streamlit run streamlit_app.py
```
