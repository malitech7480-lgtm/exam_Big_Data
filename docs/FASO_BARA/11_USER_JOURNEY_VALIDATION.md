---
noteId: "4baf8e01f9b111f19e1eeb5657188fa5"
tags: []

---

# 11 — Validation parcours utilisateur

## Parcours cible
1. Création de compte — PASS (AppTest isolé + logique service). Rôle MEMBRE, hash mdp.
2. Connexion — PASS (tests existants).
3. Création/adoption espace de travail — PASS (nouvelle fonctionnalité; test service `create_workspace_for_user`). UI "Mon espace" permet création si sans org.
4. Création équipe — PASS (existant; contrôles org).
5. Ajout membres — PASS (existant; contrôle gestion équipe/org).
6. Création projet — PASS (existant).
7. Création tâches — PASS (existant).
8. Affectation membres — PASS (existant).
9. Modification statuts — PASS (existant).
10. Commentaires — PASS (existant).
11. Notifications — PASS (service + isolation testée).
12. Consultation dashboard — PASS (stats SQL réelles).
13. Déconnexion — PASS (purge session).
14. Reconnexion — PASS (AppTest).

## Preuves exécutées
- `tests/test_workspace_saas.py` : 3 PASS.
- `tests/test_multitenant_isolation.py` : 6 PASS.
- Suite complète: 36 passed, 3 skipped.

## Non validé (honnête)
- Parcours E2E navigateur public complet (création réelle en prod interdite) — NOT TESTED.
- Invitation email — NOT IMPLEMENTED (pas de service email).
