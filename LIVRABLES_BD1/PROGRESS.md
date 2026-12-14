# PROGRESS — Projet BD1 (MySQL + FreeDB)

Date : 2026-12-13

## Fait
- Audit initial + rapport connexion FreeDB créés (`00_AUDIT/`).
- Passage MySQL (PyMySQL) : `requirements.txt`, `.env.example`, `config.py`, modèles ajustés.
- Schéma MySQL prêt : `LIVRABLES_BD1/06_SQL/schema_mysql.sql` (avec DROP — **ne pas exécuter sur la base FreeDB actuelle** car elle contient d’autres tables).
- `.env` créé localement avec l’URI fournie (non committé). Test connexion : **OK** (`scripts/test_db_connection.py`).
- Tables existantes sur FreeDB : autres (domaine “seances/professeurs”…), **pas** celles du projet.

## Bloquant / décision requise (utilisateur)
1. **Base FreeDB actuelle non utilisable sans risque** (contient des données/tables autres). Fournir soit :
   - une **nouvelle base MySQL dédiée** (URI complète) pour ce projet, **ou**
   - confirmation écrite explicite : « j’autorise l’exécution de `schema_mysql.sql` qui supprime les tables listées » (à éviter).
2. **GitHub** : URL du dépôt + confirmation que l’auth `gh auth login` est faite localement. Tant que pas d’URL et pas de repo initialisé, je ne peux pas pousser.

## Prochaines étapes (dès URI dédiée reçue)
- Mettre à jour `.env` (local), retester connexion.
- Appliquer schéma (sans DROP si base vide) puis vérifier tables.
- `python scripts/create_admin.py` + `flask run` + test login/dashboard.
- Si Git initialisé : vérifier `.gitignore`, préparer commit (sans `.env`), pousser (sans force).

## Sécurité
- Aucun mot de passe/URI secret committé. `.env` ignoré par `.gitignore`.
