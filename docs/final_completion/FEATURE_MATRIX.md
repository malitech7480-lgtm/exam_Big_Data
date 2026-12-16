# Feature Matrix (réelle)

| Module | État | Preuve | Limite |
|---|---|---|---|
| Authentification / session | OPERATIONAL | tests pytest, login Playwright public | MFA non implémentée |
| RBAC ADMIN/CHEF/MEMBRE | OPERATIONAL | services.py + tests services/audit | revue manuelle owner Streamlit non faite |
| Isolation multi-organisations | OPERATIONAL | tests isolation/RBAC | E2E inter-org sur prod non exécuté (données réelles) |
| Projets CRUD + filtres | OPERATIONAL | UI + tests + smoke public | portfolio avancé limité |
| Tâches CRUD + affectations | OPERATIONAL | UI + tests | dépendances/sous-tâches avancées non livrées |
| Kanban tâches | PARTIAL | vue Kanban par statut (données réelles) déployée | drag-drop persistant non fiable en Streamlit pur |
| Calendrier/Gantt | MISSING | non implémenté | fallback agenda non ajouté |
| Commentaires/activité | OPERATIONAL | module Activités/Journal + audit | mentions riches limitées |
| Documents | OPERATIONAL | upload/download contrôlé, validation type/taille | persistance disque cloud limitée |
| Notifications | OPERATIONAL | centre notifications, marquer lu | pas temps réel (refresh Streamlit) |
| Dashboard analytics réel | OPERATIONAL | KPI + 6 graphiques Plotly SQL, public vérifié | filtres avancés limités |
| Recherche globale | OPERATIONAL | page Recherche, périmètre RBAC | indexation full-text non ajoutée |
| Rapports/exports | PARTIAL | page Rapports données réelles | export PDF/Excel non ajouté |
| Automatisations/modèles | MISSING | non implémenté | nécessite moteur/idempotence planifiée |
| Audit log chaîné SHA-256 | OPERATIONAL | migration FreeDB, page admin, tests, chaîne ok | rotation secrets owner à faire |
