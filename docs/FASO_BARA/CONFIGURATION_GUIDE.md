---
noteId: "e91b03c2f9b311f19e1eeb5657188fa5"
tags: []

---

# Guide configuration — FASO-BARA

## Variables (.env local, non commité)
- `DATABASE_URL` : `mysql+pymysql://USER:PASSWORD@HOST:PORT/DB?charset=utf8mb4`
- `SECRET_KEY` : valeur forte aléatoire.
- `ADMIN_PASSWORD` / `DEMO_PASSWORD` : uniquement pour seed local/contrôlé.
- `APP_DEBUG=1` : affichage détail erreur local uniquement (ne pas activer en prod).

## Fichiers
- `.env.example` : modèle sans secrets.
- `.streamlit/config.toml` : config UI/serveur (CORS/XSRF durcis).
- `APP_BUILD_VERSION.txt` : version affichée.

## Règles
- Ne jamais committer `.env`, secrets Streamlit, tokens.
- Utiliser une base `_test` dédiée pour tests d'intégration MySQL.
- Ne pas pointer les tests destructifs vers prod.
