---
noteId: "4c46d5e0f9ba11f19e1eeb5657188fa5"
tags: []

---

# Cas d’utilisation — FASO-BARA (Groupe 8)

## Acteurs
- **Administrateur** : gère la plateforme, organisations, comptes et supervision.
- **Chef de projet** : pilote projets, tâches, affectations et suivi.
- **Membre** : exécute les tâches, commente, dépose documents.
- **Visiteur** : crée un compte.

## Catalogue
| ID | Cas | Acteur | Objectif |
|---|---|---|---|
| UC01 | S’inscrire | Visiteur | Créer un compte membre |
| UC02 | Se connecter | Tous | Accéder à son espace |
| UC03 | Se déconnecter | Tous | Fermer la session |
| UC04 | Créer un espace/organisation | Membre sans org / Admin | Démarrer un espace de travail |
| UC05 | Gérer équipes | Admin/Chef | Structurer les équipes |
| UC06 | Gérer utilisateurs | Admin | Administrer comptes/rôles |
| UC07 | Gérer projets | Chef/Admin | Créer/suivre projets |
| UC08 | Gérer tâches | Chef/Admin | Créer/suivre tâches |
| UC09 | Affecter membres | Chef/Admin | Assigner tâches/projets |
| UC10 | Mettre à jour avancement | Membre/Chef | Faire avancer le travail |
| UC11 | Commenter / journaliser | Membre/Chef | Tracer échanges/actions |
| UC12 | Gérer documents | Membre/Chef | Joindre/consulter fichiers |
| UC13 | Consulter notifications | Tous | Suivre événements |
| UC14 | Consulter dashboard/rapports | Tous | Piloter l’activité |

## Détails (principaux)

### UC01 — S’inscrire
- **Préconditions** : email non utilisé.
- **Nominal** : saisir prénom, nom, email, mot de passe valide ; le système crée un compte MEMBRE actif, journalise, connecte l’utilisateur.
- **Alternatifs** : email existant / mot de passe faible / confirmation invalide -> refus.
- **Postconditions** : compte créé, session ouverte.

### UC02 — Se connecter
- **Préconditions** : compte existant.
- **Nominal** : saisir identifiants ; système vérifie hash, statut actif, verrouillage ; ouvre session.
- **Alternatifs** : identifiants invalides / compte inactif / tentatives excessives -> refus.
- **Postconditions** : session authentifiée.

### UC07 — Gérer projets
- **Acteur** : Chef/Admin.
- **Nominal** : créer projet (titre, budget, dates, statut, priorité, équipe) ; modifier ; consulter.
- **Alternatifs** : données invalides/dates incohérentes -> refus.
- **Postconditions** : projet persisté.

### UC08/UC09 — Gérer tâches et affectations
- **Acteur** : Chef/Admin.
- **Nominal** : créer tâche rattachée à un projet ; affecter 0..n membres ; changer statut.
- **Alternatifs** : membre hors périmètre -> refus.
- **Postconditions** : tâche/affectations persistées, notification possible.

### UC11 — Commenter / journaliser
- **Acteur** : Membre/Chef.
- **Nominal** : ajouter commentaire sur tâche ; système enregistre ACTIVITE type COMMENTAIRE.
- **Postconditions** : trace horodatée.

### UC12 — Gérer documents
- **Acteur** : Membre/Chef autorisé.
- **Nominal** : téléverser fichier lié à projet ou tâche ; contrôles type/taille/XOR ; stockage métadonnées + blob.
- **Alternatifs** : cible invalide/fichier interdit -> refus.

### UC14 — Dashboard/rapports
- **Acteur** : utilisateur connecté.
- **Nominal** : consulter indicateurs calculés sur données réelles du périmètre.
- **Postconditions** : aucune donnée hors organisation.
