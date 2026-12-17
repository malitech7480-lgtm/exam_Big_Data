---
noteId: "1989ca91f9ba11f19e1eeb5657188fa5"
tags: []

---

# Acteurs et fonctionnalités — FASO-BARA

## Acteurs
- **Administrateur (ADMIN)** : administration globale, comptes, organisations, supervision.
- **Chef de projet (CHEF_PROJET)** : gestion de projets/tâches, affectations, suivi.
- **Membre (MEMBRE)** : exécution des tâches, commentaires, documents, consultation.
- **Système** : contrôles d’intégrité, notifications, horodatage, journalisation.

## Fonctionnalités par acteur
| Fonctionnalité | Admin | Chef de projet | Membre |
|---|:---:|:---:|:---:|
| S’inscrire / se connecter / se déconnecter | ✓ | ✓ | ✓ |
| Gérer son profil / mot de passe | ✓ | ✓ | ✓ |
| Créer/gérer organisations | ✓ | - | - |
| Créer/gérer équipes | ✓ | ✓ (périmètre) | - |
| Gérer utilisateurs/rôles | ✓ | - | - |
| Créer/gérer projets | ✓ | ✓ | - |
| Associer membres au projet | ✓ | ✓ | - |
| Créer/gérer tâches | ✓ | ✓ | consultation |
| Affecter tâches | ✓ | ✓ | - |
| Mettre à jour avancement/statut | ✓ | ✓ | ✓ (si affecté) |
| Ajouter commentaire/activité | ✓ | ✓ | ✓ |
| Déposer/consulter documents | ✓ | ✓ | ✓ (autorisé) |
| Consulter notifications | ✓ | ✓ | ✓ |
| Consulter dashboard/rapports | ✓ | ✓ | ✓ (périmètre) |

## Exigences non fonctionnelles
Sécurité (hash mots de passe, RBAC), intégrité (PK/FK/CHECK), traçabilité (activités/audit), confidentialité (isolation par organisation), disponibilité, ergonomie, maintenabilité.
