# Rapport de tests — BD1

## Résultats (2026-12-14)
| Suite | Commande | Résultat |
|---|---|---|
| pytest complet (sans MySQL) | `python3 -m pytest -q` | **19 passed, 3 skipped** |
| Intégration MySQL Docker | `TEST_MYSQL_URL=... python3 -m pytest tests/test_mysql_integration.py -q` | **3 passed** |
| AppTest Streamlit base réelle | script AppTest admin/chef/membre | pages chargées sans exception |

Total attendu avec MySQL : **22 tests passés**.

## Couverture
- `tests/test_services.py` : RBAC, isolation multi-organisations, participants, documents,
  notifications, validations, construction SQL sûre.
- `tests/test_app_pages.py` : login Streamlit, navigation, menus admin, isolation d’affichage.
- `tests/test_auth_routes.py` : pages Flask, CSRF, connexion réelle, changement de mot de passe.
- `tests/test_mysql_integration.py` : schéma MySQL réel, contraintes et requêtes.
- `tests/test_smoke.py` : factory Flask et démarrage.

## Notes
- Les 3 tests MySQL sont ignorés si `TEST_MYSQL_URL` n’est pas défini.
- La base de test doit être dédiée et son nom doit se terminer par `_test`.
- Aucun test destructif n’est exécuté sur `freedb_qBrrljLI`.
