# Documentation des maquettes (écrans)

> Les maquettes sont fournies en HTML/CSS statiques (dans `../maquettes/`) comme livrable visuel exploitable (équivalent “écrans”). Aucune création Figma n’est prétendue.

## Écrans prévus (minimum demandé)
1. **Connexion** (`01_connexion.html`) — saisie email/mot de passe, message d’erreur, lien mot de passe oublié (maquette).
2. **Tableau de bord** (`02_dashboard.html`) — indicateurs (projets, tâches, alertes), liste synthétique.
3. **Liste des projets** (`03_projets_liste.html`) — table/liste, filtres, bouton créer (selon rôle).
4. **Détail d’un projet** (`04_projet_detail.html`) — infos projet, équipe, participants, tâches liées.
5. **Gestion des tâches** (`05_taches.html`) — liste/board simplifié, statuts, priorité.
6. **Détail d’une tâche** (`06_tache_detail.html`) — description, avancement, affectés, activités/commentaires, documents.
7. **Gestion des équipes** (`07_equipes.html`) — liste équipes, membres.
8. **Gestion des utilisateurs** (`08_utilisateurs.html`) — liste utilisateurs (admin), rôles, statut actif.
9. **Documents** (`09_documents.html`) — liste documents (projet/tâche), métadonnées.
10. **Notifications** (`10_notifications.html`) — liste, lu/non lu.

## Cohérence
- Rôles affichés : ADMIN, CHEF_PROJET, MEMBRE (masquage d’actions non autorisées à implémenter côté app).
- Entités couvertes : Organisation/Équipe/Projet/Tâche/Activité/Document/Notification conformément au modèle.
