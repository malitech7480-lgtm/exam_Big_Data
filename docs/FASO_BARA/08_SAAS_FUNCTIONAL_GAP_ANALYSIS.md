---
noteId: "8a1c3220f9b011f19e1eeb5657188fa5"
tags: []

---

# 08 — Analyse des écarts fonctionnels SaaS (FASO-BARA)

## État réel vérifié (avant cette passe)
- Branche: `main`; derniers commits: `a399eab`, `80772ad`, `b0378d1`; CI GitHub Actions: SUCCESS sur ces commits.
- Tests locaux: `27 passed, 3 skipped, 0 failed` (skips = intégration MySQL, pas de base `_test`).
- Branding Faso-Bara en place. Auth inscription/connexion/déconnexion fonctionnelle.

## Fonctionnalités présentes
- Auth: inscription (compte MEMBRE actif), connexion, déconnexion (purge session), expiration 8h, throttle login, hash mot de passe.
- RBAC global: ADMIN / CHEF_PROJET / MEMBRE (`services.py`).
- Multi-org données: tables organisation/équipe/equipe_membre; filtrage périmètre par `user_org_ids`/`visible_project_ids`/`visible_task_ids`.
- CRUD: organisations (admin), équipes, projets, tâches, commentaires/activités, documents (blob BDD), notifications.
- Dashboard stats SQL réelles, recherche, rapports, Kanban, journal d'audit.

## Écarts / risques
| Domaine | Constat | Priorité |
|---|---|---|
| Multi-tenancy | Filtrage présent mais contrôles d'accès par ID direct à renforcer (tests d'isolation manquants). | P0 |
| Onboarding SaaS | Un nouvel inscrit (MEMBRE, sans organisation) n'a aucun espace/projet/action possible. Pas de création d'espace de travail. | P0 |
| Organisations UI | Page Organisations réservée ADMIN uniquement; pas de vue "Mon espace" pour membre/chef. | P1 |
| RBAC | Matrice non formalisée; tests de rôle par action incomplets. | P1 |
| Isolation docs/notifs | Notifications filtrées par user_id (OK) ; documents filtrés par visibilité projet/tâche (OK) mais tests manquants. | P0 |
| Validation publique | E2E/public non rejoué. | P2 |
| MySQL intégration | Bloqué sans base `_test`. | BLOCKED |

## Actions cette passe (réalisables sans risque prod)
- Ajouter tests d'isolation multi-tenant (SQLite isolé) : lecture/modif/suppression cross-org refusées.
- Ajouter tests RBAC par rôle.
- Ajouter flux "Créer mon espace de travail" (org + équipe par défaut + adhésion) pour utilisateur sans org, avec rôle global promu à CHEF_PROJET uniquement si MEMBRE sans org (pas d'auto-admin).
- Exposer page "Mon espace" (lecture org/équipes/projets du périmètre) + création espace si aucun.
- Ajouter garde-fous service `require_org_access`/`assert_same_org`.
- Documenter matrice RBAC, validation parcours, DB review, rapport tests.
