-- ============================================================
-- 30 REQUÊTES SQL — FASO-BARA (Groupe 8, DIT Master 1 IA, BD1 2026)
-- SGBD: MySQL 8+ (compatible schéma LIVRABLES_BD1/06_SQL/schema_mysql.sql)
-- Toutes les requêtes sont en LECTURE SEULE (SELECT).
-- ============================================================

-- =========================
-- 10 REQUÊTES SIMPLES
-- =========================

-- S01. Lister tous les projets
-- Objectif: afficher les projets avec statut/priorité/échéance.
SELECT id_projet, titre, statut, priorite, date_debut, date_fin_prevue
FROM projet
ORDER BY date_debut DESC;

-- S02. Lister les utilisateurs actifs
-- Objectif: obtenir les comptes utilisables.
SELECT id_utilisateur, nom, prenom, email, role
FROM utilisateur
WHERE actif = 1
ORDER BY nom, prenom;

-- S03. Lister les tâches d'un projet
-- Objectif: visualiser les tâches du projet 1.
SELECT id_tache, titre, statut, priorite, avancement, date_fin_prevue
FROM tache
WHERE id_projet = 1
ORDER BY date_fin_prevue;

-- S04. Lister les équipes et leur organisation
-- Objectif: rattachement équipe -> organisation.
SELECT e.id_equipe, e.nom_equipe, o.nom AS organisation
FROM equipe e
JOIN organisation o ON o.id_organisation = e.id_organisation
ORDER BY o.nom, e.nom_equipe;

-- S05. Afficher les activités d'une tâche
-- Objectif: journal d'une tâche.
SELECT a.id_activite, a.type_activite, a.description, a.date_heure, u.prenom, u.nom
FROM activite a
JOIN utilisateur u ON u.id_utilisateur = a.id_utilisateur
WHERE a.id_tache = 1
ORDER BY a.date_heure DESC;

-- S06. Lister les notifications non lues d'un utilisateur
-- Objectif: notifications à traiter.
SELECT id_notification, message, type_notification, date_creation
FROM notification
WHERE id_utilisateur = 2 AND statut_lecture = 'NON_LU'
ORDER BY date_creation DESC;

-- S07. Lister les documents d'un projet
-- Objectif: documents rattachés au projet.
SELECT id_document, nom_fichier, type_mime, taille_octets, date_upload
FROM document
WHERE id_projet = 1
ORDER BY date_upload DESC;

-- S08. Lister les membres d'une équipe
-- Objectif: composition d'équipe.
SELECT u.id_utilisateur, u.prenom, u.nom, u.email, em.date_adhesion
FROM equipe_membre em
JOIN utilisateur u ON u.id_utilisateur = em.id_utilisateur
WHERE em.id_equipe = 1
ORDER BY u.nom, u.prenom;

-- S09. Lister les organisations ONG
-- Objectif: filtrer par type d'organisation.
SELECT id_organisation, nom, email, telephone
FROM organisation
WHERE type_organisation = 'ONG'
ORDER BY nom;

-- S10. Lister les tâches assignées à un utilisateur
-- Objectif: charge personnelle.
SELECT t.id_tache, t.titre, t.statut, t.priorite, p.titre AS projet
FROM tache_assignee ta
JOIN tache t ON t.id_tache = ta.id_tache
JOIN projet p ON p.id_projet = t.id_projet
WHERE ta.id_utilisateur = 3
ORDER BY t.date_fin_prevue;

-- =========================
-- 10 REQUÊTES INTERMÉDIAIRES
-- =========================

-- I01. Nombre de projets par statut
-- Objectif: répartition des projets.
SELECT statut, COUNT(*) AS nb_projets
FROM projet
GROUP BY statut
ORDER BY nb_projets DESC;

-- I02. Nombre de tâches par statut
-- Objectif: état global des tâches.
SELECT statut, COUNT(*) AS nb_taches
FROM tache
GROUP BY statut
ORDER BY nb_taches DESC;

