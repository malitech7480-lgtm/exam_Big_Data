# Rapport de tests — BD1

## Résultats (2026-12-16)
| Suite | Commande | Résultat |
|---|---|---|
| pytest complet (sans MySQL) | `python3 -m pytest -q` | **27 passed, 3 skipped** |
| Intégration MySQL (base `_test` dédiée) | `TEST_MYSQL_URL=... python3 -m pytest tests/test_mysql_integration.py -q` | **3 passed** (contrôle antérieur Docker) |
| AppTest Streamlit base réelle | script AppTest admin/chef/membre | 10 pages chargées sans exception |
| Chaîne d'audit base réelle | `services.verify_audit_chain` | `ok: true`, 3 événements |

Total attendu avec MySQL : **30 tests passés**.

## Couverture
- `tests/test_services.py` : RBAC, isolation multi-organisations, participants, documents,
  notifications, validations, construction SQL sûre.
- `tests/test_app_pages.py` : login Streamlit, navigation, menus admin, isolation d’affichage.
- `tests/test_auth_routes.py` : pages Flask, CSRF, connexion réelle, changement de mot de passe.
- `tests/test_audit.py` : chaîne d'audit, filtres, limitation des connexions, complexité des
  mots de passe, validation des documents, XSS/login, page admin audit.
- `tests/test_mysql_integration.py` : schéma MySQL réel, contraintes et requêtes.
- `tests/test_smoke.py` : factory Flask et démarrage.

## Limite actuelle
Les 3 tests MySQL restent skippés dans l'environnement courant : l'utilisateur FreeDB n'a pas le
privilège de créer une base `_test` dédiée. Ne jamais les exécuter sur la base de production.

## Notes
- Les 3 tests MySQL sont ignorés si `TEST_MYSQL_URL` n’est pas défini.
- La base de test doit être dédiée et son nom doit se terminer par `_test`.
- Aucun test destructif n’est exécuté sur `freedb_qBrrljLI`.
