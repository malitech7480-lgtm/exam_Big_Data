# Rapport de tests base de données (FreeDB)

## Statut
**Vérifié au 2026-12-14** : connexion à la base dédiée `freedb_qBrrljLI`
(hôte `sql.freedb.tech`, port `3306`) établie via `.env` (sans secrets dans le rapport).
Résultats consignés ci-dessous. Les scripts PostgreSQL (`schema_postgresql.sql`,
`donnees_demo.sql`, `verification_base.sql`) restent à exécuter sur une instance
PostgreSQL si une telle instance est disponible.

## Procédure recommandée (à exécuter par l’équipe)
1. Définir `DATABASE_URL` dans `.env` (voir `configuration/.env.example`).
2. `SELECT version();` et noter la version.
3. Exécuter dans l’ordre :
   - `LIVRABLES_BD1/05_SQL/schema_postgresql.sql`
   - `sql/donnees_demo.sql`
   - `sql/verification_base.sql`
4. Exécuter les 30 requêtes de `sql/30_requetes_sql.sql` (ou copier par blocs) et enregistrer les résultats/erreurs.
5. En cas d’erreur de compatibilité (types/fonctions), adapter et documenter les changements dans ce rapport.

## Résultats
| Test | Attendu | Résultat réel | Commentaire |
|---|---|---|---|
| Connexion FreeDB (base dédiée) | OK | OK | MySQL 8.0.46-0ubuntu0.22.04.6, 12 tables projet |
| Version | ≥ 8.0 | 8.0.46 | — |
| Création schéma | Tables/index créés | 12 tables : `organisation`, `utilisateur`, `equipe`, `equipe_membre`, `projet`, `projet_utilisateur`, `tache`, `tache_assignee`, `activite`, `document`, `document_blob`, `notification` | — |
| Données démo | Insertion sans violation | 6 utilisateurs, 2 organisations, 3 équipes, 3 projets, 8 tâches | — |
| 30 requêtes | Exécution OK | 30/30 OK | `python scripts/verify_sql_queries.py` (lecture seule) |

## Conclusion
La base dédiée `freedb_qBrrljLI` est opérationnelle : schéma appliqué, données de démonstration
seedées et 30 requêtes SQL validées en lecture seule. La base est **prête à déployer**.
