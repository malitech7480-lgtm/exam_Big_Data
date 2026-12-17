---
noteId: "4baf66f1f9b111f19e1eeb5657188fa5"
tags: []

---

# 13 — Rapport tests fonctionnels SaaS

## Commandes exécutées
```bash
python3 -m py_compile streamlit_app.py services.py
python3 -m pytest -q
python3 -m pytest tests/test_workspace_saas.py tests/test_multitenant_isolation.py -q
```

## Résultats
- `py_compile` : PASS.
- Suite complète : **36 passed, 3 skipped, 0 failed** (1 warning tiers anyio).
- Nouveaux tests ciblés : **9 passed**.
  - `tests/test_multitenant_isolation.py` : 6 passed.
  - `tests/test_workspace_saas.py` : 3 passed.

## Skips (réels)
- `tests/test_mysql_integration.py` (3 tests) : SKIPPED — `TEST_MYSQL_URL` absent / pas de base MySQL `_test` dédiée autorisée. Exécution sur prod interdite.

## Couverture ajoutée
- Isolation inter-organisations (projet/tâche/document/notification/require_org_access).
- Création espace de travail SaaS + règle de rôle.

## Non exécutés
- Playwright E2E public.
- Tests de charge/perf.
- Validation mobile réelle.
