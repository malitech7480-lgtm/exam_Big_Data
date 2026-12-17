---
noteId: "e91b51e2f9b311f19e1eeb5657188fa5"
tags: []

---

# Stratégie de tests — FASO-BARA

## Niveaux
- **Unitaires/services** : RBAC, audit, validations, workspace (`tests/test_audit.py`, `test_workspace_saas.py`, etc.).
- **UI AppTest** : login/signup/navigation (`tests/test_app_pages.py`).
- **Sécurité/isolation** : multi-tenant cross-org (`tests/test_multitenant_isolation.py`).
- **Intégration MySQL** : `tests/test_mysql_integration.py` — nécessite `TEST_MYSQL_URL` vers base dédiée `_test`.
- **E2E navigateur** : Playwright/AppTest manuel; public seulement sur parcours non destructifs.

## Données
- SQLite isolé par fixture/temp file pour tests locaux.
- Aucune écriture en base de production.

## Commandes
```bash
python3 -m py_compile streamlit_app.py services.py
python3 -m pytest -q
TEST_MYSQL_URL='mysql+pymysql://.../bd1_test?charset=utf8mb4' python3 -m pytest tests/test_mysql_integration.py -q
```