-- I03. Nombre de tâches par priorité
-- Objectif: répartition des priorités.
SELECT priorite, COUNT(*) AS nb_taches
FROM tache
GROUP BY priorite
ORDER BY CASE priorite WHEN 'HAUTE' THEN 1 WHEN 'MOYENNE' THEN 2 ELSE 3 END;

-- I04. Nombre de tâches assignées par utilisateur
-- Objectif: charge par membre.
SELECT u.id_utilisateur, u.prenom, u.nom, COUNT(ta.id_tache) AS nb_taches_assignees
FROM utilisateur u
LEFT JOIN tache_assignee ta ON ta.id_utilisateur = u.id_utilisateur
GROUP BY u.id_utilisateur, u.prenom, u.nom
ORDER BY nb_taches_assignees DESC;

-- I05. Nombre de projets par organisation
-- Objectif: activité par organisation.
SELECT o.nom AS organisation, COUNT(p.id_projet) AS nb_projets
FROM organisation o
JOIN equipe e ON e.id_organisation = o.id_organisation
LEFT JOIN projet p ON p.id_equipe = e.id_equipe
GROUP BY o.id_organisation, o.nom
ORDER BY nb_projets DESC;

-- I06. Notifications non lues par utilisateur
-- Objectif: identifier les utilisateurs en attente.
SELECT u.id_utilisateur, u.prenom, u.nom,
       COUNT(n.id_notification) AS nb_non_lues
FROM utilisateur u
LEFT JOIN notification n ON n.id_utilisateur = u.id_utilisateur AND n.statut_lecture = 'NON_LU'
GROUP BY u.id_utilisateur, u.prenom, u.nom
ORDER BY nb_non_lues DESC;

-- I07. Nombre de documents par projet
-- Objectif: volumétrie documentaire.
SELECT p.id_projet, p.titre, COUNT(d.id_document) AS nb_documents
FROM projet p
LEFT JOIN document d ON d.id_projet = p.id_projet
GROUP BY p.id_projet, p.titre
ORDER BY nb_documents DESC;

-- I08. Avancement moyen des tâches par projet
-- Objectif: progression par projet.
SELECT p.id_projet, p.titre, ROUND(AVG(t.avancement), 2) AS avancement_moyen
FROM projet p
LEFT JOIN tache t ON t.id_projet = p.id_projet
GROUP BY p.id_projet, p.titre
ORDER BY avancement_moyen DESC;

-- I09. Nombre d'activités par type
-- Objectif: typologie des actions.
SELECT type_activite, COUNT(*) AS nb_activites
FROM activite
GROUP BY type_activite
ORDER BY nb_activites DESC;

-- I10. Nombre de membres par équipe
-- Objectif: taille des équipes.
SELECT e.id_equipe, e.nom_equipe, COUNT(em.id_utilisateur) AS nb_membres
FROM equipe e
LEFT JOIN equipe_membre em ON em.id_equipe = e.id_equipe
GROUP BY e.id_equipe, e.nom_equipe
ORDER BY nb_membres DESC;

-- =========================
-- 10 REQUÊTES AVANCÉES
-- =========================

-- A01. Projets en retard (non terminés, échéance dépassée)
-- Objectif: projets à risque calendrier.
SELECT id_projet, titre, date_fin_prevue, statut
FROM projet
WHERE statut <> 'TERMINE' AND date_fin_prevue < CURDATE()
ORDER BY date_fin_prevue;

-- A02. Tâches en retard non terminées
-- Objectif: tâches critiques.
SELECT t.id_tache, t.titre, t.date_fin_prevue, t.statut, p.titre AS projet
FROM tache t
JOIN projet p ON p.id_projet = t.id_projet
WHERE t.statut <> 'TERMINE' AND t.date_fin_prevue < CURDATE()
ORDER BY t.date_fin_prevue;

