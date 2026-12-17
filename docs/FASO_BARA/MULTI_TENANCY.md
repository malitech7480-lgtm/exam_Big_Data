---
noteId: "e91b2ad3f9b311f19e1eeb5657188fa5"
tags: []

---

# Multi-tenancy — FASO-BARA

## Modèle
Base MySQL partagée avec isolation logique par `id_organisation`.

## Rattachement
- utilisateur -> equipe_membre -> equipe -> organisation
- projet -> equipe -> organisation
- tache -> projet -> equipe -> organisation
- document -> projet/tache (XOR) -> organisation via projet
- notification -> utilisateur

## Règles
- Le périmètre visible est calculé côté serveur (`user_org_ids`, `visible_project_ids`, `visible_task_ids`).
- Toute action sensible vérifie le rôle + appartenance org (`can_manage_*`, `require_org_access`).
- L'UI ne fait pas foi; l'ID fourni par le client est revalidé.

## Preuves
- `tests/test_multitenant_isolation.py` PASS (cross-org refusé).

## Limites
- Modèle shared-schema (pas DB par tenant) : dépend de la discipline des requêtes; tests/revue obligatoires à chaque ajout.
