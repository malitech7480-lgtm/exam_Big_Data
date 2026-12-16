PRAGMA foreign_keys = ON;

CREATE TABLE organisation (
    id_organisation INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    type_organisation TEXT NOT NULL CHECK (type_organisation IN ('INSTITUTION_PUBLIQUE','ONG')),
    description TEXT,
    email TEXT,
    telephone TEXT
);

CREATE TABLE utilisateur (
    id_utilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telephone TEXT,
    mot_de_passe_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('ADMIN','CHEF_PROJET','MEMBRE')),
    date_inscription TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actif INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE equipe (
    id_equipe INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_equipe TEXT NOT NULL,
    description TEXT,
    id_organisation INTEGER NOT NULL REFERENCES organisation(id_organisation) ON DELETE RESTRICT
);

CREATE TABLE equipe_membre (
    id_equipe INTEGER NOT NULL REFERENCES equipe(id_equipe) ON DELETE CASCADE,
    id_utilisateur INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur) ON DELETE CASCADE,
    date_adhesion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_equipe, id_utilisateur)
);

CREATE TABLE projet (
    id_projet INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    description TEXT,
    budget_alloue NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (budget_alloue >= 0),
    date_debut DATE NOT NULL,
    date_fin_prevue DATE NOT NULL,
    statut TEXT NOT NULL DEFAULT 'EN_PLANIFICATION'
        CHECK (statut IN ('EN_PLANIFICATION','EN_COURS','EN_PAUSE','TERMINE')),
    priorite TEXT NOT NULL DEFAULT 'MOYENNE'
        CHECK (priorite IN ('HAUTE','MOYENNE','BASSE')),
    id_equipe INTEGER NOT NULL REFERENCES equipe(id_equipe) ON DELETE RESTRICT,
    CHECK (date_fin_prevue >= date_debut)
);

CREATE TABLE projet_utilisateur (
    id_projet INTEGER NOT NULL REFERENCES projet(id_projet) ON DELETE CASCADE,
    id_utilisateur INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    role_projet TEXT NOT NULL DEFAULT 'MEMBRE' CHECK (role_projet IN ('CHEF_PROJET','MEMBRE')),
    date_association TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_projet, id_utilisateur)
);

CREATE TABLE tache (
    id_tache INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    description TEXT,
    date_debut_prevue DATE NOT NULL,
    date_fin_prevue DATE NOT NULL,
    avancement NUMERIC(5,2) NOT NULL DEFAULT 0 CHECK (avancement BETWEEN 0 AND 100),
    statut TEXT NOT NULL DEFAULT 'A_FAIRE'
        CHECK (statut IN ('A_FAIRE','EN_COURS','TERMINE','BLOQUE')),
    priorite TEXT NOT NULL DEFAULT 'MOYENNE'
        CHECK (priorite IN ('HAUTE','MOYENNE','BASSE')),
    id_projet INTEGER NOT NULL REFERENCES projet(id_projet) ON DELETE CASCADE,
    CHECK (date_fin_prevue >= date_debut_prevue)
);

CREATE TABLE tache_assignee (
    id_tache INTEGER NOT NULL REFERENCES tache(id_tache) ON DELETE CASCADE,
    id_utilisateur INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    date_affectation TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_tache, id_utilisateur)
);

CREATE TABLE activite (
    id_activite INTEGER PRIMARY KEY AUTOINCREMENT,
    id_tache INTEGER NOT NULL REFERENCES tache(id_tache) ON DELETE CASCADE,
    id_utilisateur INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    type_activite TEXT NOT NULL CHECK (type_activite IN
        ('COMMENTAIRE','MISE_A_JOUR_STATUT','AJOUT_DOCUMENT','REASSIGNATION','MISE_A_JOUR','CREATION')),
    description TEXT NOT NULL,
    date_heure TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE document (
    id_document INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_fichier TEXT NOT NULL,
    type_mime TEXT NOT NULL,
    taille_octets INTEGER NOT NULL CHECK (taille_octets > 0),
    chemin_stockage TEXT NOT NULL,
    date_upload TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_utilisateur INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    id_projet INTEGER REFERENCES projet(id_projet) ON DELETE CASCADE,
    id_tache INTEGER REFERENCES tache(id_tache) ON DELETE CASCADE,
    CHECK ((id_projet IS NOT NULL AND id_tache IS NULL) OR
           (id_projet IS NULL AND id_tache IS NOT NULL))
);

CREATE TABLE document_blob (
    id_document INTEGER PRIMARY KEY REFERENCES document(id_document) ON DELETE CASCADE,
    contenu BLOB NOT NULL,
    sha256 TEXT NOT NULL
);

CREATE TABLE notification (
    id_notification INTEGER PRIMARY KEY AUTOINCREMENT,
    id_utilisateur INTEGER NOT NULL REFERENCES utilisateur(id_utilisateur) ON DELETE CASCADE,
    message TEXT NOT NULL,
    type_notification TEXT NOT NULL,
    statut_lecture TEXT NOT NULL DEFAULT 'NON_LU' CHECK (statut_lecture IN ('LU','NON_LU')),
    date_creation TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_equipe_organisation ON equipe(id_organisation);
CREATE INDEX idx_projet_equipe ON projet(id_equipe);
CREATE INDEX idx_tache_projet ON tache(id_projet);
CREATE INDEX idx_activite_tache_date ON activite(id_tache, date_heure DESC);
CREATE INDEX idx_document_projet ON document(id_projet);
CREATE INDEX idx_document_tache ON document(id_tache);
CREATE INDEX idx_notification_utilisateur ON notification(id_utilisateur, statut_lecture);
CREATE INDEX idx_tache_assignee_user ON tache_assignee(id_utilisateur);

CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL UNIQUE,
    user_id INTEGER NULL,
    organization_id INTEGER NULL,
    action TEXT NOT NULL,
    event_category TEXT NOT NULL,
    entity_type TEXT NULL,
    entity_id INTEGER NULL,
    description TEXT NULL,
    old_values TEXT NULL,
    new_values TEXT NULL,
    created_at TEXT NOT NULL,
    ip_address TEXT NULL,
    user_agent TEXT NULL,
    request_id TEXT NULL,
    session_id TEXT NULL,
    status TEXT NOT NULL DEFAULT 'SUCCESS',
    failure_reason TEXT NULL,
    prev_hash TEXT NOT NULL,
    entry_hash TEXT NOT NULL
);
CREATE INDEX idx_audit_user_date ON audit_log(user_id, created_at);
CREATE INDEX idx_audit_org_date ON audit_log(organization_id, created_at);
CREATE INDEX idx_audit_action_date ON audit_log(action, created_at);
CREATE INDEX idx_audit_category_date ON audit_log(event_category, created_at);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_created ON audit_log(created_at);

CREATE TABLE login_attempt (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL,
    attempted_at TEXT NOT NULL,
    success INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_login_email_date ON login_attempt(email, attempted_at);
