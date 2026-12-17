---
noteId: "4baf66f2f9b111f19e1eeb5657188fa5"
tags: []

---

# 10 — Matrice RBAC

Rôles: `ADMIN`, `CHEF_PROJET`, `MEMBRE`. Contrôles serveur dans `services.py`; UI masque/limite mais ne fait pas foi.

| Action | ADMIN | CHEF_PROJET | MEMBRE |
|---|---:|---:|---:|
| Connexion / déconnexion / profil mot de passe | Oui | Oui | Oui |
| Voir tableau de bord (périmètre) | Tous | Orgs/projets visibles | Orgs/projets visibles |
| Créer espace de travail (si sans org) | Oui (rôle inchangé) | Oui | Oui (promu CHEF_PROJET) |
| Gérer organisations (CRUD admin) | Oui | Non | Non |
| Créer équipe dans son org | Oui | Oui (org gérée) | Non |
| Gérer membres équipe (org gérée) | Oui | Oui | Non |
| Créer projet dans équipe de son org | Oui | Oui | Non |
| Modifier/supprimer projet | Oui | Oui si chef org/chef projet | Non (sauf droits explicites) |
| Créer tâche (projet gérable) | Oui | Oui | Non |
| Modifier/supprimer tâche | Oui | Oui (gestion projet) | Non |
| Contribuer tâche (commentaire/statut selon règle) | Oui | Oui | Si assigné/contributeur autorisé |
| Voir documents périmètre | Oui | Oui (visible) | Oui (visible) |
| Téléverser document | Oui | Oui (cible visible) | Oui (cible visible) |
| Supprimer document | Oui | Oui (gestion/contexte autorisé) | Propriétaire / règle service |
| Voir notifications | Ses notifs | Ses notifs | Ses notifs |
| Gérer utilisateurs / rôles / activation | Oui | Non | Non |
| Journal d'audit | Oui | Non | Non |

Notes:
- Aucune auto-attribution ADMIN/CHEF_PROJET via inscription publique (inscription = MEMBRE).
- Promotion CHEF_PROJET uniquement lors de création du premier espace par un MEMBRE sans org (règle `create_workspace_for_user`).
