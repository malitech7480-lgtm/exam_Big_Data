# NETTOYAGE — Journal des actions

## À faire (identifié par audit)
- Vérifier la présence de `__pycache__/`, `.pyc`, dossiers `instance/` générés : supprimer uniquement les caches sûrs si trouvés.
- Supprimer/archiver toute documentation qui impose PostgreSQL comme cible finale **après** remplacement par version MySQL (à faire en cohérence, sans perdre l’historique utile : préférer édition).

## Actions réalisées
- (En attente d’exécution) — ce fichier sera complété après nettoyage effectif.

## Non supprimé (volontairement)
- `LIVRABLES_BD1/` (livrables académiques).
- `.docx` sources.
- Code fonctionnel existant (conservé et adapté).

## Règle
Aucune suppression de données DB, aucun `DROP`, aucun reset destructif Git sans autorisation explicite.