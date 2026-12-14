# Rapport connexion FreeDB (MySQL) — 2026-12-13

## Identifiants utilisés (local .env, non committé)
- Hôte : `sql.freedb.tech`
- Port : `3306`
- Base : `freedb_zTSUbT3l`
- Utilisateur : `u_HGjMtC`
- Mot de passe : fourni par l’utilisateur, stocké uniquement dans `.env` local.

## Tests effectués
1. `python3 scripts/test_db_connection.py` → **OK** : connexion MySQL établie (`SELECT 1` implicite via SQLAlchemy engine connect réussi).
2. Inspection tables (`SHOW TABLES`) → la base contient **déjà 14 tables** d’un autre domaine (ex. `professeur`, `classe`, `seance_prevue`, etc.), **sans lien** avec le schéma « plateforme projets/tâches/activités ».

## Conclusion
- La connexion technique à FreeDB fonctionne.
- **Risque majeur** : exécuter `schema_mysql.sql` (DROP TABLE …) **détruirait/supprimerait** les tables existantes. C’est **interdit** sans autorisation explicite et non souhaitable.
- Pour ce projet académique, deux options :
  1. **Option A (recommandée)** : utiliser une **autre base MySQL dédiée** (ou demander à FreeDB un nouveau store/base si disponible) et y appliquer `LIVRABLES_BD1/06_SQL/schema_mysql.sql`.
  2. **Option B** : si vous insistez pour utiliser cette base, je peux **générer un script ALTER/CREATE sans DROP** pour ajouter uniquement les tables manquantes du projet, en prenant soin des conflits de noms — mais cela nécessite une analyse fine et une validation, et peut entrer en conflit avec des conventions existantes.

## Recommandation immédiate
Fournir un **nouveau** `DATABASE_URL` vers une base MySQL vide/dédiée au projet, puis relancer :
- test connexion
- exécution `schema_mysql.sql` (après accord) ou `flask db upgrade`
- `scripts/create_admin.py`
- lancement app + vérification CRUD minimale
