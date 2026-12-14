-- ============================================================
-- Schéma PostgreSQL — Plateforme nationale de gestion
-- Cible: PostgreSQL (adapter si version < fonctionnalités).
-- Source de vérité: LIVRABLES_BD1 (MCD/MLD/MPD final)
-- ============================================================

BEGIN;

-- Extensions utiles (si autorisées)
-- CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS organisation (
    id_organisation      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom                  VARCHAR(150) NOT NULL,
    type_organisation    VARCHAR(30)  NOT NULL
        CHECK (type_organisation IN ('INSTITUTION_PUBLIQUE', 'ONG')),
    description          TEXT,
    email                VARCHAR(150),
    telephone            VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS utilisateur (
    id_utilisateur       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom                  VARCHAR(100) NOT NULL,
    prenom               VARCHAR(100) NOT NULL,
    email                VARCHAR(150) NOT NULL UNIQUE,
    telephone            VARCHAR(30),
    mot_de_passe_hash    VARCHAR(255) NOT NULL,
    role                 VARCHAR(30)  NOT NULL
        CHECK (role IN ('ADMIN', 'CHEF_PROJET', 'MEMBRE')),
    date_inscription     TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actif                BOOLEAN      NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS equipe (
    id_equipe            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom_equipe           VARCHAR(150) NOT NULL,
    description          TEXT,
    id_organisation      BIGINT       NOT NULL
        REFERENCES organisation(id_organisation) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS equipe_membre (
    id_equipe            BIGINT       NOT NULL
        REFERENCES equipe(id_equipe) ON DELETE CASCADE,
    id_utilisateur       BIGINT       NOT NULL
        REFERENCES utilisateur(id_utilisateur) ON DELETE CASCADE,
    date_adhesion        TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_equipe, id_utilisateur)
);

CREATE TABLE IF NOT EXISTS projet (
    id_projet            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    titre                VARCHAR(200) NOT NULL,
    description          TEXT,
    budget_alloue        NUMERIC(14,2) NOT NULL DEFAULT 0
        CHECK (budget_alloue >= 0),
    date_debut           DATE         NOT NULL,
    date_fin_prevue      DATE         NOT NULL,
    statut               VARCHAR(30)  NOT NULL DEFAULT 'EN_PLANIFICATION'
        CHECK (statut IN ('EN_PLANIFICATION', 'EN_COURS', 'EN_PAUSE', 'TERMINE')),
    priorite             VARCHAR(20)  NOT NULL DEFAULT 'MOYENNE'
        CHECK (priorite IN ('HAUTE', 'MOYENNE', 'BASSE')),
    id_equipe            BIGINT       NOT NULL
        REFERENCES equipe(id_equipe) ON DELETE RESTRICT,
    CHECK (date_fin_prevue >= date_debut)
);

CREATE TABLE IF NOT EXISTS projet_utilisateur (
    id_projet            BIGINT       NOT NULL
        REFERENCES projet(id_projet) ON DELETE CASCADE,
    id_utilisateur       BIGINT       NOT NULL
        REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    role_projet          VARCHAR(30)  NOT NULL DEFAULT 'MEMBRE'
        CHECK (role_projet IN ('CHEF_PROJET', 'MEMBRE')),
    date_association     TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_projet, id_utilisateur)
);

CREATE TABLE IF NOT EXISTS tache (
    id_tache             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    titre                VARCHAR(200) NOT NULL,
    description          TEXT,
    date_debut_prevue    DATE         NOT NULL,
    date_fin_prevue      DATE         NOT NULL,
    avancement           NUMERIC(5,2) NOT NULL DEFAULT 0
        CHECK (avancement BETWEEN 0 AND 100),
    statut               VARCHAR(20)  NOT NULL DEFAULT 'A_FAIRE'
        CHECK (statut IN ('A_FAIRE', 'EN_COURS', 'TERMINE', 'BLOQUE')),
    priorite             VARCHAR(20)  NOT NULL DEFAULT 'MOYENNE'
        CHECK (priorite IN ('HAUTE', 'MOYENNE', 'BASSE')),
    id_projet            BIGINT       NOT NULL
        REFERENCES projet(id_projet) ON DELETE CASCADE,
    CHECK (date_fin_prevue >= date_debut_prevue)
);

CREATE TABLE IF NOT EXISTS tache_assignee (
    id_tache             BIGINT       NOT NULL
        REFERENCES tache(id_tache) ON DELETE CASCADE,
    id_utilisateur       BIGINT       NOT NULL
        REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    date_affectation     TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_tache, id_utilisateur)
);

-- Journal unifié (inclut commentaires via type_activite = 'COMMENTAIRE')
CREATE TABLE IF NOT EXISTS activite (
    id_activite          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_tache             BIGINT       NOT NULL
        REFERENCES tache(id_tache) ON DELETE CASCADE,
    id_utilisateur       BIGINT       NOT NULL
        REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    type_activite        VARCHAR(40)  NOT NULL
        CHECK (type_activite IN (
            'COMMENTAIRE',
            'MISE_A_JOUR_STATUT',
            'AJOUT_DOCUMENT',
            'REASSIGNATION',
            'MISE_A_JOUR',
            'CREATION'
        )),
    description          TEXT         NOT NULL,
    date_heure           TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS document (
    id_document          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom_fichier          VARCHAR(255) NOT NULL,
    type_mime            VARCHAR(150) NOT NULL,
    taille_octets        BIGINT       NOT NULL CHECK (taille_octets > 0),
    chemin_stockage      TEXT         NOT NULL,
    date_upload          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_utilisateur       BIGINT       NOT NULL
        REFERENCES utilisateur(id_utilisateur) ON DELETE RESTRICT,
    id_projet            BIGINT       NULL
        REFERENCES projet(id_projet) ON DELETE CASCADE,
    id_tache             BIGINT       NULL
        REFERENCES tache(id_tache) ON DELETE CASCADE,
    CHECK (
        (id_projet IS NOT NULL AND id_tache IS NULL)
        OR (id_projet IS NULL AND id_tache IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS document_blob (
    id_document          BIGINT       PRIMARY KEY
        REFERENCES document(id_document) ON DELETE CASCADE,
    contenu              BYTEA        NOT NULL,
    sha256               CHAR(64)     NOT NULL
);

CREATE TABLE IF NOT EXISTS notification (
    id_notification      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_utilisateur       BIGINT       NOT NULL
        REFERENCES utilisateur(id_utilisateur) ON DELETE CASCADE,
    message              TEXT         NOT NULL,
    type_notification    VARCHAR(40)  NOT NULL,
    statut_lecture       VARCHAR(15)  NOT NULL DEFAULT 'NON_LU'
        CHECK (statut_lecture IN ('LU', 'NON_LU')),
    date_creation        TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Index recommandés
CREATE INDEX IF NOT EXISTS idx_equipe_organisation ON equipe(id_organisation);
CREATE INDEX IF NOT EXISTS idx_projet_equipe ON projet(id_equipe);
CREATE INDEX IF NOT EXISTS idx_tache_projet ON tache(id_projet);
CREATE INDEX IF NOT EXISTS idx_activite_tache_date ON activite(id_tache, date_heure DESC);
CREATE INDEX IF NOT EXISTS idx_document_projet ON document(id_projet);
CREATE INDEX IF NOT EXISTS idx_document_tache ON document(id_tache);
CREATE INDEX IF NOT EXISTS idx_notification_utilisateur ON notification(id_utilisateur, statut_lecture);
CREATE INDEX IF NOT EXISTS idx_tache_assignee_user ON tache_assignee(id_utilisateur);

COMMIT;
