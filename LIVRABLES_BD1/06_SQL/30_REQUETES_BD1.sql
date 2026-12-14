-- ============================================================
-- 30 requêtes SQL (MySQL 8 / PostgreSQL) — Plateforme gestion projets
-- Compatibles avec les schémas fournis ; requêtes en lecture seule.
-- ============================================================

-- =========================
-- 10 REQUÊTES SIMPLES
-- =========================

-- S01 — Lister tous les projets
SELECT id_projet, titre, statut, priorite, date_debut, date_fin_prevue
FROM projet
ORDER BY date_debut DESC;

-- S02 — Afficher tous les utilisateurs actifs
SELECT id_utilisateur, nom, prenom, email, role
FROM utilisateur
WHERE actif = TRUE
ORDER BY nom, prenom;

-- S03 — Lister les tâches d’un projet donné (ex. id_projet = 1)
SELECT id_tache, titre, statut, priorite, avancement, date_fin_prevue
FROM tache
WHERE id_projet = 1
ORDER BY date_fin_prevue;

-- S04 — Lister toutes les équipes
SELECT e.id_equipe, e.nom_equipe, o.nom AS organisation
FROM equipe e
JOIN organisation o ON o.id_organisation = e.id_organisation
ORDER BY e.nom_equipe;

-- S05 — Afficher les activités (journal) d’une tâche (ex. id_tache = 1)
SELECT a.id_activite, a.type_activite, a.description, a.date_heure, u.nom, u.prenom
FROM activite a
JOIN utilisateur u ON u.id_utilisateur = a.id_utilisateur
WHERE a.id_tache = 1
ORDER BY a.date_heure DESC;

-- S06 — Lister les notifications non lues d’un utilisateur (ex. id_utilisateur = 2)
SELECT id_notification, message, type_notification, date_creation
FROM notification
WHERE id_utilisateur = 2 AND statut_lecture = 'NON_LU'
ORDER BY date_creation DESC;

-- S07 — Lister les documents d’un projet (ex. id_projet = 1)
SELECT id_document, nom_fichier, type_mime, taille_octets, date_upload
FROM document
WHERE id_projet = 1
ORDER BY date_upload DESC;

-- S08 — Lister les membres d’une équipe (ex. id_equipe = 1)
SELECT u.id_utilisateur, u.nom, u.prenom, em.date_adhesion
FROM equipe_membre em
JOIN utilisateur u ON u.id_utilisateur = em.id_utilisateur
WHERE em.id_equipe = 1
ORDER BY u.nom;

-- S09 — Lister les organisations de type ONG
SELECT id_organisation, nom, email, telephone
FROM organisation
WHERE type_organisation = 'ONG'
ORDER BY nom;

-- S10 — Lister les tâches assignées à un utilisateur (ex. id_utilisateur = 3)
SELECT t.id_tache, t.titre, t.statut, p.titre AS projet
FROM tache_assignee ta
JOIN tache t ON t.id_tache = ta.id_tache
JOIN projet p ON p.id_projet = t.id_projet
WHERE ta.id_utilisateur = 3
ORDER BY t.date_fin_prevue;

-- =========================
-- 10 REQUÊTES INTERMÉDIAIRES
-- =========================

-- I01 — Nombre de projets par statut
SELECT statut, COUNT(*) AS nb_projets
FROM projet
GROUP BY statut
ORDER BY nb_projets DESC;

-- I02 — Nombre de tâches par statut
SELECT statut, COUNT(*) AS nb_taches
FROM tache
GROUP BY statut
ORDER BY nb_taches DESC;

-- I03 — Nombre de tâches par priorité
SELECT priorite, COUNT(*) AS nb_taches
FROM tache
GROUP BY priorite
ORDER BY CASE priorite WHEN 'HAUTE' THEN 1 WHEN 'MOYENNE' THEN 2 ELSE 3 END;

-- I04 — Nombre de tâches assignées par utilisateur
SELECT u.id_utilisateur, u.nom, u.prenom, COUNT(ta.id_tache) AS nb_taches_assignees
FROM utilisateur u
LEFT JOIN tache_assignee ta ON ta.id_utilisateur = u.id_utilisateur
GROUP BY u.id_utilisateur, u.nom, u.prenom
ORDER BY nb_taches_assignees DESC;

-- I05 — Répartition des projets par organisation (via équipe)
SELECT o.nom AS organisation, COUNT(p.id_projet) AS nb_projets
FROM organisation o
JOIN equipe e ON e.id_organisation = o.id_organisation
LEFT JOIN projet p ON p.id_equipe = e.id_equipe
GROUP BY o.id_organisation, o.nom
ORDER BY nb_projets DESC;

-- I06 — Nombre de notifications non lues par utilisateur
SELECT u.id_utilisateur, u.nom, u.prenom, COUNT(n.id_notification) AS nb_non_lues
FROM utilisateur u
LEFT JOIN notification n ON n.id_utilisateur = u.id_utilisateur AND n.statut_lecture = 'NON_LU'
GROUP BY u.id_utilisateur, u.nom, u.prenom
HAVING COUNT(n.id_notification) >= 0
ORDER BY nb_non_lues DESC;

-- I07 — Nombre de documents par projet
SELECT p.id_projet, p.titre, COUNT(d.id_document) AS nb_documents
FROM projet p
LEFT JOIN document d ON d.id_projet = p.id_projet
GROUP BY p.id_projet, p.titre
ORDER BY nb_documents DESC;

