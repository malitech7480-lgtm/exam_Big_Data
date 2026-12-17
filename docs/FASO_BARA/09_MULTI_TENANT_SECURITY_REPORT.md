---
noteId: "4baf66f0f9b111f19e1eeb5657188fa5"
tags: []

---

# 09 — Rapport sécurité multi-tenant

## Périmètre
Isolation des données par organisation (organisations, équipes, projets, tâches, commentaires/activités, documents, notifications).

## Contrôles serveur vérifiés
- `services.visible_project_ids` / `visible_task_ids` : périmètre par appartenance org, participation projet, affectation tâche ; ADMIN global.
- `services.user_can_view_project/task` / `user_can_manage_project/task/team/org` : vérification côté service.
- `services.require_org_access()` + `assert_same_org()` ajoutés pour garde-fous explicites.
- UI Streamlit utilise les helpers `can_manage_*` et listes visibles avant actions ; les opérations sensibles re-vérifient côté service/DB.
- Notifications: requêtes filtrées par `id_utilisateur=:uid`.
- Documents: visibilité limitée aux projets/tâches visibles; suppression contrôlée par `user_can_delete_document`.

## Tests (SQLite isolé, exécutés)
`tests/test_multitenant_isolation.py` — 6 PASS
- utilisateur A ne voit pas projet B / pas dans `visible_project_ids`
- utilisateur A ne peut pas gérer projet B (chef/membre)
- utilisateur A ne peut pas voir/gérer/contribuer tâche B
- document du projet B: A ne peut pas voir/supprimer, propriétaire B oui, admin oui
- notifications isolées par utilisateur (A ne reçoit pas B)
- `require_org_access` refuse org étrangère

## Limites
- Pas de tests E2E navigateur cross-org sur app publique.
- Tests MySQL intégration réels bloqués (pas de base `_test`).
- Toute nouvelle requête SQL doit conserver le filtre de périmètre (revue code requise).
