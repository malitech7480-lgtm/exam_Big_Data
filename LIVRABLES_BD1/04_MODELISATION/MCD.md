---
noteId: "3cfc5880f9ba11f19e1eeb5657188fa5"
tags: []

---

# MCD — Modèle Conceptuel de Données (FASO-BARA)

## Périmètre
Le MCD couvre le noyau académique demandé par le sujet (projets, tâches, activités, équipes, utilisateurs, documents, notifications) et intègre les extensions réellement implémentées dans FASO-BARA (organisation, espace multi-tenant, audit, stockage binaire document) en les distinguant clairement.

## Entités
- **ORGANISATION** (id_organisation, nom, type_organisation, description, email, telephone)
- **UTILISATEUR** (id_utilisateur, nom, prenom, email, telephone, mot_de_passe_hash, role, date_inscription, actif)
- **EQUIPE** (id_equipe, nom_equipe, description)
- **PROJET** (id_projet, titre, description, budget_alloue, date_debut, date_fin_prevue, statut, priorite)
- **TACHE** (id_tache, titre, description, date_debut_prevue, date_fin_prevue, avancement, statut, priorite)
- **ACTIVITE** (id_activite, type_activite, description, date_heure)
- **DOCUMENT** (id_document, nom_fichier, type_mime, taille_octets, chemin_stockage, date_upload)
- **NOTIFICATION** (id_notification, message, type_notification, statut_lecture, date_creation)
- **DOCUMENT_BLOB** (extension technique) : contenu binaire du document.
- **AUDIT_LOG** (extension SaaS/sécurité) : trace d’audit.
- **LOGIN_ATTEMPT** (extension sécurité) : tentatives de connexion.

## Associations et cardinalités (Merise)
| Association | Entités | Cardinalités | Traduction |
|---|---|---|---|
| Rattacher | ORGANISATION — EQUIPE | 1,1 côté EQUIPE ; 1,N côté ORGANISATION | id_organisation dans EQUIPE |
| Appartenir | UTILISATEUR — EQUIPE | 0,N — 0,N | table EQUIPE_MEMBRE |
| Porter | EQUIPE — PROJET | 1,1 côté PROJET ; 0,N côté EQUIPE | id_equipe dans PROJET |
| Participer | UTILISATEUR — PROJET | 0,N — 0,N | table PROJET_UTILISATEUR (role_projet) |
| Contenir | PROJET — TACHE | 1,1 côté TACHE ; 0,N côté PROJET | id_projet dans TACHE |
| Affecter | UTILISATEUR — TACHE | 0,N — 0,N | table TACHE_ASSIGNEE |
| Journaliser | TACHE — ACTIVITE | 1,1 côté ACTIVITE ; 0,N côté TACHE | id_tache dans ACTIVITE |
| Produire | UTILISATEUR — ACTIVITE | 1,1 côté ACTIVITE ; 0,N côté UTILISATEUR | id_utilisateur dans ACTIVITE |
| Déposer | UTILISATEUR — DOCUMENT | 1,1 côté DOCUMENT ; 0,N côté UTILISATEUR | id_utilisateur dans DOCUMENT |
| Référencer | DOCUMENT — PROJET/TACHE | XOR (0,1)/(0,1) côté DOCUMENT ; 0,N côté PROJET/TACHE | id_projet ou id_tache nullable + CHECK XOR |
| Recevoir | UTILISATEUR — NOTIFICATION | 1,1 côté NOTIFICATION ; 0,N côté UTILISATEUR | id_utilisateur dans NOTIFICATION |

## Règles de lecture
- Une tâche peut n’être affectée à aucun utilisateur (backlog) : cardinalité 0,N.
- Un commentaire est une ACTIVITE de type COMMENTAIRE.
- Un document appartient soit à un projet soit à une tâche.
- Les entités DOCUMENT_BLOB, AUDIT_LOG, LOGIN_ATTEMPT sont des extensions techniques/sécurité du prototype.