-- I08 — Nombre de commentaires (activités type COMMENTAIRE) par tâche
SELECT t.id_tache, t.titre, COUNT(a.id_activite) AS nb_commentaires
FROM tache t
LEFT JOIN activite a ON a.id_tache = t.id_tache AND a.type_activite = 'COMMENTAIRE'
GROUP BY t.id_tache, t.titre
ORDER BY nb_commentaires DESC;

-- I09 — Budget total alloué par organisation
SELECT o.nom AS organisation, COALESCE(SUM(p.budget_alloue), 0) AS budget_total
FROM organisation o
JOIN equipe e ON e.id_organisation = o.id_organisation
LEFT JOIN projet p ON p.id_equipe = e.id_equipe
GROUP BY o.id_organisation, o.nom
ORDER BY budget_total DESC;

-- I10 — Nombre d’activités enregistrées par utilisateur
SELECT u.id_utilisateur, u.nom, u.prenom, COUNT(a.id_activite) AS nb_activites
FROM utilisateur u
LEFT JOIN activite a ON a.id_utilisateur = u.id_utilisateur
GROUP BY u.id_utilisateur, u.nom, u.prenom
ORDER BY nb_activites DESC;

-- =========================
-- 10 REQUÊTES AVANCÉES
-- =========================

-- A01 — Tâches en retard (non terminées, date_fin_prevue < aujourd’hui)
SELECT t.id_tache, t.titre, t.statut, t.date_fin_prevue, p.titre AS projet
FROM tache t
JOIN projet p ON p.id_projet = t.id_projet
WHERE t.statut <> 'TERMINE'
  AND t.date_fin_prevue < CURRENT_DATE
ORDER BY t.date_fin_prevue;

-- A02 — Taux d’avancement moyen par projet
SELECT p.id_projet, p.titre,
       ROUND(AVG(t.avancement), 2) AS avancement_moyen
FROM projet p
LEFT JOIN tache t ON t.id_projet = p.id_projet
GROUP BY p.id_projet, p.titre
ORDER BY (avancement_moyen IS NULL), avancement_moyen DESC;

-- A03 — Projets en retard (date_fin_prevue < aujourd’hui et statut != TERMINE)
SELECT p.id_projet, p.titre, p.statut, p.date_fin_prevue, e.nom_equipe
FROM projet p
JOIN equipe e ON e.id_equipe = p.id_equipe
WHERE p.statut <> 'TERMINE'
  AND p.date_fin_prevue < CURRENT_DATE
ORDER BY p.date_fin_prevue;

-- A04 — Membres les plus actifs (selon nombre d’activités)
SELECT u.id_utilisateur, u.nom, u.prenom, COUNT(a.id_activite) AS nb_activites
FROM utilisateur u
JOIN activite a ON a.id_utilisateur = u.id_utilisateur
GROUP BY u.id_utilisateur, u.nom, u.prenom
ORDER BY nb_activites DESC
LIMIT 10;

-- A05 — Synthèse par projet : nb tâches, nb terminées, avancement moyen
SELECT p.id_projet, p.titre,
       COUNT(t.id_tache) AS nb_taches,
       SUM(CASE WHEN t.statut = 'TERMINE' THEN 1 ELSE 0 END) AS nb_terminees,
       ROUND(AVG(t.avancement), 2) AS avancement_moyen
FROM projet p
LEFT JOIN tache t ON t.id_projet = p.id_projet
GROUP BY p.id_projet, p.titre
ORDER BY p.titre;

-- A06 — Utilisateurs sans aucune tâche assignée
SELECT u.id_utilisateur, u.nom, u.prenom, u.email
FROM utilisateur u
WHERE NOT EXISTS (
    SELECT 1 FROM tache_assignee ta WHERE ta.id_utilisateur = u.id_utilisateur
)
ORDER BY u.nom;

-- A07 — Projets avec au moins une tâche bloquée
SELECT DISTINCT p.id_projet, p.titre, p.statut
FROM projet p
JOIN tache t ON t.id_projet = p.id_projet
WHERE t.statut = 'BLOQUE'
ORDER BY p.titre;

-- A08 — Top 5 des tâches les plus récentes (par activité)
SELECT t.id_tache, t.titre, MAX(a.date_heure) AS derniere_activite
FROM tache t
JOIN activite a ON a.id_tache = t.id_tache
GROUP BY t.id_tache, t.titre
ORDER BY derniere_activite DESC
LIMIT 5;

-- A09 — Charge de travail : nb tâches actives (non TERMINE) par utilisateur
SELECT u.id_utilisateur, u.nom, u.prenom, COUNT(*) AS nb_taches_actives
FROM utilisateur u
JOIN tache_assignee ta ON ta.id_utilisateur = u.id_utilisateur
JOIN tache t ON t.id_tache = ta.id_tache
WHERE t.statut <> 'TERMINE'
GROUP BY u.id_utilisateur, u.nom, u.prenom
ORDER BY nb_taches_actives DESC;

-- A10 — Documents déposés par organisation (via projet rattaché à l’équipe de l’org)
SELECT o.nom AS organisation, COUNT(d.id_document) AS nb_documents
FROM organisation o
JOIN equipe e ON e.id_organisation = o.id_organisation
JOIN projet p ON p.id_equipe = e.id_equipe
JOIN document d ON d.id_projet = p.id_projet
GROUP BY o.id_organisation, o.nom
ORDER BY nb_documents DESC;
