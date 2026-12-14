# AUDIT INITIAL — Conformité sujet officiel vs dossier préparatoire

**Date** : 2026-12-13  
**Sources** :
- **Source prioritaire** : `Seujet.docx` (sujet officiel professeur)
- **Base d’audit** : `Dossier_conception_plateforme_gestion_projets_M1_IA.docx` (proposition initiale)

## 1) Résumé exécutif
Le dossier préparatoire couvre une grande partie du périmètre fonctionnel et propose une modélisation (MCD/MLD/MPD PostgreSQL) structurée. Toutefois, plusieurs exigences du sujet ne sont pas explicitement satisfaites dans la proposition initiale (notamment : **diagramme de contexte** non formalisé en livrable graphique, **“quelques écrans par exe avec (Figma)”** non produits, **document de présentation ≤ 10 pages** non fourni, **format de nommage obligatoire** non respecté, **30 requêtes SQL** (10/10/10) non rédigées dans le dossier, et une **ambiguïté “Une application”** non traitée dans un rapport). Des risques de cohérence existent aussi (ex. `COMMENTAIRE` comme entité distincte vs “activités/commentaires” évoqués, lien `COMMENTAIRE ↔ TACHE` OK conceptuellement mais doublon possible avec `ACTIVITE` si mal cadré, contrainte “document lié à projet ou tâche” implicite mais à formaliser clairement dans le MPD final).

## 2) Tableau de conformité (exigences sujet)