-- A03. Top 5 utilisateurs les plus actifs (activités)
-- Objectif: acteurs les plus impliqués.
SELECT u.id_utilisateur, u.prenom, u.nom, COUNT(a.id_activite) AS nb_actions
FROM utilisateur u
JOIN activite a ON a.id_utilisateur = u.id_utilisateur
GROUP BY u.id_utilisateur, u.prenom, u.nom
ORDER BY nb_actions DESC
LIMIT 5;

-- A04. Projets sans tâche
-- Objectif: projets non planifiés.
SELECT p.id_projet, p.titre
FROM projet p
LEFT JOIN tache t ON t.id_projet = p.id_projet
WHERE t.id_tache IS NULL;

-- A05. Tâches sans affectation (backlog)
-- Objectif: tâches à assigner.
SELECT t.id_tache, t.titre, p.titre AS projet
FROM tache t
JOIN projet p ON p.id_projet = t.id_projet
LEFT JOIN tache_assignee ta ON ta.id_tache = t.id_tache
WHERE ta.id_utilisateur IS NULL
ORDER BY p.titre, t.titre;

-- A06. Taux d'avancement d'un projet (moyenne tâches)
-- Objectif: indicateur de progression.
SELECT p.id_projet, p.titre,
       ROUND(AVG(t.avancement), 2) AS taux_avancement,
       COUNT(t.id_tache) AS nb_taches
FROM projet p
LEFT JOIN tache t ON t.id_projet = p.id_projet
GROUP BY p.id_projet, p.titre
ORDER BY taux_avancement DESC;

-- A07. Utilisateurs affectés à des tâches de projets hors de leur équipe
-- Objectif: contrôle de cohérence organisationnelle.
SELECT DISTINCT u.id_utilisateur, u.prenom, u.nom, t.id_tache, p.id_projet
FROM tache_assignee ta
JOIN utilisateur u ON u.id_utilisateur = ta.id_utilisateur
JOIN tache t ON t.id_tache = ta.id_tache
JOIN projet p ON p.id_projet = t.id_projet
LEFT JOIN equipe_membre em ON em.id_utilisateur = u.id_utilisateur
LEFT JOIN equipe e ON e.id_equipe = em.id_equipe AND e.id_equipe = p.id_equipe
WHERE e.id_equipe IS NULL;

-- A08. Projets avec le plus de tâches bloquées
-- Objectif: projets à débloquer.
SELECT p.id_projet, p.titre, COUNT(t.id_tache) AS nb_bloquees
FROM projet p
JOIN tache t ON t.id_projet = p.id_projet
WHERE t.statut = 'BLOQUE'
GROUP BY p.id_projet, p.titre
ORDER BY nb_bloquees DESC;

-- A09. Historique des activités d'un projet (via tâches)
-- Objectif: traçabilité projet.
SELECT p.titre AS projet, t.titre AS tache, a.type_activite, a.description, a.date_heure,
       u.prenom, u.nom
FROM projet p
JOIN tache t ON t.id_projet = p.id_projet
JOIN activite a ON a.id_tache = t.id_tache
JOIN utilisateur u ON u.id_utilisateur = a.id_utilisateur
WHERE p.id_projet = 1
ORDER BY a.date_heure DESC;

-- A10. Synthèse de performance par équipe
-- Objectif: vue de pilotage équipe.
SELECT e.id_equipe, e.nom_equipe,
       COUNT(DISTINCT p.id_projet) AS nb_projets,
       COUNT(DISTINCT t.id_tache) AS nb_taches,
       ROUND(AVG(t.avancement), 2) AS avancement_moyen
FROM equipe e
LEFT JOIN projet p ON p.id_equipe = e.id_equipe
LEFT JOIN tache t ON t.id_projet = p.id_projet
GROUP BY e.id_equipe, e.nom_equipe
ORDER BY avancement_moyen DESC;
