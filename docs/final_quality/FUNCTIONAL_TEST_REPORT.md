---
noteId: "039bfde4f9a911f19e1eeb5657188fa5"
tags: []

---

# Functional / Automated Test Report

## Exécuté (VERIFIED)
- `python3 -m py_compile services.py streamlit_app.py app/auth/routes.py app/main/routes.py app/models.py scripts/migrate_audit_log.py` : PASS.
- `python3 -m pytest -q` : **27 passed, 3 skipped, 0 failed** (après correction).
- AppTest Streamlit (DB SQLite isolée `/tmp/opencode/qa.db`, aucune prod) : connexion admin + navigation 13 pages sans exception (`Tableau de bord, Projets, Tâches, Équipes, Documents, Activités / Journal, Notifications, Recherche, Rapports, Organisations, Utilisateurs (admin), Journal d'audit, Changer mot de passe`) : PASS.
- CI GitHub Actions run `49932085422` (SHA `81aff56`) : SUCCESS.

## Non exécuté / bloqué
- Tests MySQL intégration (3) : BLOCKED (nécessite `TEST_MYSQL_URL` vers base dédiée `_test`; prod interdite).
- Playwright E2E écritures sur base isolée dédiée : NOT TESTED (pas d’environnement E2E isolé connecté).
- Parcours public Playwright post-commit `81aff56` complet tous rôles : NOT TESTED cette passe (vérification publique antérieure sur commits précédents + CI verte).

## Régression
- Aucune régression détectée par pytest/AppTest après Q-001.
