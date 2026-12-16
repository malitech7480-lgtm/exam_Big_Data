---
noteId: "a6c20b10f98411f19e1eeb5657188fa5"
tags: []

---

# Rapport de tests

- **Date** : 2026-12-16
- **Environnement** : Python 3.10 local, SQLite pour la suite unitaire, MySQL FreeDB pour les
  contrôles réels en lecture seule.

## Résultats

| Vérification | Commande | Résultat |
|---|---|---|
| Suite de tests | `python3 -m pytest -q` | **27 passed, 3 skipped** |
| Compilation | `python3 -m py_compile ...` | OK |
| AppTest Streamlit (base réelle, lecture seule) | pages admin/chef/membre | 10 pages chargées sans exception |
| Chaîne d'audit (base réelle) | `services.verify_audit_chain` | `ok: true`, 3 événements vérifiés |
| Requêtes SQL lecture seule | `python3 scripts/verify_sql_queries.py` | 30/30 (contrôle antérieur) |

## Tests ajoutés (`tests/test_audit.py`)
- `test_audit_event_chain_and_filters` : chaîne d'intégrité, filtres et pagination.
- `test_login_throttle_server_side` : verrouillage après échecs et réinitialisation après succès.
- `test_password_complexity_enforced` : politique de complexité des mots de passe.
- `test_document_type_and_magic_validation` : liste blanche d'extensions et signatures binaires.
- `test_streamlit_login_audited_and_xss_escaped` : audit de connexion et échappement XSS.
- `test_admin_audit_page_loads_and_chain_verifies` : page admin, export et vérification de chaîne.

## Tests ignorés
Les 3 tests de `tests/test_mysql_integration.py` sont ignorés sans `TEST_MYSQL_URL` pointant vers
une base dont le nom se termine par `_test`. L'utilisateur MySQL FreeDB ne dispose que de
privilèges sur `freedb_qBrrljLI` et ne peut pas créer de base `_test` ; les exécuter sur la base
de production serait destructif et interdit.

## Limites
- La vérification du déploiement public Streamlit Cloud est bloquée par l'authentification viewer
  de l'URL publique.
- Les tests d'intégration MySQL restent à exécuter sur une base de test autorisée.
