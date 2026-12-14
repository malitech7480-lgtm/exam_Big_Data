# Présentation du projet (synthèse ≤ 10 pages — source Markdown)

> **Fichier cible** : `Presentation_Projet.docx` / `.pdf` (à générer depuis ce contenu, mise en page soignée).  
> **Nom de fichier imposé par le sujet** : `numero_equipe_nom_projet_titre` (à compléter par l’équipe).

---

## Page de garde (à compléter)
- Dakar Institute of Technology (DIT) — Master 1 Intelligence Artificielle
- Cours : Base de données 1
- Projet : Conception d’une plateforme nationale de gestion des projets, tâches et activités
- Équipe : [Numéro] — [Noms]
- Année : 2025–2026
- Encadrant : [Nom]

---

## 1. Présentation et contexte
Une institution publique et plusieurs ONG collaborent sur des projets de développement. Les échanges sont dispersés (fichiers, messages, suivis manuels), d’où un risque de perte d’information, de double saisie et de faible traçabilité. La plateforme proposée centralise **organisations, équipes, utilisateurs, projets, tâches, activités (journal), documents et notifications** dans un système d’information unique.

## 2. Problématique et objectifs
**Problématique** : comment modéliser et structurer une base de données collaborative, sécurisée et traçable pour le pilotage de projets multi-organisations ?

**Objectif général** : concevoir (MCD, MLD, MPD PostgreSQL) une solution cohérente et documentée.

**Objectifs spécifiques** : entités et relations, règles de gestion, contraintes d’intégrité, scénarios d’usage, maquettes d’écrans, 30 requêtes SQL, pistes d’extensions.

## 3. Étude du besoin (résumé)
- **Acteurs** : Administrateur, Chef de projet, Membre, Système.
- **Fonctionnalités clés** : gestion des comptes/équipes/projets/tâches, affectations 0..n, journal d’activités, documents (liés à projet ou tâche), notifications.
- **Exigences non fonctionnelles** : sécurité, intégrité, traçabilité, maintenabilité, ergonomie.

*(Détail complet : `03_DOSSIER_TECHNIQUE/01_ETUDE_BESOIN_ANALYSE.md`.)*

## 4. Acteurs et fonctionnalités (vue synthétique)
| Acteur | Principales actions |
|---|---|
| Administrateur | Organisations, utilisateurs, équipes, supervision |
| Chef de projet | Projets, tâches, affectations, suivi |
| Membre | Exécution, avancement, commentaires (journal), documents |
| Système | Journalisation, notifications (fonctionnel) |

## 5. Présentation de la modélisation
- **Contexte** : flux entre acteurs et plateforme (diagramme `04_MODELISATION/Diagramme_Contexte/diagramme_contexte.mmd`).
- **MCD** : entités principales (ORGANISATION, UTILISATEUR, EQUIPE, PROJET, TACHE, ACTIVITE, DOCUMENT, NOTIFICATION) + associations N,N via tables associatives (`EQUIPE_MEMBRE`, `PROJET_UTILISATEUR`, `TACHE_ASSIGNEE`). Diagramme : `04_MODELISATION/MCD/mcd_mermaid.mmd`.
- **MLD** : schéma relationnel avec PK/FK et contraintes d’unicité (voir `03_DOSSIER_TECHNIQUE/02_MLD.md`).
- **MPD** : PostgreSQL 18 (types, CHECK, FK, index), script `05_SQL/schema_postgresql.sql`.

**Choix important** : journal unifié `ACTIVITE` (inclut les commentaires via `type_activite='COMMENTAIRE'`) pour éviter la redondance ; document rattaché à **un seul** contexte (projet ou tâche) via contrainte XOR.

## 6. Contraintes principales (exemples)
- Intégrité référentielle sur toutes les relations.
- `avancement` entre 0 et 100, budgets ≥ 0, dates cohérentes (fin ≥ début).
- Email utilisateur unique ; statuts/priorités/rôles contrôlés par `CHECK`.
- Règles métiers complémentaires côté application (affectation cohérente avec participation projet, droits, archivage recommandé).

*(Détail : `03_DOSSIER_TECHNIQUE/03_DICTIONNAIRE_DONNEES.md` et section contraintes du dossier technique.)*

## 7. Écrans (maquettes)
Maquettes HTML fournies : connexion, tableau de bord, projets, détail projet, tâches, détail tâche, équipes, utilisateurs, documents, notifications (`06_INTERFACES/maquettes/`). Documentation associée : `06_INTERFACES/documentation_ecrans/documentation_ecrans.md`.

## 8. Extensions proposées
Kanban, rapports PDF, validation de projets, évaluation des membres, gestion des risques, apports IA (planification/prévision) — analysés dans `07_EXTENSIONS/Propositions_Amelioration.md`.

## 9. Conclusion
Cette conception fournit un socle cohérent (modèles + SQL + requêtes + maquettes) conforme au sujet, avec des points d’arbitrage documentés (gouvernance multi-org, commentaires/journal, rôles projet). La validation conjointe de l’équipe et de l’encadrant est recommandée avant tout développement backend.

---

*Limite : 10 pages maximum au format final (Word/PDF) — ce Markdown est la source à paginer.*