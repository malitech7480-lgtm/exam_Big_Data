---
noteId: "4baf8e00f9b111f19e1eeb5657188fa5"
tags: []

---

# 12 — Revue base de données

## Schéma (MySQL)
Tables: organisation, utilisateur, equipe, equipe_membre, projet, projet_utilisateur, tache, tache_assignee, activite, document, document_blob, notification, audit_log, login_attempt.

## Points positifs
- Clés primaires/étrangères présentes.
- Contraintes CHECK (rôles, statuts, priorités, dates, budget>=0, avancement 0-100, doc XOR projet/tâche).
- Index sur FK/lookup principaux (equipe.org, projet.equipe, tache.projet, activité.tache+date, documents, audit, login_attempt).
- Unicité email utilisateur.
- `document_blob` séparé pour stockage binaire.
- Audit append-only avec hash chain.

## Recommandations (non destructives)
- Ajouter index `notification(id_utilisateur, statut_lecture, date_creation)` si volume croît (migration additive).
- Ajouter index `projet_utilisateur(id_utilisateur, id_projet)` déjà couvert par PK composite? PK(projet,utilisateur) couvre projet; index inverse utile pour lookups par utilisateur (additif).
- Conserver toutes migrations additives; aucune migration prod sans autorisation.

## Migrations
- `migration_document_blob.sql`, `migration_audit_log.sql` : non destructives.
- Aucune migration destructive exécutée.
