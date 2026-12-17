---
noteId: "76ff9391f9af11f19e1eeb5657188fa5"
tags: []

---

# Exigences professeur (synthèse de conformité)

Sources examinées: `LIVRABLES_BD1/MATRICE_CONFORMITE_SUJET.md`, `README.md`, schémas SQL, tests, application.

| Exigence | Statut | Preuve | Note |
|---|---|---|---|
| Étude du besoin / analyse fonctionnelle | PASS | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/01_ETUDE_BESOIN_ANALYSE.md` | Conservé |
| MCD (cardinalités) | PASS | `LIVRABLES_BD1/04_MODELISATION/MCD/*` | Conservé |
| MLD/MPD MySQL | PASS | `LIVRABLES_BD1/06_SQL/schema_mysql.sql`, `02_MLD.md` | Conservé |
| Dictionnaire des données | PASS | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/03_DICTIONNAIRE_DONNEES.md` | Conservé |
| Contraintes d'intégrité | PASS | Schémas SQL + services/tests | Conservé |
| UC01-UC15 / scénarios | PASS | `LIVRABLES_BD1/04_MODELISATION/UML/use_case_description.md` | Conservé |
| 30 requêtes SQL (10/10/10) | PASS | `LIVRABLES_BD1/06_SQL/30_REQUETES_BD1.sql`, vérif lecture seule | Conservé |
| Maquettes écrans | PASS | `LIVRABLES_BD1/06_INTERFACES/maquettes/` | Conservé |
| Application fonctionnelle testée | PASS (local/CI) | `streamlit_app.py`, `app/`, tests pytest/AppTest | Public: PARTIAL |
| Utilisateurs/rôles Admin-Chef-Membre | PASS | schéma + seed + RBAC serveur | Rôle public inscription=MEMBRE |
| Projets/tâches/activités/documents/notifications | PASS | schéma + services + UI | Conservé |
| Livrables académiques (DOCX/PDF/SQL/modelisation) | PASS | `LIVRABLES_BD1/*` | Nommage équipe à confirmer par équipe |
| Déploiement public URL testée | PARTIAL | URL Streamlit publique répond, CI verte | Accès owner Streamlit/logs non disponible |

Aucune fonctionnalité académique supprimée lors du rebranding FASO-BARA.
