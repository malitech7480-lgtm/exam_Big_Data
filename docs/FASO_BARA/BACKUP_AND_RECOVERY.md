---
noteId: "e91b2ad0f9b311f19e1eeb5657188fa5"
tags: []

---

# Sauvegarde et restauration

## État
Aucune sauvegarde automatique vérifiée par l'agent (accès infra propriétaire non disponible). Ne pas considérer la sauvegarde comme opérationnelle sans preuve.

## Recommandations
- Sauvegarde MySQL logique quotidienne (`mysqldump`) + rétention (7/30 jours) sur stockage sécurisé propriétaire.
- Sauvegarder aussi schéma/migrations et `.env` hors Git (coffre secrets).
- Test de restauration mensuel sur base isolée.
- Avant migration: dump complet + test sur base de staging.

## Procédure de restauration (à valider par propriétaire)
1. Créer base vide isolée.
2. Importer dump.
3. Vérifier intégrité (tables, FK, comptes admin, audit_log).
4. Pointer app de test sur base restaurée.
5. Valider login/lecture/données critiques.

## Limites
- Pas de preuve de dump/restore exécuté dans cet environnement.
- Pas d'accès aux paramètres backup FreeDB/plateforme.
