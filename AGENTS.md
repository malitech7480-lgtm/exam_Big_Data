# AGENTS / Contexte reprise (BD1)

## Contexte
- Projet académique M1 IA DIT : plateforme gestion projets/tâches/activités.
- Sources : `Seujet.docx`, `Dossier_conception_plateforme_gestion_projets_M1_IA.docx` (ne pas modifier).
- Livrables structurés dans `LIVRABLES_BD1/`.

## État (résumé)
- Modélisation + SQL + maquettes + docs préparés dans `LIVRABLES_BD1/`.
- Squelette Flask ajouté à la racine (`app.py`, `app/`, `templates/`, `config.py`, `requirements.txt`).
- Pas de `git init` effectué ici (dossier non git). Pas de déploiement distant exécuté.

## Commandes utiles
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # puis remplir DATABASE_URL, SECRET_KEY
export FLASK_APP=app.py
flask run
```

## Règles
- Ne jamais committer `.env` / secrets.
- Ne pas exécuter DROP/RESET destructif sur DB distante sans accord explicite.
- Privilégier corrections incrémentales et tests réels.

## Prochaines étapes suggérées
1. `flask db init && flask db migrate && flask db upgrade` (ou exécuter `LIVRABLES_BD1/06_SQL/schema_postgresql.sql` sur Postgres).
2. Créer admin via `scripts/create_admin.py`.
3. Étendre CRUD (projets, tâches) et contrôles de rôles.
4. Ajouter tests pytest.
5. Déployer (Render/Fly.io) après validation locale.