| Exigence du professeur (Seujet.docx) | Présence dans le doc initial | État | Problème constaté | Correction proposée | Priorité |
|---|---|---|---|---|---|
| Contexte : institution publique + plusieurs ONG, plateforme collaborative sécurisée, historique actions | Oui (1.1, 1.2, 5.6, 6.x) | Partiel | “Sécurisée” évoquée mais pas détaillée (authN/authZ fine, visibilité docs) dans exigences traçables | Ajouter section exigences sécurité (auth, rôles, droits par projet/équipe/org) + contraintes CI/traçabilité | Haute |
| Gérer utilisateurs/équipes/projets/tâches/activités/commentaires/documents/avancement | Oui (entités + sections) | Conforme | `COMMENTAIRE` séparé de `ACTIVITE` : risque de double saisie/historique incohérent | Décider règle : commentaires = entrées d’`ACTIVITE` (type COMMENTAIRE) OU table dédiée conservée ; documenter et aligner MCD/MLD/MPD | Haute |
| Utilisateur : nom, prénom, email, téléphone, rôle (Admin, Chef projet, Membre), date inscription | Oui (table utilisateur) | Conforme | Sujet dit “rôle…” (global) ; doc ajoute aussi `role_projet` (OK mais à expliciter comme complément) | Conserver rôle global + rôle projet (PROJET_UTILISATEUR.role_projet) et le justifier | Moyenne |
| Utilisateurs créent ou rejoignent des équipes. Une équipe peut gérer plusieurs projets | Oui (RG04–RG08) | Conforme | Création “par qui ?” non précisé (souvent Admin/Chef autorisé) | Préciser acteur/autorisation dans use cases et règles | Moyenne |
| Projet : titre, description, budget, date début, date fin prévue, statut (4), priorité ; appartient à une seule équipe ; peut avoir plusieurs utilisateurs associés (chef(s), membres) | Oui (PROJET + PROJET_UTILISATEUR) | Conforme | “plusieurs chefs” possible ? `role_projet` permet CHEF_PROJET/MEMBRE, pas de contrainte explicite “au moins un chef” | Ajouter règle RG/CI (ex. au moins 1 CHEF_PROJET par projet) ou le documenter comme contrôle applicatif | Haute |
| Tâche : liée à un projet ; titre, desc, date début prévue, fin prévue, % avancement, statut (4), priorité (3) | Oui (TACHE) | Conforme | Aucun écart majeur | — | Basse |
| Tâche assignée à 0..n utilisateurs ou personne (backlog) | Oui (TACHE_ASSIGNEE 0,N) | Conforme | Contrôle “utilisateur assigné doit participer au projet” mentionné mais non formalisé (trigger/applicatif) | Formaliser en contrainte applicative obligatoire + test métier documenté | Haute |
| Activités : commentaire/action, date/heure, utilisateur, type (Commentaire, Mise à jour statut, Ajout document, Réassignation, etc.) | Oui (ACTIVITE.type_activite) | Partiel | `COMMENTAIRE` table séparée existe aussi (doublon conceptuel). Sujet liste “commentaire / action” dans activités | Harmoniser : soit tout dans ACTIVITE, soit COMMENTAIRE référence aussi ACTIVITE ; choisir 1 modèle cohérent | Haute |
| Documents : nom fichier, type, taille, date upload, utilisateur déposant, lié à un projet ou une tâche | Oui (DOCUMENT) | Conforme | “type” = `type_mime` (OK). Chemin stockage présent (bon). | Préciser politique (stockage disque/S3) en annexe architecture | Basse |
| Notifications (optionnel recommandé) : message, type, statut (Lu/Non lu), utilisateur concerné, date/heure | Oui (NOTIFICATION) | Conforme | Optionnel dans sujet mais inclus : acceptable si marqué “recommandé inclus” | Garder, marquer clairement “extension recommandée incluse” | Basse |
| Étude du besoin (analyse fonctionnelle) | Oui (section 1) | Partiel | Manque identifiants BF/RG formalisés dans doc initial ? (le doc liste BF01..BF10 et RG01..RG18 en texte) — présent mais à structurer en tableaux | Produire tableaux BF/RG numérotés + distinguo “exigence sujet” / “extension (ORGANISATION, etc.)” | Moyenne |
| MCD complet (avec cardinalités) | Présent en texte (2.x) | Non conforme (livrable) | Pas de diagramme graphique MCD exporté (image/SVG/PNG) ni source (Mermaid/PlantUML/Graphviz) dans le dossier initial | Produire MCD graphique + légende + fichiers sources + exports | Haute |
| MLD (tables, colonnes, clés) | Oui (section 3) | Conforme (texte) | Pas de diagramme relationnel graphique | Produire schéma relationnel (diagramme) | Moyenne |
| MPD (tables optimisées, types SQL suggérés) | Oui (section 4, script) | Conforme | Script présent ; à vérifier cohérence totale avec MCD/MLD finaux (ex. COMMENTAIRE) | Générer `sql/schema_postgresql.sql` final commenté + vérifier FKs/index | Haute |
| Dictionnaire des données | Oui (section 5) | Partiel | Format texte ; doit correspondre exactement au MPD final et couvrir toutes colonnes | Générer `documentation/04_DICTIONNAIRE_DES_DONNEES.md` complet, aligné MPD final | Haute |
| Contraintes d’intégrité | Oui (section 6) | Partiel | Bien listées ; manque identifiants CI formels dans certains cas et distinction SQL vs applicatif à renforcer | Documenter CI01..CIn + mécanisme + justification (table dédiée) | Moyenne |
| Scénarios utilisateurs (Use cases) | Oui (section 7) | Partiel | Liste UC01..UC15 + scénarios texte ; manque diagramme UML Use Case graphique et cohérence stricte des identifiants avec “tous les cas” | Produire diagramme UML (PlantUML/Mermaid) + tableau UC complet + vérifier unicité IDs | Haute |
| Propositions d’amélioration / extension | Mentionnée en conclusion feuille de route ? non explicitement listée comme section dédiée dans doc initial | Non conforme | Le doc initial n’a pas de section “Propositions d'amélioration du modèle” type sujet (Kanban, PDF, validation, évaluation, risques, IA) | Créer `07_EXTENSIONS/Propositions_Amelioration.md` couvrant les 6 points du sujet + analyse impact | Haute |
| 10 requêtes simples + 10 intermédiaires + 10 avancées (rédigées) | Non présent | Non conforme | Aucune requête SQL fournie dans le dossier initial | Générer `sql/30_requetes_sql.sql` + doc explicative (30 requêtes, noms colonnes exacts MPD final) | Haute |
| Quelques écrans (Figma/dessin/autre) | Non présent | Non conforme | Aucune maquette/fichier interface | Produire maquettes (HTML/CSS ou SVG) + `documentation_ecrans.md` (min 10 écrans demandés dans mission) | Haute |
| “Une application” (mention liste travaux page 2 sujet) | Non traité | Non conforme | Sujet p.1 dit “100% modélisation, pas d’implémentation”, p.2 liste “Une application” → ambiguïté | Documenter contradiction dans audit + produire cadrage (maquettes + parcours + archi indicative) sans backend fonctionnel complet | Haute |
| Livrables obligatoires (naming, format, 10 pages max, etc.) | Non respecté | Non conforme | Pas de doc “Presentation_Projet” format imposé, pas de naming `numero_equipe_nom_projet_titre`, pas de PDF/Word livrés | Préparer `02_PRESENTATION_PROJET/Presentation_Projet.docx` (et PDF si outil dispo) + respecter contrainte 10 pages ; naming à confirmer par l’équipe | Haute | 

