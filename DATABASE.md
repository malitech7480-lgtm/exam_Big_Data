---
noteId: "ac934d10f98411f19e1eeb5657188fa5"
tags: []

---

# Base de données

- **Moteur** : MySQL 8 (FreeDB, hôte `sql.freedb.tech:3306`).
- **Base active** : `freedb_qBrrljLI` — 14 tables après migration.
- **Base interdite** : `freedb_zTSUbT3l` — ne jamais lire ni modifier.
- **Accès** : `DATABASE_URL` dans `.env` local ou les secrets de l'hébergeur ; jamais dans Git.

## Tables
- Référentiel et métier : `organisation`, `utilisateur`, `equipe`, `equipe_membre`, `projet`,
  `projet_utilisateur`, `tache`, `tache_assignee`, `activite`, `notification`, `document`.
- Binaire documentaire : `document_blob` (contenu `LONGBLOB`, migration non destructive).
- Audit et sécurité : `audit_log` (journal chaîné SHA-256), `login_attempt` (tentatives de
  connexion).

## Migrations
- Schéma complet (base vide uniquement) : `LIVRABLES_BD1/06_SQL/schema_mysql.sql`.
- Migration documentaire : `LIVRABLES_BD1/06_SQL/migration_document_blob.sql`.
- Migration audit : `LIVRABLES_BD1/06_SQL/migration_audit_log.sql` ou
  `python scripts/migrate_audit_log.py` (idempotente, non destructive).
- État réel vérifié : migration audit appliquée, 3 événements, chaîne valide.

## Requêtes de contrôle
```bash
python scripts/verify_sql_queries.py   # 30 requêtes en lecture seule
```
