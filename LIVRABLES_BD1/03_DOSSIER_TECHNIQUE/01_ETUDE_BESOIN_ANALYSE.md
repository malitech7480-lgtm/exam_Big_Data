# 1. ÉTUDE DU BESOIN ET ANALYSE FONCTIONNELLE

## 1. Présentation générale du projet
La plateforme nationale collaborative vise à centraliser la gestion des projets menés par une **institution publique** et plusieurs **ONG**. Elle permet de suivre les projets, de coordonner les équipes, d’attribuer des tâches, de tracer les activités (journal), de gérer les documents et de notifier les utilisateurs. Le travail est une **conception (modélisation + documentation)** niveau Master 1 IA (DIT).

## 2. Contexte institutionnel
- Acteurs institutionnels : ministère/direction publique (porteur) et ONG partenaires.
- Besoin de collaboration inter-organisations avec traçabilité et sécurité.
- Contrainte “historique des actions” et suivi d’avancement (projets/tâches).

## 3. Problématique
Comment concevoir un système d’information centralisé, collaboratif et sécurisé permettant à plusieurs organisations de planifier, exécuter et suivre des projets, avec affectation de tâches, suivi d’avancement, journal d’activités, gestion documentaire et notifications, tout en garantissant l’intégrité et la traçabilité des données ?

## 4. Objectif général
Concevoir la base de données et les éléments de modélisation (MCD/MLD/MPD), les règles, scénarios et maquettes d’écrans pour une plateforme nationale de gestion de projets/tâches/activités.

## 5. Objectifs spécifiques
- Modéliser les entités **Organisation, Utilisateur, Équipe, Projet, Tâche, Activité (journal), Document, Notification** et leurs relations.
- Définir règles de gestion et contraintes d’intégrité (SQL + applicatives).
- Produire scripts SQL PostgreSQL 18 cohérents et 30 requêtes (10/10/10).
- Proposer maquettes d’écrans et scénarios utilisateurs.
- Identifier extensions possibles (Kanban, PDF, validation, évaluation, risques, IA).

## 6. Périmètre fonctionnel (inclus)
- Gestion des organisations (extension justifiée par le contexte institution/ONG).
- Gestion des utilisateurs (comptes, rôles globaux) et équipes.
- Gestion des projets (informations, statut, priorité, budget, dates).
- Gestion des tâches (infos, statut, priorité, avancement, affectations 0..n).
- Journal d’activités (historique : actions, commentaires, uploads, réassignations, etc.).
- Gestion des documents (liés à un projet OU une tâche).
- Notifications (recommandé, inclus dans cette conception).
- Traçabilité (horodatages, auteur des actions).

## 7. Acteurs du système
- **Administrateur (ADMIN)** : administration, gestion des organisations/utilisateurs/équipes (selon droits).
- **Chef de projet (CHEF_PROJET)** : création/suivi projets, création tâches, affectations, suivi.
- **Membre (MEMBRE)** : exécution tâches, mise à jour avancement, ajout commentaires/activités, dépôt documents (selon droits).
- **Système** : enregistre automatiquement certains événements (journal/notifications) — décrit fonctionnellement.

## 8. Besoins fonctionnels (BF)
| ID | Besoin fonctionnel | Source |
|---|---|---|
| BF01 | Gérer les comptes utilisateurs (création, consultation, modification, désactivation) avec nom, prénom, email, téléphone, rôle global, date d’inscription | Sujet |
| BF02 | Gérer les organisations (institution publique/ONG) et rattacher les équipes à une organisation | Extension justifiée (contexte) |
| BF03 | Créer et gérer des équipes ; un utilisateur peut appartenir à plusieurs équipes ; une équipe peut gérer plusieurs projets | Sujet |
| BF04 | Créer et gérer des projets (titre, description, budget, dates, statut, priorité), rattachés à une équipe responsable | Sujet |
| BF05 | Associer des utilisateurs à un projet avec rôle projet (chef/membre) | Sujet + proposition |
| BF06 | Créer des tâches liées à un projet (titre, desc, dates prévues, avancement %, statut, priorité) | Sujet |
| BF07 | Affecter une tâche à 0..n utilisateurs (ou aucune = backlog) | Sujet |
| BF08 | Enregistrer les activités/journal d’une tâche (type, description, date/heure, auteur) incluant commentaires et actions | Sujet |
| BF09 | Gérer les documents liés à un projet OU à une tâche (métadonnées + déposant + date) | Sujet |
| BF10 | Générer et consulter des notifications (message, type, lu/non lu, destinataire, date) | Sujet (recommandé) |
| BF11 | Assurer la traçabilité des opérations importantes (historique) | Sujet |

