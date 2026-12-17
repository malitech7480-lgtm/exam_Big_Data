---
noteId: "1989ca90f9ba11f19e1eeb5657188fa5"
tags: []

---

# Règles de gestion — FASO-BARA

| ID | Règle | Entités concernées |
|---|---|---|
| RG01 | Chaque utilisateur possède un identifiant unique. | UTILISATEUR |
| RG02 | L’email d’un utilisateur est unique. | UTILISATEUR |
| RG03 | Le rôle global d’un utilisateur est ADMIN, CHEF_PROJET ou MEMBRE. | UTILISATEUR |
| RG04 | Une organisation est de type INSTITUTION_PUBLIQUE ou ONG. | ORGANISATION |
| RG05 | Une équipe appartient à une seule organisation. | EQUIPE, ORGANISATION |
| RG06 | Une organisation peut avoir plusieurs équipes. | ORGANISATION, EQUIPE |
| RG07 | Un utilisateur peut appartenir à plusieurs équipes. | UTILISATEUR, EQUIPE_MEMBRE |
| RG08 | Une équipe peut contenir plusieurs utilisateurs. | EQUIPE, EQUIPE_MEMBRE |
| RG09 | Une équipe peut gérer plusieurs projets. | EQUIPE, PROJET |
| RG10 | Chaque projet appartient à une seule équipe. | PROJET, EQUIPE |
| RG11 | Un projet peut associer plusieurs utilisateurs avec un rôle projet. | PROJET, PROJET_UTILISATEUR |
| RG12 | Chaque tâche appartient à un seul projet. | TACHE, PROJET |
| RG13 | Une tâche peut être assignée à 0, 1 ou plusieurs utilisateurs. | TACHE, TACHE_ASSIGNEE |
| RG14 | Chaque activité concerne une tâche et est réalisée par un utilisateur. | ACTIVITE, TACHE, UTILISATEUR |
| RG15 | Les commentaires sont enregistrés comme activités de type COMMENTAIRE. | ACTIVITE |
| RG16 | Un document est lié soit à un projet, soit à une tâche (XOR), jamais aux deux. | DOCUMENT, PROJET, TACHE |
| RG17 | Chaque document a un déposant identifié. | DOCUMENT, UTILISATEUR |
| RG18 | Une notification est destinée à un seul utilisateur. | NOTIFICATION, UTILISATEUR |
| RG19 | L’avancement d’une tâche est compris entre 0 et 100. | TACHE |
| RG20 | La date de fin prévue est >= date de début (projet et tâche). | PROJET, TACHE |
| RG21 | Le budget d’un projet est >= 0. | PROJET |
| RG22 | Un compte inactif ne peut pas se connecter. | UTILISATEUR |
| RG23 | L’inscription publique crée un compte MEMBRE actif ; aucun auto-rôle ADMIN/CHEF_PROJET. | UTILISATEUR |
| RG24 | Un utilisateur ne peut accéder qu’aux données de son organisation (hors admin global). | Toutes entités métier |
| RG25 | La suppression d’un projet entraîne la suppression de ses tâches/documents/associations (cascade contrôlée). | PROJET, TACHE, DOCUMENT |
