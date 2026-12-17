---
noteId: "3cfc7f90f9ba11f19e1eeb5657188fa5"
tags: []

---

# MLD — Modèle Logique de Données

## Relations (PK soulignée, FK #)

ORGANISATION(<u>id_organisation</u>, nom, type_organisation, description, email, telephone)

UTILISATEUR(<u>id_utilisateur</u>, nom, prenom, email UQ, telephone, mot_de_passe_hash, role, date_inscription, actif)

EQUIPE(<u>id_equipe</u>, nom_equipe, description, #id_organisation)

EQUIPE_MEMBRE(<u>#id_equipe</u>, <u>#id_utilisateur</u>, date_adhesion)

PROJET(<u>id_projet</u>, titre, description, budget_alloue, date_debut, date_fin_prevue, statut, priorite, #id_equipe)

PROJET_UTILISATEUR(<u>#id_projet</u>, <u>#id_utilisateur</u>, role_projet, date_association)

TACHE(<u>id_tache</u>, titre, description, date_debut_prevue, date_fin_prevue, avancement, statut, priorite, #id_projet)

TACHE_ASSIGNEE(<u>#id_tache</u>, <u>#id_utilisateur</u>, date_affectation)

ACTIVITE(<u>id_activite</u>, #id_tache, #id_utilisateur, type_activite, description, date_heure)

DOCUMENT(<u>id_document</u>, nom_fichier, type_mime, taille_octets, chemin_stockage, date_upload, #id_utilisateur, #id_projet NULL, #id_tache NULL) — contrainte XOR.

DOCUMENT_BLOB(<u>#id_document</u>, contenu, sha256) — extension technique.

NOTIFICATION(<u>id_notification</u>, #id_utilisateur, message, type_notification, statut_lecture, date_creation)

AUDIT_LOG(<u>id</u>, event_id UQ, #user_id NULL, #organization_id NULL, action, event_category, entity_type, entity_id, description, old_values, new_values, created_at, ip_address, user_agent, request_id, session_id, status, failure_reason, prev_hash, entry_hash) — extension sécurité.

LOGIN_ATTEMPT(<u>id</u>, email, attempted_at, success) — extension sécurité.

## Normalisation
- 1FN/2FN/3FN respectées pour le noyau métier.
- Associations N,N résolues par tables associatives.
- Pas d’attribut multivalué.
- DOCUMENT_BLOB séparé pour éviter de charger le binaire dans les listes.
