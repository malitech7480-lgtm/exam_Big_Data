---
noteId: "039bfde1f9a911f19e1eeb5657188fa5"
tags: []

---

# Manual Actions Required

1. **Owner Streamlit Cloud (`malitech7480-lgtm`)** : vérifier secrets/logs/paramètres app `exambigdata-uynwbb3dfyjkpo4hrnpqpn`.
2. **Rotation secrets exposés historiquement** (DB FreeDB, SECRET_KEY, ADMIN_PASSWORD, DEMO_PASSWORD, token GitHub) via interfaces officielles ; mettre à jour `.env` local et secrets Streamlit Cloud. Ne pas partager valeurs dans chat.
3. **Base MySQL `_test`** dédiée pour exécuter les 3 tests d’intégration `tests/test_mysql_integration.py`.
4. **Revue mobile visuelle humaine** sur appareils réels si validation UX finale requise.
