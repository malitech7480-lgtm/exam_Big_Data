-- ============================================================
-- Données de démonstration (cohérentes) — à exécuter après schema_postgresql.sql
-- Aucune donnée personnelle réelle.
-- ============================================================

BEGIN;

INSERT INTO organisation (nom, type_organisation, description, email, telephone) VALUES
('Ministère de la Planification', 'INSTITUTION_PUBLIQUE', 'Institution publique pilote', 'contact@planification.gouv', '+221000000001'),
('ONG Avenir', 'ONG', 'ONG partenaire développement', 'contact@avenir-ong.org', '+221000000002'),
('ONG Solidarity', 'ONG', 'ONG partenaire santé/éducation', 'contact@solidarity.org', '+221000000003');

INSERT INTO utilisateur (nom, prenom, email, telephone, mot_de_passe_hash, role, actif) VALUES
('Diallo', 'Aminata', 'aminata.diallo@example.com', '+221770000001', '$2b$12$demoHashAminata', 'ADMIN', TRUE),
('Ndiaye', 'Moussa', 'moussa.ndiaye@example.com', '+221770000002', '$2b$12$demoHashMoussa', 'CHEF_PROJET', TRUE),
('Fall', 'Fatou', 'fatou.fall@example.com', '+221770000003', '$2b$12$demoHashFatou', 'MEMBRE', TRUE),
('Sow', 'Ibrahima', 'ibrahima.sow@example.com', '+221770000004', '$2b$12$demoHashIbra', 'MEMBRE', TRUE),
('Ba', 'Aïssatou', 'aissatou.ba@example.com', '+221770000005', '$2b$12$demoHashAissatou', 'CHEF_PROJET', TRUE);

INSERT INTO equipe (nom_equipe, description, id_organisation) VALUES
('Équipe Nationale Suivi', 'Coordination nationale', 1),
('Équipe Terrain Avenir', 'Projets terrain ONG Avenir', 2),
('Équipe Santé Solidarity', 'Projets santé', 3);

INSERT INTO equipe_membre (id_equipe, id_utilisateur, date_adhesion) VALUES
(1, 1, NOW()),
(1, 2, NOW()),
(2, 2, NOW()),
(2, 3, NOW()),
(2, 4, NOW()),
(3, 5, NOW()),
(3, 3, NOW());

INSERT INTO projet (titre, description, budget_alloue, date_debut, date_fin_prevue, statut, priorite, id_equipe) VALUES
('Projet Digitalisation Docs', 'Numérisation des processus', 15000000.00, '2026-01-01', '2026-06-30', 'EN_COURS', 'HAUTE', 1),
('Projet Eau Village', 'Accès à l’eau potable', 8000000.00, '2026-02-01', '2026-12-31', 'EN_PLANIFICATION', 'MOYENNE', 2),
('Projet Santé Mobile', 'Unités mobiles de santé', 12000000.00, '2025-09-01', '2026-03-31', 'EN_COURS', 'HAUTE', 3);

INSERT INTO projet_utilisateur (id_projet, id_utilisateur, role_projet) VALUES
(1, 2, 'CHEF_PROJET'),
(1, 3, 'MEMBRE'),
(2, 2, 'CHEF_PROJET'),
(2, 4, 'MEMBRE'),
(3, 5, 'CHEF_PROJET'),
(3, 3, 'MEMBRE');

INSERT INTO tache (titre, description, date_debut_prevue, date_fin_prevue, avancement, statut, priorite, id_projet) VALUES
('Analyse besoins', 'Collecte des besoins utilisateurs', '2026-01-05', '2026-01-20', 100.00, 'TERMINE', 'HAUTE', 1),
('Conception MCD', 'Modélisation données', '2026-01-21', '2026-02-10', 60.00, 'EN_COURS', 'HAUTE', 1),
('Étude site forage', 'Diagnostic terrain', '2026-02-05', '2026-03-15', 10.00, 'A_FAIRE', 'MOYENNE', 2),
('Formation équipe santé', 'Formation agents', '2025-10-01', '2025-11-30', 80.00, 'EN_COURS', 'HAUTE', 3);

INSERT INTO tache_assignee (id_tache, id_utilisateur) VALUES
(1, 3),
(2, 3),
(2, 4),
(3, 4),
(4, 3);

INSERT INTO activite (id_tache, id_utilisateur, type_activite, description, date_heure) VALUES
(1, 3, 'CREATION', 'Tâche créée et cadrée', '2026-01-05 09:00:00+00'),
(1, 3, 'COMMENTAIRE', 'Besoins collectés auprès de 3 services', '2026-01-15 14:30:00+00'),
(2, 4, 'MISE_A_JOUR_STATUT', 'Passage en EN_COURS', '2026-01-22 10:00:00+00'),
(4, 3, 'COMMENTAIRE', 'Première session de formation réalisée', '2025-10-15 11:00:00+00');

INSERT INTO document (nom_fichier, type_mime, taille_octets, chemin_stockage, id_utilisateur, id_projet, id_tache) VALUES
('cahier_charges_v1.pdf', 'application/pdf', 204800, '/docs/projet1/cahier_charges_v1.pdf', 2, 1, NULL),
('compte_rendu_formation.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 51200, '/docs/projet3/cr_formation.docx', 3, NULL, 4);

INSERT INTO notification (id_utilisateur, message, type_notification, statut_lecture) VALUES
(3, 'Nouvelle tâche assignée : Conception MCD', 'NOUVELLE_TACHE', 'NON_LU'),
(4, 'Tâche Étude site forage mise à jour', 'MISE_A_JOUR', 'NON_LU'),
(2, 'Document ajouté au projet Digitalisation Docs', 'DOCUMENT', 'LU');

COMMIT;
