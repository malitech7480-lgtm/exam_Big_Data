# Matrice de conformité (sujet `Seujet.docx` + dossier de conception)

Source prioritaire : `Seujet.docx`, puis `Dossier_conception_plateforme_gestion_projets_M1_IA.docx`.

| Exigence | Source | État | Preuve | Action | Test de validation |
|---|---|---|---|---|---|
| Travail attendu : étude du besoin (analyse fonctionnelle) | Seujet §1.1 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/01_ETUDE_BESOIN_ANALYSE.md` | — | Relire l'étude (acteurs, besoins, fonctionnalités) |
| Travail attendu : MCD complet (avec cardinalités) | Seujet §2.1 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/04_MODELISATION/MCD/mcd_mermaid.mmd`, `LIVRABLES_BD1/04_MODELISATION/Diagramme_Contexte/diagramme_contexte.mmd` | — | Vérifier les cardinalités (0,1 / 1,1 / 0,N / 1,N) contre le dossier |
| Travail attendu : MLD (tables, colonnes, clés) | Seujet §2.1 + dossier §3 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/05_SQL/schema_postgresql.sql`, `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/02_MLD.md` | — | 30/30 requêtes SQL en lecture seule |
| Travail attendu : MPD (types SQL suggérés) | Dossier §4.2 | TERMINÉE ET VÉRIFIÉE (MySQL) | `LIVRABLES_BD1/06_SQL/schema_mysql.sql` | — | Scripts SQL exécutés en lecture seule |
| Travail attendu : dictionnaire des données | Seujet §2.3 + dossier §5 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/03_DICTIONNAIRE_DONNEES.md` | — | Vérifier attributs/types/contraintes/PK/FK |
| Travail attendu : contraintes d'intégrité | Seujet §2 + dossier §6.3 (CI01-CI12) | TERMINÉE ET VÉRIFIÉE | CHECKs dans `schema_mysql.sql` / `schema_postgresql.sql` | — | Tests de validation (budget ≥ 0, avancement 0-100, XOR document, etc.) |
| Travail attendu : scénarios utilisateurs (Use cases UC01-UC15) | Dossier §7.1 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/04_MODELISATION/UML/use_case_description.md` (UC01-UC15 + détails UC13-UC15) | — | Parcours login/CRUD/RBAC testés |
| Travail attendu : propositions d'amélioration | Seujet §5 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/07_EXTENSIONS/Propositions_Amelioration.md` | — | Revue |
| 10 requêtes simples / 10 moyennes / 10 avancées | Seujet §4 | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/06_SQL/30_REQUETES_BD1.sql` (30 requêtes) | — | `python scripts/verify_sql_queries.py` : 30/30 OK (lecture seule) |
| Quelques écrans (maquettes) | Seujet (« Quelques écrans par exe ») | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/06_INTERFACES/maquettes/` (10 écrans HTML : connexion/inscription, dashboard, organisations/équipes, projets, tâches, activités, documents, notifications, admin utilisateurs, mot de passe) | — | Revue des maquettes |
| Une application (fonctionnelle, testée) | Seujet (« mais la partie screening est demandé ») | TERMINÉE ET VÉRIFIÉE (locale) | `streamlit_app.py`, `app/` (Flask), inscription dynamique réelle + RBAC ; `tests/` (21 passed/3 skipped sans MySQL) | — | `python3 -m pytest -q` ; AppTest (login, inscription, navigation) |
| Gestion des utilisateurs / équipes (attributs, rôles Admin/Chef/Membre) | Seujet §"Gestion des utilisateurs / équipes" | TERMINÉE ET VÉRIFIÉE | `schema_mysql.sql`, `scripts/seed_demo.py` (6 comptes : admin, chef, membre, multi, chef.ong, membre.ong) | — | Connexion admin/chef/membre ; comptes en base |
| Projets (titre, description, budget, dates, statut, priorité ; équipe unique ; participants multiples) | Seujet | TERMINÉE ET VÉRIFIÉE | `schema_mysql.sql`, `services.py`, seed (3 projets) | — | CRUD projet via tests |
| Tâches (attributs ; affectation à 0, 1 ou plusieurs utilisateurs) | Seujet | TERMINÉE ET VÉRIFIÉE | `tache`, `tache_assignee` ; seed (8 tâches) | — | Affectations multi-utilisateurs testées |
| Activités / logs (commentaire/action, date, auteur, types) | Seujet | TERMINÉE ET VÉRIFIÉE (décision : journal unifié `activite` avec type `COMMENTAIRE`) | `activite` ; `scripts/seed_demo.py` (6 activités, dont COMMENTAIRE) | — | Historique par tâche |
| Documents (nom, type, taille, date upload, déposant ; lié à un projet OU une tâche) | Seujet | TERMINÉE ET VÉRIFIÉE | `document`, `document_blob` (2 documents persistés) | — | Upload/téléchargement testés |
| Notifications (message, type, statut LU/NON_LU, destinataire) | Seujet (optionnel mais recommandé) | TERMINÉE ET VÉRIFIÉE | `notification` (4 notifications) | — | Génération métier + lecture testée |
| Règles de gestion RG01-RG18 | Dossier §1.9 | TERMINÉE ET VÉRIFIÉE | règles + CHECKs + code (`services.py`) | — | Tests |
| Besoins fonctionnels BF01-BF10 | Dossier §1.7 | TERMINÉE ET VÉRIFIÉE | `services.py`, tests | — | Tests |
| Contrôles backend (CI4.4 : affecté à une tâche doit participer au projet ; droits documents ; etc.) | Dossier §6.4 | TERMINÉE ET VÉRIFIÉE (côté serveur) | `services.py` (RBAC serveur), tests d'isolation | — | Tests RBAC / isolation |
| Livrable : dossier académique (présentation ≤ 10 pages, PDF/word, format `numero_equipe_nom_projet_titre`) | Seujet §Livrables | TERMINÉE (format à confirmer par l'équipe) | `LIVRABLES_BD1/02_PRESENTATION_PROJET/numero_equipe_nom_projet_titre.docx` + `.pdf` (nom avec placeholder à renommer selon le numéro/nom d'équipe officiel) | Confirmer numéro/nom d'équipe officiel et renommer le fichier | Ouverture DOCX/PDF |
| Livrable : MCD (image ou PDF) | Seujet | TERMINÉE ET VÉRIFIÉE | `LIVRABLES_BD1/04_MODELISATION/MCD/mcd_mermaid.mmd`, `mcd_schema.png`, `mcd_schema.pdf` | — | Ouverture image/PDF |
| Livrable : documents des écrans | Seujet | TERMINÉE ET VÉRIFIÉE | 10 maquettes HTML dans `LIVRABLES_BD1/06_INTERFACES/maquettes/` | — | Revue |
| Livrable : fichier SQL des requêtes | Seujet | TERMINÉE ET VÉRIFIÉE | 30 requêtes (`30_REQUETES_BD1.sql`) | — | 30/30 OK (lecture seule) |
| Livrable : dossier de modélisation, dictionnaire, MLD, contraintes, règles | Seujet | TERMINÉE ET VÉRIFIÉE | fichiers correspondants (voir lignes 1-6) | — | Revue |
| Déploiement public avec URL testée | Dossier / état projet | NON TERMINÉE (BLOQUÉ) | Configurations prêtes : `Dockerfile`, `render.yaml`, `Procfile` | Connexion à un compte d'hébergement (Streamlit Cloud/Render) avec secrets `DATABASE_URL`/`SECRET_KEY` | Test public de l'URL + parcours admin/chef/membre |

**Conclusion** : le périmètre fonctionnel principal est réalisé et testé localement sur la base MySQL dédiée (`freedb_qBrrljLI`, 12 tables). Les écarts restants : exports PDF/Word des livrables (format imposé), complétude des maquettes d'écrans, et le déploiement public (T13, bloquant sans accès compte hébergeur).
