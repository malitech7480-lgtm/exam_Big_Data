# LIVRABLES BD1 — FASO-BARA (Groupe 8)

**Dakar Institute of Technology (DIT)** — Master 1 Intelligence Artificielle  
**Matière :** Base de données 1 — **Année :** 2026  
**Projet :** Conception d’une plateforme de gestion des projets, tâches et activités  
**Produit :** FASO-BARA — *Organisez. Collaborez. Avancez.*

## Groupe 8
- Alpha Abdoulaye LANSAR
- Zakaria LOURÉ

## Ordre conseillé de consultation
1. `01_PRESENTATION/08_GROUPE8_FASO_BARA_PRESENTATION.pdf`
2. `02_ANALYSE_FONCTIONNELLE/ETUDE_DU_BESOIN.md`
3. `03_DIAGRAMMES/DIAGRAMME_CONTEXTE.png` puis `MCD.png` / `MCD.pdf`
4. `04_MODELISATION/MCD.md`, `MLD.md`, `MPD.md`, `DICTIONNAIRE_DONNEES.md`
5. `05_CAS_UTILISATION/CAS_UTILISATION.md`
6. `06_REQUETES_SQL/30_REQUETES_FASO_BARA.sql`
7. `07_SCREENING/README.md` et `06_INTERFACES/maquettes/`
8. `09_CONFORMITE/MATRICE_CONFORMITE_PROFESSEUR.md`

## Livrables
| Dossier | Contenu |
|---|---|
| [01_PRESENTATION](01_PRESENTATION/) | Présentation PDF/DOCX (Groupe 8, <=10 pages) |
| [02_ANALYSE_FONCTIONNELLE](02_ANALYSE_FONCTIONNELLE/) | Étude du besoin, acteurs/fonctionnalités, règles de gestion |
| [03_DIAGRAMMES](03_DIAGRAMMES/) | Contexte, MCD, MLD, MPD (PNG/PDF) + sources Mermaid |
| [04_MODELISATION](04_MODELISATION/) | MCD, MLD, MPD, dictionnaire, contraintes, règles |
| [05_CAS_UTILISATION](05_CAS_UTILISATION/) | Cas d’utilisation + diagramme use case |
| [06_REQUETES_SQL](06_REQUETES_SQL/) | 30 requêtes SQL + explication |
| [07_SCREENING](07_SCREENING/) | Maquettes UI (SVG/PNG/PDF), design system, parcours, guide import Figma |
| [08_PERSPECTIVES](08_PERSPECTIVES/) | Améliorations futures |
| [09_CONFORMITE](09_CONFORMITE/) | Matrice de conformité + rapport d’audit final |
| [10_ANNEXES](10_ANNEXES/) | Annexes |

## Références techniques (cohérence)
- Schéma MySQL réel : `06_SQL/schema_mysql.sql`
- Migrations non destructives : `06_SQL/migration_audit_log.sql`, `06_SQL/migration_document_blob.sql`
- Anciennes versions conservées : `02_PRESENTATION_PROJET/`, `03_DOSSIER_TECHNIQUE/`, `05_SQL/` etc.

## Note de transparence
Le sujet précise que le travail est principalement de modélisation (implémentation non exigée). FASO-BARA est un prototype fonctionnel cohérent avec le modèle, présenté comme valeur ajoutée.

**Screening/Figma :** aucun fichier Figma cloud natif n’a pu être créé sans accès Figma (BLOCKED). Des maquettes SVG/PNG/PDF éditables + design system + parcours sont fournies dans `07_SCREENING/` avec procédure d’import Figma.
