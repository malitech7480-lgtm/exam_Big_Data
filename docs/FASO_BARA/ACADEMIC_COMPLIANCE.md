# Conformité académique

## Contexte
Projet BD1 — M1 IA & Data Science (DIT). Les livrables académiques sont conservés dans `LIVRABLES_BD1/`.

## Matrice synthétique
| Exigence | Preuve | Statut |
|---|---|---|
| Analyse besoin | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/01_ETUDE_BESOIN_ANALYSE.md` | PASS |
| MCD/MLD/MPD/dictionnaire | `LIVRABLES_BD1/04_MODELISATION/*`, `03_DOSSIER_TECHNIQUE/*`, `06_SQL/*` | PASS |
| 30 requêtes SQL | `LIVRABLES_BD1/06_SQL/30_REQUETES_BD1.sql` | PASS |
| Contraintes/règles | SQL + `services.py` + tests | PASS |
| Cas d'utilisation | `LIVRABLES_BD1/04_MODELISATION/UML/use_case_description.md` | PASS |
| Application fonctionnelle | `streamlit_app.py`, `app/`, tests | PASS (local/CI) |
| Rôles Admin/Chef/Membre | services + UI + tests | PASS |
| CRUD métier complet | UI + services + DB | PASS |
| Déploiement public | URL Streamlit Cloud | PARTIAL (validation interactive owner limitée) |

Le rebranding FASO-BARA est une évolution professionnelle; les artefacts académiques restent identifiables.
