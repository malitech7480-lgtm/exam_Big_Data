# Rapport de tests base de données (FreeDB)

## Statut
**Aucun test d’exécution réalisé sur une instance FreeDB** lors de cette rédaction (pas de `DATABASE_URL` fournie, pas de connexion établie).

## Procédure recommandée (à exécuter par l’équipe)
1. Définir `DATABASE_URL` dans `.env` (voir `configuration/.env.example`).
2. `SELECT version();` et noter la version.
3. Exécuter dans l’ordre :
   - `sql/schema_postgresql.sql`
   - `sql/donnees_demo.sql`
   - `sql/verification_base.sql`
4. Exécuter les 30 requêtes de `sql/30_requetes_sql.sql` (ou copier par blocs) et enregistrer les résultats/erreurs.
5. En cas d’erreur de compatibilité (types/fonctions), adapter et documenter les changements dans ce rapport.

## Résultats
| Test | Attendu | Résultat réel | Commentaire |
|---|---|---|---|
| Connexion FreeDB | OK | Non testé | — |
| Version PostgreSQL | Affichée | Non testé | — |
| Création schéma | Tables/index créés | Non testé | — |
| Données démo | Insertion sans violation | Non testé | — |
| 30 requêtes | Exécution OK | Non testé | — |

## Conclusion
La base est **prête à déployer** côté scripts ; la validation réelle FreeDB reste à faire et doit être consignée ici après exécution.
