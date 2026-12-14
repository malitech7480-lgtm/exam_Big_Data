# Guide de connexion FreeDB (PostgreSQL)

## Principe
- Utiliser **PostgreSQL** (port 5432) sur FreeDB.
- Ne **jamais** committer de secrets. Stocker `DATABASE_URL` dans un fichier `.env` local (ignoré par Git).

## Étapes
1. Créer/identifier la base PostgreSQL sur https://freedb.tech (selon les instructions du service).
2. Récupérer : hôte, port (5432), nom de la base, utilisateur, mot de passe.
3. Copier `08_BASE_DE_DONNEES/configuration/.env.example` vers `.env` (dans le même dossier ou à la racine de travail) et remplir `DATABASE_URL`, par exemple :
   - `postgresql://USER:PASSWORD@HOST:5432/DBNAME?sslmode=require`
4. Vérifier la version du serveur (obligatoire) :
   ```sql
   SELECT version();
   ```
5. Adapter les scripts si la version distante ne supporte pas une fonctionnalité (ce schéma utilise `GENERATED ALWAYS AS IDENTITY`, standard PostgreSQL moderne).

## Commandes psql (exemple)
```bash
# après export de DATABASE_URL (shell)
psql "$DATABASE_URL" -f 05_SQL/schema_postgresql.sql
psql "$DATABASE_URL" -f 08_BASE_DE_DONNEES/sql/donnees_demo.sql
psql "$DATABASE_URL" -f 08_BASE_DE_DONNEES/sql/verification_base.sql
```

## Sécurité
- Ne pas partager `DATABASE_URL` dans les rapports, captures, issues publiques.
- En cas de doute, régénérer le mot de passe côté FreeDB.
