---
noteId: "15579d20f9bb11f19e1eeb5657188fa5"
tags: []

---

# Matrice de conformité — Sujet BD1 DIT (Groupe 8)

**Référence :** `projet__01 bdd dit 2026 m1_IA__gest proj.docx` (sujet officiel).  
**Groupe 8 :** Alpha Abdoulaye LANSAR ; Zakaria LOURÉ.

| Exigence professeur | Statut | Preuve (fichier) | Commentaire / action |
|---|---|---|---|
| Étude du besoin (analyse fonctionnelle) | PASS | `02_ANALYSE_FONCTIONNELLE/ETUDE_DU_BESOIN.md` | Contexte, besoins, acteurs, fonctionnalités. |
| Liste des acteurs | PASS | `02_ANALYSE_FONCTIONNELLE/ACTEURS_ET_FONCTIONNALITES.md` | Admin/Chef/Membre/Système/Visiteur. |
| Liste des fonctionnalités | PASS | `02_ANALYSE_FONCTIONNELLE/ETUDE_DU_BESOIN.md`, `ACTEURS_ET_FONCTIONNALITES.md` | Par acteur. |
| Diagramme de contexte | PASS | `03_DIAGRAMMES/DIAGRAMME_CONTEXTE.png`, `SOURCES_DIAGRAMMES/diagramme_contexte.mmd` | Acteurs + système FASO-BARA. |
| MCD complet avec cardinalités | PASS | `03_DIAGRAMMES/MCD.png`, `MCD.pdf`, `04_MODELISATION/MCD.md`, `SOURCES_DIAGRAMMES/mcd_fasobara.mmd` | Cardinalités Merise, associations N,N résolues. |
| MLD (tables, colonnes, clés) | PASS | `04_MODELISATION/MLD.md`, `03_DIAGRAMMES/MLD.png` | PK/FK explicites. |
| MPD (tables optimisées, types SQL) | PASS | `04_MODELISATION/MPD.md`, `03_DIAGRAMMES/MPD.png`, `06_SQL/schema_mysql.sql` | MySQL 8, types/contraintes/index. |
| Dictionnaire des données | PASS | `04_MODELISATION/DICTIONNAIRE_DONNEES.md` | Toutes tables noyau + extensions. |
| Contraintes d’intégrité | PASS | `04_MODELISATION/CONTRAINTES_INTEGRITE.md`, `06_SQL/schema_mysql.sql` | PK/FK/CHECK/UNIQUE/XOR. |
| Règles de gestion | PASS | `02_ANALYSE_FONCTIONNELLE/REGLES_DE_GESTION.md`, `04_MODELISATION/REGLES_GESTION.md` | RG01-RG25. |
| Scénarios utilisateurs (Use cases) | PASS | `05_CAS_UTILISATION/CAS_UTILISATION.md`, `DIAGRAMME_USE_CASE.png` | Nominal/alternatifs/postconditions. |
| 10 requêtes SQL simples | PASS | `06_REQUETES_SQL/30_REQUETES_FASO_BARA.sql` | S01-S10, SELECT only. |
| 10 requêtes SQL intermédiaires | PASS | `06_REQUETES_SQL/30_REQUETES_FASO_BARA.sql` | I01-I10. |
| 10 requêtes SQL avancées | PASS | `06_REQUETES_SQL/30_REQUETES_FASO_BARA.sql` | A01-A10. |
| Explication requêtes | PASS | `06_REQUETES_SQL/EXPLICATION_REQUETES.md` | Objectif/résultat attendu. |
| Quelques écrans (screening) | PASS (maquettes UI) | `07_SCREENING/README.md`, `07_SCREENING/EXPORTS/SVG/` (19), `EXPORTS/PNG/`, `EXPORTS/PDF/FASO-BARA_MAQUETTES_UI_GROUPE8.pdf` | Maquettes UI vectorielles + design system + 3 parcours. Fichier Figma cloud natif: BLOCKED (pas d'accès). Maquettes HTML historiques conservées. |
| Document de présentation PDF/Word max 10 pages | PASS | `01_PRESENTATION/08_GROUPE8_FASO_BARA_PRESENTATION.pdf`, `.docx` | Nom inclut groupe 8/projet. PDF 4 pages (<=10). |
| Dossier de modélisation / MCD image ou PDF | PASS | `03_DIAGRAMMES/MCD.pdf`, `MCD.png` | Présents. |
| Fichier SQL des requêtes | PASS | `06_REQUETES_SQL/30_REQUETES_FASO_BARA.sql` | 30 requêtes. |
| Propositions d’amélioration | PASS | `08_PERSPECTIVES/AMELIORATIONS_FUTURES.md` | Réalisé vs perspectives séparés. |
| Application (contexte sujet) | PASS (prototype) | dépôt + URL app | Prototype fonctionnel présenté comme extension du sujet (modélisation exigée). |
| Cohérence MCD/MLD/MPD/SQL | PASS | docs 03/04/06 | Vérifiée manuellement sur entités/PK/FK/XOR. |
| Identité académique Groupe 8 | PASS | tous docs de présentation/conformité | DIT, M1 IA, BD1, 2026, Groupe 8, 2 membres. |
| Déploiement public validé interactif | NOT VERIFIED | URL publique | CI/tests locaux OK; validation propriétaire Streamlit non réalisée. |
| Tests MySQL intégration dédiés | NOT VERIFIED | `tests/test_mysql_integration.py` | 3 skips sans base `_test`. |
