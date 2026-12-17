---
noteId: "3cfc7f91f9ba11f19e1eeb5657188fa5"
tags: []

---

# Contraintes d’intégrité — FASO-BARA

## Intégrité d’entité
- Chaque table possède une clé primaire non nulle et unique (BIGINT AUTO_INCREMENT).

## Intégrité référentielle
- `equipe.id_organisation -> organisation.id_organisation`
- `equipe_membre.id_equipe -> equipe.id_equipe` (CASCADE)
- `equipe_membre.id_utilisateur -> utilisateur.id_utilisateur` (CASCADE)
- `projet.id_equipe -> equipe.id_equipe`
- `projet_utilisateur.id_projet -> projet.id_projet` (CASCADE)
- `projet_utilisateur.id_utilisateur -> utilisateur.id_utilisateur`
- `tache.id_projet -> projet.id_projet` (CASCADE)
- `tache_assignee.id_tache -> tache.id_tache` (CASCADE)
- `tache_assignee.id_utilisateur -> utilisateur.id_utilisateur`
- `activite.id_tache -> tache.id_tache` (CASCADE)
- `activite.id_utilisateur -> utilisateur.id_utilisateur`
- `document.id_utilisateur -> utilisateur.id_utilisateur`
- `document.id_projet -> projet.id_projet` (CASCADE, nullable)
- `document.id_tache -> tache.id_tache` (CASCADE, nullable)
- `document_blob.id_document -> document.id_document` (CASCADE)
- `notification.id_utilisateur -> utilisateur.id_utilisateur` (CASCADE)

## Intégrité de domaine
- type_organisation IN ('INSTITUTION_PUBLIQUE','ONG')
- role IN ('ADMIN','CHEF_PROJET','MEMBRE')
- statut projet IN ('EN_PLANIFICATION','EN_COURS','EN_PAUSE','TERMINE')
- statut tâche IN ('A_FAIRE','EN_COURS','TERMINE','BLOQUE')
- priorité IN ('HAUTE','MOYENNE','BASSE')
- type_activite IN ('COMMENTAIRE','MISE_A_JOUR_STATUT','AJOUT_DOCUMENT','REASSIGNATION','MISE_A_JOUR','CREATION')
- statut_lecture IN ('LU','NON_LU')
- budget_alloue >= 0
- avancement BETWEEN 0 AND 100
- taille_octets > 0

## Intégrité métier
- `projet.date_fin_prevue >= projet.date_debut`
- `tache.date_fin_prevue >= tache.date_debut_prevue`
- XOR document : lié à un projet OU une tâche, jamais les deux.
- Unicité email utilisateur.
- Unicité des couples d’association (PK composites).

## Contrôles applicatifs complémentaires
- Un utilisateur affecté à une tâche doit appartenir au périmètre du projet.
- Un compte inactif ne peut pas s’authentifier.
- Isolation inter-organisations côté serveur.
- Pas d’auto-attribution de rôle ADMIN.