## 9. Besoins non fonctionnels (BNF)
| ID | Besoin non fonctionnel |
|---|---|
| BNF01 | Sécurité : authentification et contrôle d’accès par rôle (et règles métier) |
| BNF02 | Confidentialité : accès aux données selon appartenance/projet/organisation (à préciser) |
| BNF03 | Intégrité : contraintes référentielles et métiers en base + contrôles applicatifs |
| BNF04 | Disponibilité : conception compatible déploiement en ligne |
| BNF05 | Performance : indexation raisonnable (FK, recherches fréquentes) |
| BNF06 | Ergonomie : interfaces simples, responsive (maquettes) |
| BNF07 | Traçabilité : conservation horodatée des activités et événements |
| BNF08 | Maintenabilité : modèle normalisé, noms clairs, documentation complète |

## 10. Règles de gestion (RG)
| ID | Règle |
|---|---|
| RG01 | Chaque utilisateur a un identifiant unique. |
| RG02 | L’email utilisateur est unique. |
| RG03 | Rôle global utilisateur ∈ {ADMIN, CHEF_PROJET, MEMBRE}. |
| RG04 | Une équipe appartient à une organisation. |
| RG05 | Un utilisateur peut appartenir à plusieurs équipes. |
| RG06 | Une équipe peut contenir plusieurs utilisateurs. |
| RG07 | Une équipe peut gérer plusieurs projets. |
| RG08 | Chaque projet appartient à une seule équipe (responsable). |
| RG09 | Un projet peut être associé à plusieurs utilisateurs (via PROJET_UTILISATEUR) avec rôle projet. |
| RG10 | Chaque tâche appartient à un seul projet. |
| RG11 | Une tâche peut être assignée à 0..n utilisateurs. |
| RG12 | Chaque tâche peut générer plusieurs activités (journal). |
| RG13 | Chaque activité est réalisée par un utilisateur identifié (auteur). |
| RG14 | Un document est associé soit à un projet, soit à une tâche (jamais les deux). |
| RG15 | Chaque document a un utilisateur déposant identifié. |
| RG16 | Une notification est destinée à un utilisateur. |
| RG17 | Avancement tâche ∈ [0, 100]. |
| RG18 | Date fin prévue ≥ date début prévue (projet et tâche). |
| RG19 | (Proposition) Au moins un utilisateur avec rôle projet CHEF_PROJET est recommandé par projet (contrôle applicatif). |
| RG20 | (Proposition) Un utilisateur assigné à une tâche doit être associé au projet de cette tâche (contrôle applicatif). |

## 11. Contraintes organisationnelles (hypothèses)
- Collaboration multi-organisations via équipes rattachées à des organisations.
- Les droits finaux (qui peut voir/modifier quoi entre organisations) sont à affiner ; la conception pose des règles de base et signale les contrôles applicatifs.
- Stockage des fichiers : référence (chemin/URL) en base, fichiers sur stockage serveur/S3 (hors implémentation ici).

## 12. Hypothèses de conception (à valider)
- `ORGANISATION` est incluse (extension justifiée). 
- Les **commentaires** sont enregistrés dans le **journal `ACTIVITE`** (type `COMMENTAIRE`) pour éviter la redondance (choix recommandé) — à confirmer avec l’équipe.
- Notifications incluses (recommandé).
- Pas de backend complet développé dans ce livrable (maquettes + cadrage).