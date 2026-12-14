---
noteId: "2a92f6d0f76811f196983b9fb0ce4c21"
tags: []

---

# Tableau des tâches (TASK_BOARD)

Statuts : `TODO` | `IN_PROGRESS` | `BLOCKED` | `TESTING` | `DONE` | `VERIFIED`

| ID | Description | Agent | Priorité | Statut | Fichiers / zone | Critères d’acceptation | Validation |
|----|-------------|-------|----------|--------|-----------------|------------------------|------------|
| T01 | Créer `PROJECT_CONTINUITY/` et fichiers de base | Coord | Haute | VERIFIED | PROJECT_CONTINUITY/* | Tous les fichiers présents, lisibles | Revue manuelle |
| T02 | Synchroniser état Git (log, status, remote) et documenter | Coord | Haute | IN_PROGRESS | repo, ETAT_PROJET | `git status` propre ou documenté, hash noté | à faire |
| T03 | Relire `Seujet.docx` + matrice et lister écarts Streamlit | Archi/Conformité | Haute | TODO | Seujet.docx, streamlit_app.py, LIVRABLES_BD1 | Liste écrite dans ETAT ou fichier dédié | — |
| T04 | Améliorer Streamlit : gestion organisations/équipes complète (selon sujet) | Streamlit | Haute | TODO | streamlit_app.py | CRUD utile, pas de boutons morts | tests manuels + notes |
| T05 | Gestion projets/tâches complète (édition, suppression contrôlée, filtres) | Streamlit+Backend | Haute | TODO | streamlit_app.py, modèles | Opérations persistées, validations | à définir |
| T06 | Affectations (tache_assignee, projet_utilisateur) en UI | Backend+Streamlit | Moyenne | TODO | schéma déjà là | Flux clairs | — |
| T07 | Commentaires/activités : UI et règles sujet | Streamlit | Moyenne | TODO | activite | Conforme sujet | — |
| T08 | Documents (upload/list/download/suppression contrôlée) | Backend+Streamlit | Moyenne | TODO | table document | Persistance + sécurité fichiers | — |
| T09 | Notifications UI | Streamlit | Basse/Moyenne | TODO | table notification | Liste + marquer lu si pertinent | — |
| T10 | Permissions / isolation organisations côté serveur | Sécurité+Backend | Haute | TODO | streamlit_app.py, requêtes | Tests d’isolation | — |
| T11 | Suite tests pytest élargie (hors smoke) | Tests | Moyenne | TODO | tests/ | `pytest` vert | — |
| T12 | Données démo sécurisées (pas de mot de passe initial connu en prod) | Scripts | Haute | TODO | scripts/create_*.py, docs | Procédure documentée | — |
| T13 | Déploiement Streamlit Cloud (URL publique testée) ou doc précise | Déploiement | Haute | BLOCKED | secrets, doc | URL ou blocage documenté | action humaine si besoin |
| T14 | Finaliser docs académiques (DOCX/PDF si outils) et matrice conforme | Docs | Moyenne | TODO | LIVRABLES_BD1 | Fichiers cohérents code | — |
