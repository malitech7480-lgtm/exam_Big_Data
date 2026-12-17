---
noteId: "e91b51e1f9b311f19e1eeb5657188fa5"
tags: []

---

# Résultats tests

## Exécutés
| Date | Commande | Résultat |
|---|---|---|
| 2026-12-16 | `python3 -m py_compile streamlit_app.py services.py` | PASS |
| 2026-12-16 | `python3 -m pytest -q` | **36 passed, 3 skipped, 0 failed** |
| 2026-12-16 | `python3 -m pytest tests/test_multitenant_isolation.py tests/test_workspace_saas.py -q` | **9 passed** |

## Détail skips
- `tests/test_mysql_integration.py::test_real_mysql_schema_migration_and_audit_chain` — SKIPPED
- `tests/test_mysql_integration.py::test_real_mysql_unique_email_and_task_check_constraint` — SKIPPED
- `tests/test_mysql_integration.py::test_real_mysql_document_blob_roundtrip` — SKIPPED
Raison: `TEST_MYSQL_URL` absent / base MySQL `_test` dédiée non disponible. Exécution sur production interdite.

## Non exécutés
- Playwright E2E public interactif (NOT TESTED).
- Tests de performance comparatifs (NOT TESTED).
- Tests MySQL réels (BLOCKED).