## 3) Incohérences / risques détectés (dossier préparatoire)
- **Double modélisation “commentaire”** : table `COMMENTAIRE` + `ACTIVITE` (type COMMENTAIRE). Risque d’incohérence fonctionnelle et redondance. À trancher et aligner partout (MCD→MPD, scénarios, requêtes).
- **Rôle projet** : `PROJET_UTILISATEUR.role_projet` (CHEF_PROJET/MEMBRE) vs “chef(s)” possibles. À préciser (0..n chefs autorisés ? contrainte “au moins 1 chef”).
- **Affectation tâche ↔ projet** : contrainte “utilisateur affecté à une tâche doit participer au projet” non implémentée en SQL (nécessite trigger ou contrôle applicatif) — doit être documentée comme CI applicative.
- **Document XOR** : contrainte `CHECK (id_projet IS NOT NULL AND id_tache IS NULL) OR ...` présente (bon). À garder et vérifier noms/typages finaux.
- **`ON DELETE`** : choix RESTRICT/CASCADE à valider selon politique d’archivage (le doc le mentionne partiellement).
- **Notifications** : incluses alors que “optionnel mais recommandé” dans sujet — OK si clairement labelisées.
- **Extension `ORGANISATION`** : introduite dans le doc (pertinente pour contexte institution/ONG) mais doit être présentée comme **extension justifiée** par rapport au strict sujet (sujet mentionne “équipes et utilisateurs”, “plusieurs ONG” au contexte global). À cadrer clairement.

## 4) Décisions à arbitrer (à consigner)
1. Modèle des commentaires : **(A)** tout dans `ACTIVITE` (+ table `COMMENTAIRE` supprimée) ou **(B)** garder `COMMENTAIRE` et journaliser aussi en `ACTIVITE` (redondance contrôlée). Recommandation : **A** pour simplicité et traçabilité unique, mais à valider.
2. Nombre de chefs de projet par projet : autoriser **0..n** chefs ? Recommandation : **>=1 chef** (règle métier à ajouter).
3. Visibilité des documents (par org/équipe/projet) : règles d’accès à préciser (contrôle applicatif).
4. Archivage vs suppression (projets/tâches/documents) : privilégier archivage (champ `actif/archived_at`) — proposition à valider.
5. Ambiguïté “application” : produire **maquettes + cadrage fonctionnel/archi indicative** (pas de backend complet) — à confirmer avec encadrant si exigence réelle.

## 5) Plan de corrections (priorisé)
- **P0 (bloquant remise)** : produire diagrammes graphiques (contexte, MCD, MLD, UML), 30 requêtes SQL, maquettes écrans, doc présentation ≤10p, dictionnaire aligné MPD final, audit final.
- **P1** : harmoniser COMMENTAIRE/ACTIVITE, formaliser CI applicatives, renforcer traçabilité décisions.
- **P2** : enrichir propositions d’extensions (section dédiée complète). 

## 6) Conclusion audit initial
Le dossier préparatoire est une base solide, mais incomplet par rapport aux livrables exigés et à quelques points de rigueur (diagrammes, requêtes, maquettes, doc présentation, gestion de l’ambiguïté “application”). La suite du travail doit produire les livrables manquants et figer un modèle cohérent (MCD→MLD→MPD→SQL→requêtes).