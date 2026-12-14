# 2. MODÈLE LOGIQUE DES DONNÉES (MLD)

**Notation** : PK = clé primaire, FK = clé étrangère, UQ = unicité.

## Tables

1. **ORGANISATION**(<u>id_organisation</u> PK, nom, type_organisation, description, email, telephone)
2. **UTILISATEUR**(<u>id_utilisateur</u> PK, nom, prenom, email UQ, telephone, mot_de_passe_hash, role, date_inscription, actif)
3. **EQUIPE**(<u>id_equipe</u> PK, nom_equipe, description, #id_organisation FK → ORGANISATION)
4. **EQUIPE_MEMBRE**(<u>#id_equipe PK/FK → EQUIPE</u>, <u>#id_utilisateur PK/FK → UTILISATEUR</u>, date_adhesion)
5. **PROJET**(<u>id_projet</u> PK, titre, description, budget_alloue, date_debut, date_fin_prevue, statut, priorite, #id_equipe FK → EQUIPE)
6. **PROJET_UTILISATEUR**(<u>#id_projet PK/FK → PROJET</u>, <u>#id_utilisateur PK/FK → UTILISATEUR</u>, role_projet, date_association)
7. **TACHE**(<u>id_tache</u> PK, titre, description, date_debut_prevue, date_fin_prevue, avancement, statut, priorite, #id_projet FK → PROJET)
8. **TACHE_ASSIGNEE**(<u>#id_tache PK/FK → TACHE</u>, <u>#id_utilisateur PK/FK → UTILISATEUR</u>, date_affectation)
9. **ACTIVITE**(<u>id_activite</u> PK, #id_tache FK → TACHE, #id_utilisateur FK → UTILISATEUR, type_activite, description, date_heure)
10. **DOCUMENT**(<u>id_document</u> PK, nom_fichier, type_mime, taille_octets, chemin_stockage, date_upload, #id_utilisateur FK → UTILISATEUR, #id_projet FK nullable → PROJET, #id_tache FK nullable → TACHE)  
   Contrainte : exactement un de (id_projet, id_tache) non nul.
11. **NOTIFICATION**(<u>id_notification</u> PK, #id_utilisateur FK → UTILISATEUR, message, type_notification, statut_lecture, date_creation)

## Remarques de passage MCD→MLD
- Relations N,N transformées en tables associatives : `EQUIPE_MEMBRE`, `PROJET_UTILISATEUR`, `TACHE_ASSIGNEE`.
- `DOCUMENT` porte une contrainte XOR (projet OU tâche). Pas de table associative requise.
- Pas d’attribut multivalué ; normalisation respectée (3NF visée pour les entités principales).
- Choix : commentaires intégrés dans `ACTIVITE` (type `COMMENTAIRE`) pour journal unique (recommandé) ; si l’équipe préfère une table `COMMENTAIRE` séparée, il faut répercuter MCD/MLD/MPD/SQL (décision à valider).
