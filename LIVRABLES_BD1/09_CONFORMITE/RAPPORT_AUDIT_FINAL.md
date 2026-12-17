---
noteId: "15579d21f9bb11f19e1eeb5657188fa5"
tags: []

---

# Rapport d’audit académique final — FASO-BARA (Groupe 8)

## Périmètre audité
- Sujet officiel : `projet__01 bdd dit 2026 m1_IA__gest proj (1).docx` (lu).
- Dépôt local : `/home/anonymous/Documents/data_base/Examen` (état réel inspecté).
- Livrables existants `LIVRABLES_BD1/` + docs projet + code/schéma SQL.

## Constats initiaux
- Nombreux livrables déjà présents (analyse, MLD, dictionnaire, use cases, SQL, maquettes, schéma MySQL).
- Lacunes : présentation nommée avec placeholder, dictionnaire sans tables d’extension, MCD source/visuel à aligner explicitement sur schéma réel, structure de remise non normalisée “Groupe 8”, matrice conformité professeur non consolidée, README livrables non orienté remise.

## Corrections réalisées
- Création structure de remise `01_PRESENTATION` à `10_ANNEXES`.
- Présentation Groupe 8 PDF+DOCX (<=10 pages) avec identité académique complète.
- MCD/MLD/MPD/dictionnaire/contraintes/règles alignés sur le schéma MySQL réel (`schema_mysql.sql`).
- Ajout sources diagrammes Mermaid (contexte, MCD, use case) + PNG/PDF lisibles.
- 30 requêtes SQL SELECT (S/I/A) + explication.
- Cas d’utilisation consolidés + diagramme.
- Screening documenté (10 maquettes HTML).
- Perspectives séparant réalisé/futur.
- Matrice conformité et README de remise.

## Cohérence modèle
- MCD ↔ MLD : OK (N,N résolues en tables associatives; XOR document conservé).
- MLD ↔ MPD : OK (noms/tables/PK/FK cohérents avec `schema_mysql.sql`).
- Dictionnaire ↔ MPD : OK (noyau + extensions document_blob/audit_log/login_attempt).
- Requêtes ↔ MPD : OK (tables/colonnes existantes, MySQL, lecture seule).

## Mise à jour screening (livraison finale)
- 19 écrans UI vectoriels (SVG) + 19 PNG + PDF multi-pages produits dans `LIVRABLES_BD1/07_SCREENING/EXPORTS/`.
- Design system, inventaire, 3 parcours, guide prototype/import Figma ajoutés.
- Fichier Figma cloud natif: **BLOCKED** (aucun token/connecteur/session Figma). Procédure d’import documentée.
- Maquettes HTML historiques conservées; aucune capture live fictive.

## Limites honnêtes
- Fichier Figma natif cloud non créé (BLOCKED par absence d’accès Figma).
- Captures d’écran live du déploiement public non produites automatiquement.
- Tests MySQL intégration dédiés non exécutés (pas de base `_test`).
- Validation interactive publique non réalisée dans cette passe.
- Aucun changement applicatif/DB production effectué.

## Verdict
**READY WITH RESERVATIONS** — livrables académiques complets et cohérents livrés; screening UX/UI fourni (SVG/PNG/PDF) mais fichier Figma cloud natif bloqué par accès manquant.
