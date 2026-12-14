# 4. Contraintes d’intégrité et règles métier (détail)

## Identifiants (exemples)
- **CI-01 (Entité)** : PK sur toutes les tables (IDENTITY/BIGINT) — obligatoire, unique, non nul.
- **CI-02 (Référentielle)** : toutes les FK du schéma `schema_postgresql.sql` (RESTRICT/CASCADE choisis selon dépendance).
- **CI-03 (Domaine)** : CHECK sur rôles, statuts, priorités, bornes numériques (avancement 0–100, budget ≥ 0, tailles > 0).
- **CI-04 (Temporelle)** : `date_fin_prevue >= date_debut` (projet, tâche).
- **CI-05 (Document XOR)** : un document lié à projet OU tâche uniquement.
- **CI-06 (Unicité métier)** : email utilisateur unique ; couple (id_equipe,id_utilisateur), (id_projet,id_utilisateur), (id_tache,id_utilisateur) uniques via PK.

## Contrôles applicatifs (non tous exprimables en SQL simple)
- Utilisateur assigné à une tâche doit être associé au projet (ou membre autorisé selon règles) — à vérifier en transaction/app.
- Au moins un chef de projet par projet (recommandé RG19) — contrôle app ou trigger.
- Droits par rôle et par appartenance (équipe/org) — app.
- Projet TERMINE : bloquer nouvelles tâches sauf autorisation — app.
- Utilisateur `actif=false` : interdit connexion — app.

## Historique / conservation
- Journal via `ACTIVITE` (et événements métier). Recommandation : archivage logique (champ futur) plutôt que suppression physique des projets/tâches critiques.

## Sécurité (exigences)
- Mots de passe stockés uniquement en hash (jamais en clair).
- Principe du moindre privilège sur les comptes DB (à configurer côté FreeDB/ops).
