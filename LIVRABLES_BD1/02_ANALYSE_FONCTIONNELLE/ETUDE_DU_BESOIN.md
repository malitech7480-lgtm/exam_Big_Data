---
noteId: "1989a380f9ba11f19e1eeb5657188fa5"
tags: []

---

# Étude du besoin — FASO-BARA (Groupe 8)

**Établissement :** Dakar Institute of Technology (DIT)  
**Formation :** Master 1 — Intelligence Artificielle  
**Matière :** Base de données 1  
**Année :** 2026  
**Projet :** Conception d’une plateforme de gestion des projets, tâches et activités  
**Groupe :** 8  
**Membres :** Alpha Abdoulaye LANSAR ; Zakaria LOURÉ

## 1. Résumé du contexte
Une institution publique et plusieurs ONG collaborent sur des projets de développement. Les informations sont actuellement dispersées (fichiers, messages, feuilles de calcul), ce qui entraîne perte d’information, doublons, faible traçabilité et difficulté de pilotage. Le projet propose la conception d’une base de données centrale pour la plateforme **FASO-BARA** (*Organisez. Collaborez. Avancez.*), supportant la gestion collaborative des projets, tâches, activités, équipes, utilisateurs et documents.

## 2. Description des besoins
- Centraliser les organisations, équipes, utilisateurs, projets et tâches.
- Suivre l’avancement des projets et tâches (statut, priorité, pourcentage, échéances).
- Affecter des tâches à un ou plusieurs membres (ou laisser en backlog).
- Tracer les actions par un journal d’activités (commentaires, mises à jour, documents, réassignations).
- Gérer des documents liés à un projet ou à une tâche.
- Notifier les utilisateurs des événements importants.
- Sécuriser l’accès par authentification et rôles (Admin, Chef de projet, Membre).
- Garantir l’intégrité, la confidentialité et l’historique des opérations.

## 3. Acteurs
| Acteur | Rôle | Responsabilités principales |
|---|---|---|
| Administrateur | Gestion globale | Gère organisations, comptes, rôles, équipes, supervision |
| Chef de projet | Pilotage opérationnel | Crée/gère projets et tâches, affecte membres, suit avancement |
| Membre | Exécution | Réalise tâches, met à jour avancement, commente, dépose documents |
| Système | Acteur secondaire | Journalise, contrôle contraintes, génère notifications, horodate |
| Visiteur | Non connecté | Crée un compte (inscription) puis s’authentifie |

## 4. Fonctionnalités attendues
- Authentification, inscription, gestion de profil/mot de passe.
- Gestion des organisations et équipes.
- Gestion des utilisateurs et rôles.
- Gestion des projets (titre, description, budget, dates, statut, priorité).
- Gestion des tâches (titre, description, dates prévues, avancement, statut, priorité).
- Affectation des utilisateurs aux équipes/projets/tâches.
- Journal d’activités/commentaires.
- Gestion des documents (upload, consultation, métadonnées).
- Notifications (lu/non lu).
- Tableau de bord et rapports (avancement, retards, charge).

## 5. Périmètre
**Inclus (noyau académique)** : organisations, utilisateurs, équipes, projets, tâches, activités/journal, documents, notifications.  
**Extensions SaaS réalisées dans le prototype FASO-BARA** : espace de travail multi-organisation, isolation des données, journal d’audit de sécurité, stockage binaire des documents, tentatives de connexion. Ces extensions sont documentées séparément et ne remplacent pas le noyau demandé.
