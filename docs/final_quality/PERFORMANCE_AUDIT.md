---
noteId: "039c24f0f9a911f19e1eeb5657188fa5"
tags: []

---

# Performance Audit

## Mesures réelles
- Non instrumentées par chronométrage avant/après par page dans cette passe (pas d’instrumentation ajoutée en prod). NOT TESTED (quantitatif).

## Constats code (VERIFIED)
- Dashboard/rapports/recherche utilisent requêtes SQL agrégées/filtrées par périmètre (`visible_project_ids`/`visible_task_ids`) et `LIMIT` sur listes sensibles.
- Cache Streamlit utilisé uniquement pour ressources globales sûres (`get_engine`, `ensure_audit_schema` par URL DB) — pas de cache de données utilisateur/organisation. Risque fuite cache évité.

## Risques performance restants
- Reruns Streamlit peuvent ré-exécuter requêtes par page (comportement Streamlit). Optimisation plus poussée nécessiterait refactor/cache isolé par (user_id, org_scope, filtres) avec invalidation prudente.
- Latence réseau FreeDB/Streamlit Cloud externe : BLOCKED à mesurer précisément sans instrumentation propriétaire.

## Action
- Aucune optimisation risquée appliquée (sécurité/isolation prioritaire).
