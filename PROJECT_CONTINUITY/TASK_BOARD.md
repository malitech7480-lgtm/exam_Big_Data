---
noteId: "2a92f6d0f76811f196983b9fb0ce4c21"
tags: []

---

# Tableau des tâches (TASK_BOARD)

Statuts : `TODO` | `IN_PROGRESS` | `BLOCKED` | `TESTING` | `DONE` | `VERIFIED`

| ID | Description | Agent | Priorité | Statut | Fichiers / zone | Critères d’acceptation | Validation |
|----|-------------|-------|----------|--------|-----------------|------------------------|------------|
| T01 | Créer `PROJECT_CONTINUITY/` et fichiers de base | Coord | Haute | VERIFIED | PROJECT_CONTINUITY/* | Tous les fichiers présents, lisibles | Revue manuelle |
| T02 | Synchroniser état Git (log, status, remote) et documenter | Coord | Haute | DONE | repo, ETAT_PROJET | `git status` propre, hash notés | vérifié 2026-03-13 |
| T03 | Relire `Seujet.docx` + matrice et lister écarts Streamlit | Archi/Conformité | Haute | TODO | Seujet.docx, streamlit_app.py, LIVRABLES_BD1 | Liste écrite dans ETAT ou fichier dédié | — |
| T04 | Améliorer Streamlit : gestion organisations/équipes complète (selon sujet) | Streamlit | Haute | IN_PROGRESS | streamlit_app.py | Membres équipe en UI ajoutés (admin) | partiel |
| T05 | Gestion projets/tâches complète (édition, suppression contrôlée, filtres) | Streamlit+Backend | Haute | IN_PROGRESS | streamlit_app.py, modèles | Création + listes OK ; édition/suppression à compléter | partiel |
| T06 | Affectations (tache_assignee) en UI | Backend+Streamlit | Moyenne | DONE | streamlit_app.py | Ajout/lecture affectations tâche | vérifié code |
| T07 | Commentaires/activités : UI et règles sujet | Streamlit | Moyenne | IN_PROGRESS | activite | Ajout + liste par tâche | partiel |
| T08 | Documents (upload/list/download/suppression contrôlée) | Backend+Streamlit | Moyenne | TODO | table document | Persistance + sécurité fichiers | — |
| T09 | Notifications UI | Streamlit | Basse/Moyenne | DONE | streamlit_app.py | Liste + marquer lu | vérifié code |
| T10 | Permissions / isolation organisations côté serveur | Sécurité+Backend | Haute | TODO | streamlit_app.py, requêtes | Tests d’isolation | — |
| T11 | Suite tests pytest élargie (hors smoke) | Tests | Moyenne | TODO | tests/ | `pytest` vert | — |
| T12 | Données démo sécurisées (pas de mot de passe initial connu en prod) | Scripts | Haute | TODO | scripts/create_*.py, docs | Procédure documentée | — |
| T13 | Déploiement Streamlit Cloud (URL publique testée) ou doc précise | Déploiement | Haute | BLOCKED | secrets, doc | URL ou blocage documenté | action humaine si besoin |
| T14 | Finaliser docs académiques (DOCX/PDF si outils) et matrice conforme | Docs | Moyenne | TODO | LIVRABLES_BD1 | Fichiers cohérents code | — |
