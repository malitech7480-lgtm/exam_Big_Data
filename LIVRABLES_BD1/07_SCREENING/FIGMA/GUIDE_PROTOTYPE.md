---
noteId: "d4439f63f9be11f19e1eeb5657188fa5"
tags: []

---

# Guide Prototype — FASO-BARA

## Prototype (interactions à configurer dans Figma)
Le prototype est décrit pour être reconstruit en < 10 minutes après import SVG.

### Flux 1 — Nouvel utilisateur
1. `01-login-desktop` → clic onglet « Créer un compte » / lien inscription => `04-signup-desktop`
2. `04-signup-desktop` → clic « Créer mon compte » => `19-signup-succes-desktop` (état succès)
3. `19-signup-succes-desktop` → « Accéder à mon espace » => `05-workspace-onboarding-desktop`
4. `05-workspace-onboarding-desktop` → « Créer l’espace » => `06-dashboard-desktop`

### Flux 2 — Chef de projet
1. `01-login-desktop` → « Se connecter » => `06-dashboard-desktop`
2. Dashboard → menu « Projets » => `10-projets-desktop`
3. Projets → sélection projet / détail => zone détail dans `10-projets-desktop`
4. Projets → menu « Tâches » => `11-kanban-desktop`
5. Kanban → carte tâche => `14-tache-detail-desktop`
6. Détail tâche → retour menu Tâches => `11-kanban-desktop`

### Flux 3 — Membre
1. `01-login-desktop` (erreur possible : `18-login-erreur-desktop`) => `06-dashboard-desktop`
2. Dashboard → « Tâches » => `11-kanban-desktop`
3. Tâche => `14-tache-detail-desktop`
4. Commentaire publié (simulation) => `16-notifications-desktop`
5. Notifications => `06-dashboard-desktop`

### États couverts
- Connexion normale, erreur connexion, inscription, succès inscription.
- Dashboard desktop/tablette/mobile.
- Kanban desktop/tablette/mobile.
- Détail tâche/commentaires, documents, notifications, admin/audit.

## Note
Interactions = simulation de navigation (prototype Figma). Aucune opération réelle en base.
