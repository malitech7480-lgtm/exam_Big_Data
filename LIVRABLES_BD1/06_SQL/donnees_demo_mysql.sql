-- Données de démonstration MySQL (adapter après création schéma)
SET NAMES utf8mb4;

INSERT INTO organisation (nom, type_organisation, description, email, telephone) VALUES
('Ministère de la Planification', 'INSTITUTION_PUBLIQUE', 'Institution publique pilote', 'contact@planification.gouv', '+221000000001'),
('ONG Avenir', 'ONG', 'ONG partenaire développement', 'contact@avenir-ong.org', '+221000000002'),
('ONG Solidarity', 'ONG', 'ONG partenaire santé/éducation', 'contact@solidarity.org', '+221000000003');

INSERT INTO utilisateur (nom, prenom, email, telephone, mot_de_passe_hash, role, actif) VALUES
('Diallo', 'Aminata', 'aminata.diallo@example.com', '+221770000001', '$2b$12$demoHashAminata', 'ADMIN', 1),
('Ndiaye', 'Moussa', 'moussa.ndiaye@example.com', '+221770000002', '$2b$12$demoHashMoussa', 'CHEF_PROJET', 1),
('Fall', 'Fatou', 'fatou.fall@example.com', '+221770000003', '$2b$12$demoHashFatou', 'MEMBRE', 1),
('Sow', 'Ibrahima', 'ibrahima.sow@example.com', '+221770000004', '$2b$12$demoHashIbra', 'MEMBRE', 1),
('Ba', 'Aïssatou', 'aissatou.ba@example.com', '+221770000005', '$2b$12$demoHashAissatou', 'CHEF_PROJET', 1);

-- Les IDs auto_increment dépendent de l’ordre ; en pratique utiliser des SELECT ou scripts applicatifs.
-- Pour un import manuel simple, préférez passer par l’application ou ajuster les FK après INSERT.
