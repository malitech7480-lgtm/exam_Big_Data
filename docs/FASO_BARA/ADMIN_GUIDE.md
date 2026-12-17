---
noteId: "e91adcb0f9b311f19e1eeb5657188fa5"
tags: []

---

# Guide administrateur — FASO-BARA

## Rôle ADMIN
L'ADMIN gère les utilisateurs, organisations, rôles/activation et consulte le journal d'audit. Il ne doit pas utiliser de comptes partagés.

## Actions
- **Organisations** : créer/modifier/supprimer (suppression refusée si équipes rattachées).
- **Utilisateurs (admin)** : créer comptes, changer rôle, activer/désactiver, réinitialiser mot de passe.
- **Journal d'audit** : filtrer, consulter, exporter CSV (action auditée).

## Sécurité
- Ne jamais attribuer ADMIN via inscription publique (impossible côté service).
- Désactiver un compte compromis.
- Vérifier la chaîne d'intégrité du journal d'audit.
- Ne pas exposer de secrets dans tickets/captures/logs.
- Rotation des secrets historiquement exposés: action propriétaire (voir DEPLOYMENT/SECURITY).

## Support
En cas d'erreur: consulter logs applicatifs/hébergeur (accès propriétaire requis) et le journal d'audit.
