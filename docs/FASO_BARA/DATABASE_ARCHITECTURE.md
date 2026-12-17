---
noteId: "e91b03c1f9b311f19e1eeb5657188fa5"
tags: []

---

# Architecture base de données

Voir aussi `12_DATABASE_REVIEW.md`.

## Moteur
MySQL 8 (InnoDB, utf8mb4). Production: `freedb_qBrrljLI` (ne pas modifier destructivement). Ancienne base `freedb_zTSUbT3l` intacte.

## Tables principales
organisation, utilisateur, equipe, equipe_membre, projet, projet_utilisateur, tache, tache_assignee, activite, document, document_blob, notification, audit_log, login_attempt.

## Intégrité
- FK avec cascades ciblées (membres/assignations/docs/tâches).
- CHECK métiers (rôles/statuts/priorités/dates/montants).
- XOR document (projet ou tâche).
- Index de lookup.

## Migrations
Scripts SQL non destructifs dans `LIVRABLES_BD1/06_SQL/`. Schéma complet = référence recréation (ne pas exécuter en prod).
