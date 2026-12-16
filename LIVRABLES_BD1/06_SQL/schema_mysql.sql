-- ============================================================
-- Schéma MySQL — Plateforme gestion projets (cible FreeDB MySQL)
-- Moteur recommandé: InnoDB, charset utf8mb4
--
-- ATTENTION : ce script est un script de (re)création complet avec DROP.
-- Ne pas l'exécuter sur une base contenant des données utiles.
-- Pour ajouter le stockage documentaire à une base existante, utiliser :
--   LIVRABLES_BD1/06_SQL/migration_document_blob.sql
-- ============================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS login_attempt;
DROP TABLE IF EXISTS audit_log;
DROP TABLE IF EXISTS document_blob;
DROP TABLE IF EXISTS notification;
DROP TABLE IF EXISTS document;
DROP TABLE IF EXISTS activite;
DROP TABLE IF EXISTS tache_assignee;
DROP TABLE IF EXISTS tache;
DROP TABLE IF EXISTS projet_utilisateur;
DROP TABLE IF EXISTS projet;
DROP TABLE IF EXISTS equipe_membre;
DROP TABLE IF EXISTS equipe;
DROP TABLE IF EXISTS utilisateur;
DROP TABLE IF EXISTS organisation;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE organisation (
    id_organisation      BIGINT AUTO_INCREMENT PRIMARY KEY,
    nom                  VARCHAR(150) NOT NULL,
    type_organisation    VARCHAR(30)  NOT NULL,
    description          TEXT,
    email                VARCHAR(150),
    telephone            VARCHAR(30),
    CONSTRAINT chk_org_type CHECK (type_organisation IN ('INSTITUTION_PUBLIQUE', 'ONG'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE utilisateur (
    id_utilisateur       BIGINT AUTO_INCREMENT PRIMARY KEY,
    nom                  VARCHAR(100) NOT NULL,
    prenom               VARCHAR(100) NOT NULL,
    email                VARCHAR(150) NOT NULL,
    telephone            VARCHAR(30),
    mot_de_passe_hash    VARCHAR(255) NOT NULL,
    role                 VARCHAR(30)  NOT NULL,
    date_inscription     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actif                TINYINT(1)   NOT NULL DEFAULT 1,
    UNIQUE KEY uq_utilisateur_email (email),
    CONSTRAINT chk_user_role CHECK (role IN ('ADMIN', 'CHEF_PROJET', 'MEMBRE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE equipe (
    id_equipe            BIGINT AUTO_INCREMENT PRIMARY KEY,
    nom_equipe           VARCHAR(150) NOT NULL,
    description          TEXT,
    id_organisation      BIGINT       NOT NULL,
    CONSTRAINT fk_equipe_org FOREIGN KEY (id_organisation) REFERENCES organisation(id_organisation)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE equipe_membre (
    id_equipe            BIGINT       NOT NULL,
    id_utilisateur       BIGINT       NOT NULL,
    date_adhesion        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_equipe, id_utilisateur),
    CONSTRAINT fk_em_equipe FOREIGN KEY (id_equipe) REFERENCES equipe(id_equipe) ON DELETE CASCADE,
    CONSTRAINT fk_em_user FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE projet (
    id_projet            BIGINT AUTO_INCREMENT PRIMARY KEY,
    titre                VARCHAR(200) NOT NULL,
    description          TEXT,
    budget_alloue        DECIMAL(14,2) NOT NULL DEFAULT 0.00,
    date_debut           DATE         NOT NULL,
    date_fin_prevue      DATE         NOT NULL,
    statut               VARCHAR(30)  NOT NULL DEFAULT 'EN_PLANIFICATION',
    priorite             VARCHAR(20)  NOT NULL DEFAULT 'MOYENNE',
    id_equipe            BIGINT       NOT NULL,
    CONSTRAINT chk_projet_budget CHECK (budget_alloue >= 0),
    CONSTRAINT chk_projet_statut CHECK (statut IN ('EN_PLANIFICATION', 'EN_COURS', 'EN_PAUSE', 'TERMINE')),
    CONSTRAINT chk_projet_priorite CHECK (priorite IN ('HAUTE', 'MOYENNE', 'BASSE')),
    CONSTRAINT chk_projet_dates CHECK (date_fin_prevue >= date_debut),
    CONSTRAINT fk_projet_equipe FOREIGN KEY (id_equipe) REFERENCES equipe(id_equipe)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE projet_utilisateur (
    id_projet            BIGINT       NOT NULL,
    id_utilisateur       BIGINT       NOT NULL,
    role_projet          VARCHAR(30)  NOT NULL DEFAULT 'MEMBRE',
    date_association     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_projet, id_utilisateur),
    CONSTRAINT chk_pu_role CHECK (role_projet IN ('CHEF_PROJET', 'MEMBRE')),
    CONSTRAINT fk_pu_projet FOREIGN KEY (id_projet) REFERENCES projet(id_projet) ON DELETE CASCADE,
    CONSTRAINT fk_pu_user FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE tache (
    id_tache             BIGINT AUTO_INCREMENT PRIMARY KEY,
    titre                VARCHAR(200) NOT NULL,
    description          TEXT,
    date_debut_prevue    DATE         NOT NULL,
    date_fin_prevue      DATE         NOT NULL,
    avancement           DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    statut               VARCHAR(20)  NOT NULL DEFAULT 'A_FAIRE',
    priorite             VARCHAR(20)  NOT NULL DEFAULT 'MOYENNE',
    id_projet            BIGINT       NOT NULL,
    CONSTRAINT chk_tache_av CHECK (avancement BETWEEN 0 AND 100),
    CONSTRAINT chk_tache_statut CHECK (statut IN ('A_FAIRE', 'EN_COURS', 'TERMINE', 'BLOQUE')),
    CONSTRAINT chk_tache_priorite CHECK (priorite IN ('HAUTE', 'MOYENNE', 'BASSE')),
    CONSTRAINT chk_tache_dates CHECK (date_fin_prevue >= date_debut_prevue),
    CONSTRAINT fk_tache_projet FOREIGN KEY (id_projet) REFERENCES projet(id_projet) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE tache_assignee (
    id_tache             BIGINT       NOT NULL,
    id_utilisateur       BIGINT       NOT NULL,
    date_affectation     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_tache, id_utilisateur),
    CONSTRAINT fk_ta_tache FOREIGN KEY (id_tache) REFERENCES tache(id_tache) ON DELETE CASCADE,
    CONSTRAINT fk_ta_user FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE activite (
    id_activite          BIGINT AUTO_INCREMENT PRIMARY KEY,
    id_tache             BIGINT       NOT NULL,
    id_utilisateur       BIGINT       NOT NULL,
    type_activite        VARCHAR(40)  NOT NULL,
    description          TEXT         NOT NULL,
    date_heure           DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_act_type CHECK (type_activite IN ('COMMENTAIRE','MISE_A_JOUR_STATUT','AJOUT_DOCUMENT','REASSIGNATION','MISE_A_JOUR','CREATION')),
    CONSTRAINT fk_act_tache FOREIGN KEY (id_tache) REFERENCES tache(id_tache) ON DELETE CASCADE,
    CONSTRAINT fk_act_user FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE document (
    id_document          BIGINT AUTO_INCREMENT PRIMARY KEY,
    nom_fichier          VARCHAR(255) NOT NULL,
    type_mime            VARCHAR(150) NOT NULL,
    taille_octets        BIGINT       NOT NULL,
    chemin_stockage      TEXT         NOT NULL,
    date_upload          DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_utilisateur       BIGINT       NOT NULL,
    id_projet            BIGINT       NULL,
    id_tache             BIGINT       NULL,
    CONSTRAINT chk_doc_size CHECK (taille_octets > 0),
    CONSTRAINT chk_doc_xor CHECK (
        (id_projet IS NOT NULL AND id_tache IS NULL) OR
        (id_projet IS NULL AND id_tache IS NOT NULL)
    ),
    CONSTRAINT fk_doc_user FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur),
    CONSTRAINT fk_doc_projet FOREIGN KEY (id_projet) REFERENCES projet(id_projet) ON DELETE CASCADE,
    CONSTRAINT fk_doc_tache FOREIGN KEY (id_tache) REFERENCES tache(id_tache) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE document_blob (
    id_document          BIGINT       NOT NULL PRIMARY KEY,
    contenu              LONGBLOB     NOT NULL,
    sha256               CHAR(64)     NOT NULL,
    CONSTRAINT fk_docblob_document FOREIGN KEY (id_document)
        REFERENCES document(id_document) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notification (
    id_notification      BIGINT AUTO_INCREMENT PRIMARY KEY,
    id_utilisateur       BIGINT       NOT NULL,
    message              TEXT         NOT NULL,
    type_notification    VARCHAR(40)  NOT NULL,
    statut_lecture       VARCHAR(15)  NOT NULL DEFAULT 'NON_LU',
    date_creation        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_notif_statut CHECK (statut_lecture IN ('LU', 'NON_LU')),
    CONSTRAINT fk_notif_user FOREIGN KEY (id_utilisateur) REFERENCES utilisateur(id_utilisateur) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE audit_log (
    id                   BIGINT AUTO_INCREMENT PRIMARY KEY,
    event_id             CHAR(36)     NOT NULL,
    user_id              BIGINT       NULL,
    organization_id      BIGINT       NULL,
    action               VARCHAR(80)  NOT NULL,
    event_category       VARCHAR(40)  NOT NULL,
    entity_type          VARCHAR(40)  NULL,
    entity_id            BIGINT       NULL,
    description          VARCHAR(1000) NULL,
    old_values           TEXT         NULL,
    new_values           TEXT         NULL,
    created_at           DATETIME     NOT NULL,
    ip_address           VARCHAR(45)  NULL,
    user_agent           VARCHAR(255) NULL,
    request_id           VARCHAR(64)  NULL,
    session_id           VARCHAR(64)  NULL,
    status               VARCHAR(20)  NOT NULL DEFAULT 'SUCCESS',
    failure_reason       VARCHAR(500) NULL,
    prev_hash            CHAR(64)     NOT NULL,
    entry_hash           CHAR(64)     NOT NULL,
    UNIQUE KEY uq_audit_event_id (event_id),
    KEY idx_audit_user_date (user_id, created_at),
    KEY idx_audit_org_date (organization_id, created_at),
    KEY idx_audit_action_date (action, created_at),
    KEY idx_audit_category_date (event_category, created_at),
    KEY idx_audit_entity (entity_type, entity_id),
    KEY idx_audit_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE login_attempt (
    id                   BIGINT AUTO_INCREMENT PRIMARY KEY,
    email                VARCHAR(150) NOT NULL,
    attempted_at         DATETIME     NOT NULL,
    success              TINYINT(1)   NOT NULL DEFAULT 0,
    KEY idx_login_email_date (email, attempted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_equipe_organisation ON equipe(id_organisation);
CREATE INDEX idx_projet_equipe ON projet(id_equipe);
CREATE INDEX idx_tache_projet ON tache(id_projet);
CREATE INDEX idx_activite_tache_date ON activite(id_tache, date_heure DESC);
CREATE INDEX idx_document_projet ON document(id_projet);
CREATE INDEX idx_document_tache ON document(id_tache);
CREATE INDEX idx_notification_utilisateur ON notification(id_utilisateur, statut_lecture);
CREATE INDEX idx_tache_assignee_user ON tache_assignee(id_utilisateur);
