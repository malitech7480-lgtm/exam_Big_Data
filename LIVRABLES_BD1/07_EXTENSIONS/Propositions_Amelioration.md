# 7. PROPOSITIONS D’AMÉLIORATION ET EXTENSIONS

## 1) Kanban digital
- **Description** : tableau Kanban (colonnes A_FAIRE, EN_COURS, BLOQUE, TERMINE) avec glisser-déposer.
- **Utilité** : visualisation agile du flux de travail, suivi rapide.
- **Acteurs** : Chef de projet, Membre.
- **Données supplémentaires** : ordre/position de carte (ex. `ordre_kanban INT` sur TACHE), éventuellement swimlanes.
- **Impact modèle** : ajout champ optionnel sur TACHE; pas de nouvelle table obligatoire.
- **Difficulté** : moyenne (UI + API + règles de transition).
- **Intérêt** : élevé pour l’adoption terrain.

## 2) Rapport PDF automatique
- **Description** : génération de rapports (projet, avancement, tâches en retard) en PDF.
- **Utilité** : reporting institutionnel/ONG, archives.
- **Acteurs** : Chef de projet, Administrateur.
- **Données supplémentaires** : éventuellement table `RAPPORT_GENERE` (métadonnées, fichier) ou réutiliser DOCUMENT.
- **Impact modèle** : faible (réutilisation DOCUMENT possible).
- **Difficulté** : moyenne (templating + génération).
- **Intérêt** : élevé.

## 3) Système de validation des projets
- **Description** : workflow de validation (soumis → validé/rejeté) par acteur habilité.
- **Utilité** : gouvernance et conformité institutionnelle.
- **Acteurs** : Administrateur, Chef de projet.
- **Données supplémentaires** : statut workflow, table `VALIDATION_PROJET` (id, projet, validateur, décision, commentaire, date).
- **Impact modèle** : moyen (nouvelle table + statuts).
- **Difficulté** : moyenne.
- **Intérêt** : élevé dans contexte public.

## 4) Évaluation des membres
- **Description** : grille d’évaluation (performance, contribution) liée aux projets/tâches.
- **Utilité** : pilotage RH/projets.
- **Acteurs** : Chef de projet, Administrateur.
- **Données supplémentaires** : table `EVALUATION` (évaluateur, évalué, projet/période, note, commentaire).
- **Impact modèle** : moyen.
- **Difficulté** : moyenne à élevée (critères, équité).
- **Intérêt** : moyen (selon politique organisationnelle).

## 5) Gestion des risques
- **Description** : registre des risques par projet (probabilité, impact, mitigation).
- **Utilité** : anticipation des dérives.
- **Acteurs** : Chef de projet.
- **Données supplémentaires** : table `RISQUE` (projet, libellé, niveau, statut, responsable, dates).
- **Impact modèle** : moyen.
- **Difficulté** : moyenne.
- **Intérêt** : élevé pour projets structurants.

## 6) Intégration IA (suggestion planning, prévision retards)
- **Description** : suggestions d’échéances/affectations et détection de risques de retard à partir de l’historique.
- **Utilité** : aide à la décision.
- **Acteurs** : Chef de projet (consultation), Système.
- **Données supplémentaires** : logs enrichis, features dérivées; éventuellement table `PREDICTION` (type, cible, score, date, explication).
- **Impact modèle** : moyen à élevé selon approche.
- **Difficulté** : élevée (données, modèle, MLOps).
- **Intérêt** : fort comme valeur ajoutée, après stabilisation du socle.

> **Séparation** : ces extensions ne font pas partie du socle obligatoire du sujet sauf mention contraire ; elles doivent être priorisées après validation du modèle de base.
