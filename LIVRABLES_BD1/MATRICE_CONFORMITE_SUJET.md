---
noteId: "0faab7c0f76511f196983b9fb0ce4c21"
tags: []

---

# Matrice de conformité (sujet `Seujet.docx`) — état actuel

| Exigence (résumé) | Statut | Preuve / commentaire |
|---|---|---|
| Modélisation (MCD/MLD/MPD) documentée | Partiel | Fichiers `LIVRABLES_BD1/04_MODELISATION/*`, `06_SQL/schema_mysql.sql`, docs dossier technique |
| Dictionnaire données / contraintes / règles | Partiel | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/*` |
| 10+10+10 requêtes SQL | Partiel | `LIVRABLES_BD1/06_SQL/30_REQUETES_BD1.sql` (à vérifier exécution exhaustive) |
| Écrans / maquettes | Partiel | `LIVRABLES_BD1/06_INTERFACES/*` (HTML), app Streamlit opérationnelle en base |
| Application web déployable/testable | Partiel | Streamlit (`streamlit_app.py`) + Flask ; déploiement public non finalisé sans action Cloud |
| Gestion utilisateurs (nom, prénom, email, tel, rôle, date inscription) | Conforme (base+UI lecture/admin) | Table `utilisateur`, page admin Streamlit (liste) |
| Équipes et rattachement org | Partiel | Pages Streamlit Organisations/Équipes (lecture + création admin) |
| Projets (champs principaux) | Partiel | CRUD création + liste Streamlit ; édition/suppression avancée non exhaustive |
| Tâches (champs, affectation multi possible en modèle) | Partiel | Liste + création Streamlit ; gestion affectations UI à compléter |
| Activités/journal | Partiel | Page Activités (lecture + ajout commentaire/activité) |
| Documents | Non conforme (UI) | Table `document` existe en schéma ; pas d’upload UI Streamlit complet |
| Notifications | Non conforme (UI) | Table `notification` existe ; pas d’UI complète |
| Tests automatisés | Partiel | 4 tests pytest Flask (auth smoke) ; pas de suite Streamlit complète |
| Sécurité (hash, rôles) | Partiel | Hash Werkzeug, rôles en session ; permissions fines à renforcer |

**Conclusion** : socle fonctionnel Streamlit élargi (org, équipes, projets, tâches, activités, mdp, admin lecture) poussé sur `main`. Reste du travail UI/permissions/documents/notifications et déploiement public vérifié.