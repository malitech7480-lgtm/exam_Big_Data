# Diagramme UML des cas d’utilisation (description)

## Acteurs
- Administrateur
- Chef de projet
- Membre
- Visiteur (non connecté) — pour l'inscription
- Système (acteur secondaire)

## Cas d’utilisation (UC01–UC15)

| ID | Cas d'utilisation | Acteur principal | Objectif |
|---|---|---|---|
| UC01 | S'authentifier | Tous | Accéder à la plateforme avec un compte actif |
| UC02 | Gérer organisations | Admin | Créer/modifier/supprimer une organisation |
| UC03 | Gérer utilisateurs | Admin | Créer, modifier rôle, activer/désactiver, réinitialiser mot de passe |
| UC04 | Gérer équipes | Admin/Chef autorisé | Créer/modifier équipes et rattachement organisation |
| UC05 | Gérer membres d'équipe | Responsable autorisé | Ajouter/retirer des membres |
| UC06 | Créer/gérer projets | Chef de projet | CRUD projet (budget, dates, statut, priorité) |
| UC07 | Associer utilisateurs à un projet | Chef de projet | Définir les participants et rôles projet |
| UC08 | Créer/gérer tâches | Chef de projet | CRUD tâche rattachée à un projet |
| UC09 | Affecter tâches | Chef de projet | Assigner 0..n utilisateurs à une tâche |
| UC10 | Mettre à jour avancement/statut | Membre affecté / Chef | Mettre à jour l'état d'avancement |
| UC11 | Ajouter activité/commentaire | Membre/Chef | Journaliser une action ou un commentaire |
| UC12 | Consulter historique | Utilisateur autorisé | Voir l'historique des activités d'une tâche |
| UC13 | Gérer les documents | Utilisateur autorisé | Déposer, consulter, télécharger, supprimer (selon droits) |
| UC14 | Recevoir/consulter notifications | Utilisateur concerné | Consulter, marquer lu, supprimer les notifications lues |
| UC15 | S'inscrire / gérer son compte | Visiteur / Utilisateur | Créer un compte (inscription) et gérer son mot de passe |

## Détails UC13–UC15

### UC13 – Gérer les documents
- **Acteur principal** : Utilisateur autorisé (membre du périmètre projet/tâche)
- **Objectif** : Attacher un document à un projet ou une tâche et le consulter.
- **Préconditions** : utilisateur connecté ; projet ou tâche accessible.
- **Scénario nominal** : 1) Ouvrir la page Documents. 2) Sélectionner un fichier et la cible (projet ou tâche). 3) Téléverser. 4) Le système contrôle type/taille/cible, stocke le fichier en base (`document_blob`) et enregistre les métadonnées. 5) Les utilisateurs autorisés peuvent télécharger ou supprimer selon les droits.
- **Alternatifs** : fichier trop volumineux/type non autorisé → refus ; cible hors périmètre → refus.
- **Postconditions** : document persisté en base, traçable (déposant, date).

### UC14 – Recevoir/consulter notifications
- **Acteur principal** : Utilisateur concerné
- **Objectif** : Être informé des événements (nouvelle tâche, changement de statut, commentaire, document).
- **Préconditions** : utilisateur connecté.
- **Scénario nominal** : 1) Un événement métier crée une notification (message, type, NON_LU). 2) L'utilisateur ouvre Notifications. 3) Il consulte, marque comme lu ou supprime les notifications lues.
- **Alternatifs** : aucune notification → liste vide.
- **Postconditions** : statut de lecture mis à jour.

### UC15 – S'inscrire / gérer son compte
- **Acteur principal** : Visiteur (inscription) ; Utilisateur connecté (mot de passe)
- **Objectif** : Créer un compte de façon autonome et gérer son accès.
- **Préconditions** : inscription : email non déjà utilisé ; gestion mot de passe : utilisateur connecté.
- **Scénario nominal (inscription)** : 1) Ouvrir la page de connexion. 2) Renseigner nom, prénom, email, mot de passe (robuste) et confirmation. 3) Le système valide les champs, vérifie l'unicité email, hash le mot de passe et crée le compte avec rôle MEMBRE (actif). 4) Message de confirmation ; l'utilisateur peut se connecter.
- **Scénario nominal (mot de passe)** : 1) Ouvrir « Changer mot de passe ». 2) Saisir ancien et nouveau mot de passe. 3) Le système vérifie et met à jour le hash.
- **Alternatifs** : email déjà utilisé / mot de passe faible / confirmation incorrecte → refus ; compte désactivé → connexion refusée.
- **Postconditions** : compte créé en base (inscription) ou mot de passe mis à jour ; aucune élévation de privilège (rôle MEMBRE par défaut).
