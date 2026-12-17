---
noteId: "76ffbaa1f9af11f19e1eeb5657188fa5"
tags: []

---

# Plan de transformation (exécuté / priorisé)

## P0 (fait/engagé)
- Rebranding visible EXAM BIG DATA -> FASO-BARA (UI, templates, titres).
- Correction auth: déconnexion réelle + purge session + auto-login après inscription active (rôle MEMBRE forcé).
- Documentation conformité/architecture/audit initial.

## P1 (sécurité/qualité, partiel)
- RBAC serveur déjà présent; audit multi-org à renforcer par tests ciblés.
- Validation formulaires/mots de passe/documents déjà présente.
- Vérifier absence secrets fichiers suivis (fait).

## P2 (UX/produit)
- Dashboard réel conservé; améliorer cohérence branding et états.
- Landing/présentation publique: PARTIAL (pas de refonte complète risquée).

## P3 (déploiement/validation)
- Tests locaux/CI: PASS.
- Validation publique visuelle/E2E post-deploy: NOT TESTED/BLOCKED (owner).
- Rotation secrets: action humaine propriétaire (BLOCKED).

## Hors périmètre (non fait)
- Migration framework/architecture.
- Paiement/facturation réelle.
- Email reset sans service configuré.
- Toute modification destructive DB prod.
