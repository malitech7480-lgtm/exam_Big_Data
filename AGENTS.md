# AGENTS / Contexte reprise (BD1)

## Contexte
- Projet académique M1 IA & Data Science (DIT) : plateforme de gestion
  organisations/équipes/projets/tâches/activités/documents/notifications.
- Sources non modifiées : `Seujet.docx`, `Dossier_conception_plateforme_gestion_projets_M1_IA.docx`.
- Livrables : `LIVRABLES_BD1/` ; continuité : `PROJECT_CONTINUITY/`.

## État (2026-12-14)
- Interface principale Streamlit complète (`streamlit_app.py`) + services RBAC (`services.py`).
- Socle Flask conservé/durci (`app/`) : CSRF, cookies, en-têtes, dashboard filtré.
- Base MySQL dédiée `freedb_qBrrljLI` ; **ne jamais modifier** `freedb_zTSUbT3l`.
- 12 tables, dont `document_blob` ; migration non destructive disponible.
- Tests : 19 passed/3 skipped sans MySQL ; **22 passed** avec MySQL ; AppTest base réelle OK.
- Déploiement public non finalisé : aucun accès authentifié à un hébergeur.
- Relecture finale des livrables académiques (T14) : terminée.
- Secrets uniquement dans `.env` / interface cloud ; jamais dans Git.

## Commandes utiles
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # remplir DATABASE_URL, SECRET_KEY, ADMIN_PASSWORD, DEMO_PASSWORD

streamlit run streamlit_app.py          # interface principale
export FLASK_APP=app.py && flask run    # socle Flask

python3 -m pytest -q
TEST_MYSQL_URL='mysql+pymysql://USER:PASSWORD@127.0.0.1:3308/DBNAME_test?charset=utf8mb4' \
  python3 -m pytest tests/test_mysql_integration.py -q
python scripts/verify_sql_queries.py    # 30 requêtes en lecture seule
python scripts/seed_demo.py
```

## Règles
- Ne jamais committer `.env`, `.streamlit/secrets.toml`, tokens, sauvegardes.
- Ne pas exécuter `DROP`/reset destructif sur la base distante sans accord explicite.
- Ne pas déclarer un déploiement non vérifié ; documenter le blocage T13.
- Privilégier corrections incrémentales et tests réels.

## Prochaines étapes
1. Débloquer T13 : connexion à Streamlit Community Cloud ou Render, secrets
   `DATABASE_URL`/`SECRET_KEY`, test de l’URL publique.
(T14 — relecture finale des livrables académiques — est terminée.)
