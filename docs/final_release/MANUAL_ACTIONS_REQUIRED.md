---
noteId: "0f9f54a7f9ab11f19e1eeb5657188fa5"
tags: []

---

# Manual Actions Required

1. Owner Streamlit Cloud (`malitech7480-lgtm`): vérifier logs/secrets/paramètres et confirmer redéploiement du commit `d862b0e`.
2. Rotation secrets historiquement exposés (DB FreeDB, SECRET_KEY, ADMIN_PASSWORD, DEMO_PASSWORD, token GitHub) via interfaces officielles; mise à jour `.env` + secrets Streamlit Cloud.
3. Fournir base MySQL `_test` pour exécuter `tests/test_mysql_integration.py`.
4. Exécuter validation visuelle mobile réelle sur appareils.
