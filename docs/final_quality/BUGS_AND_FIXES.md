---
noteId: "039bfde3f9a911f19e1eeb5657188fa5"
tags: []

---

# Bugs & Fixes (campagne finale)

| ID | Gravité | Page/Fichier | Problème | Cause | Correction | Validation | Statut |
|---|---|---|---|---|---|---|---|
| Q-001 | P3 | `streamlit_app.py` (Rapports) | Message “Aucune tâche en retard.” affiché en succès vert, ton inadapté | `st.success` utilisé pour un état vide | Remplacé par `st.info("Aucune tâche en retard dans votre périmètre.")` | `py_compile` + `pytest` 27 passed/3 skipped + AppTest smoke 13 pages OK | PASS |

## Anomalies recherchées (non reproduites / non observées)
- Pas de `st.exception`/traceback exposé utilisateur dans le code applicatif (gestion via `show_error()` générique, détail log serveur). PASS (revue code).
- Pas de marqueurs TODO/FIXME/lorem/en construction dans `streamlit_app.py`, `services.py`, routes Flask. PASS (grep).
- Aucun test en échec. PASS (pytest).
