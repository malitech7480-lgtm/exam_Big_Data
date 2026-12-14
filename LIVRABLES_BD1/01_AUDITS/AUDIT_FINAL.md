# AUDIT FINAL — Livrables BD1

**Date** : 2026-12-13

## 1) Travaux réalisés (cette itération)
- Arborescence `LIVRABLES_BD1/` créée (audits, présentation, dossier technique, modélisation, SQL, interfaces, extensions, base de données).
- Audit initial rédigé (`01_AUDITS/AUDIT_INITIAL.md`).
- Étude du besoin et analyse fonctionnelle (BF, BNF, RG) : `03_DOSSIER_TECHNIQUE/01_ETUDE_BESOIN_ANALYSE.md`.
- Diagramme de contexte (Mermaid) : `04_MODELISATION/Diagramme_Contexte/diagramme_contexte.mmd`.
- MCD (Mermaid ER) : `04_MODELISATION/MCD/mcd_mermaid.mmd`.
- MLD : `03_DOSSIER_TECHNIQUE/02_MLD.md`.
- MPD/Schéma SQL PostgreSQL : `05_SQL/schema_postgresql.sql` (+ copie dans `08_BASE_DE_DONNEES/sql/`).
- Dictionnaire (synthèse) : `03_DOSSIER_TECHNIQUE/03_DICTIONNAIRE_DONNEES.md`.
- Contraintes/règles détaillées : `03_DOSSIER_TECHNIQUE/04_CONTRAINTES_REGLES.md`.
- 30 requêtes SQL (10/10/10) : `05_SQL/30_requetes_sql.sql`.
- Extensions : `07_EXTENSIONS/Propositions_Amelioration.md`.
- Maquettes HTML (10 écrans) + documentation : `06_INTERFACES/`.
- Présentation (source Markdown, ≤10 pages ciblé) : `02_PRESENTATION_PROJET/Presentation_Projet.md`.
- Base FreeDB : fichiers sécurisés (`.env.example`, `.gitignore`), scripts `schema_postgresql.sql`, `donnees_demo.sql`, `verification_base.sql`, guides et README sauvegarde.

## 2) Exigences du sujet — statut (synthèse)
| Exigence | Statut |
|---|---|
| Étude du besoin / analyse fonctionnelle | Couvert (markdown) |
| Diagramme de contexte | Couvert (source Mermaid) |
| MCD complet + cardinalités | Couvert (Mermaid ER + texte) |
| MLD | Couvert |
| MPD + script SQL | Couvert (`schema_postgresql.sql`) |
| Dictionnaire des données | Couvert (synthèse) |
| Contraintes d’intégrité | Couvert |
| Scénarios / use cases | Partiel (description + référence doc préparatoire intégrée conceptuellement) — à enrichir en tableau UC final si exigé strictement |
| 10+10+10 requêtes SQL | Couvert |
| Écrans / maquettes | Couvert (HTML, 10 fichiers) |
| Propositions d’amélioration | Couvert |
| Document présentation ≤10 pages | Source Markdown fournie ; export DOCX/PDF à produire selon outils disponibles |
| Dossier technique complet (DOCX/PDF) | Non généré binaire ici ; sources Markdown/SQL/diagrammes fournis |

## 3) Tests effectués
- **Connexion à la base dédiée FreeDB** : vérifiée le 2026-12-14 (base `freedb_qBrrljLI`, MySQL 8.0.46) via `.env` ; 12 tables projet, 6 utilisateurs, 2 organisations, 3 équipes, 3 projets, 8 tâches.
- **30 requêtes SQL** : 30/30 exécutées en lecture seule via `python scripts/verify_sql_queries.py`.
- Vérifications locales effectuées : cohérence noms de tables/colonnes entre `schema_postgresql.sql`, `donnees_demo.sql`, `30_requetes_sql.sql` (relecture manuelle).

## 4) Anomalies corrigées pendant la mission
- Clarification du choix “journal unique `ACTIVITE`” (remplace la redondance COMMENTAIRE distincte proposée initialement) — documenté.
- Ajout explicite de la gestion XOR documents (projet/tâche) dans schéma et dictionnaire.
- Préparation conformité directive FreeDB (sécurité, pas de secrets, scripts dédiés).

## 5) Points restant à arbitrer / actions humaines
- (Terminé au 2026-12-14 : connexion et tests consignés dans `LIVRABLES_BD1/00_AUDIT/RAPPORT_CONNEXION_FREEdb.md` et `scripts/verify_sql_queries.py` — 30/30 requêtes en lecture seule.)
- Confirmer décision “commentaires uniquement via ACTIVITE” vs table séparée (impacts déjà tranchés vers ACTIVITE dans ce livrable).
- Générer les fichiers **DOCX/PDF** (présentation + dossier technique) depuis les Markdown (LibreOffice/pandoc si disponibles) et respecter le **nommage imposé** `numero_equipe_nom_projet_titre`.
- Ajouter diagramme UML Use Case graphique (PlantUML) si requis formellement (description fournie).

## 6) Limites
- Pas de backend Flask développé (hors périmètre demandé : modélisation + base + maquettes + docs).
- Les exports graphiques SVG/PNG des diagrammes Mermaid ne sont pas générés automatiquement ici (sources Mermaid fournies).