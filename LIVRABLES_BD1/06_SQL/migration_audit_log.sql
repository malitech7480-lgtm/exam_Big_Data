-- ============================================================
-- Migration NON DESTRUCTIVE : journal d'audit + tentatives de connexion
-- Cible : MySQL 8 / FreeDB (base freedb_qBrrljLI)
-- Aucune table existante n'est modifiée ni supprimée.
-- ============================================================

SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS audit_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    event_id CHAR(36) NOT NULL,
    user_id BIGINT NULL,
    organization_id BIGINT NULL,
    action VARCHAR(80) NOT NULL,
    event_category VARCHAR(40) NOT NULL,
    entity_type VARCHAR(40) NULL,
    entity_id BIGINT NULL,
    description VARCHAR(1000) NULL,
    old_values TEXT NULL,
    new_values TEXT NULL,
    created_at DATETIME NOT NULL,
    ip_address VARCHAR(45) NULL,
    user_agent VARCHAR(255) NULL,
    request_id VARCHAR(64) NULL,
    session_id VARCHAR(64) NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'SUCCESS',
    failure_reason VARCHAR(500) NULL,
    prev_hash CHAR(64) NOT NULL,
    entry_hash CHAR(64) NOT NULL,
    UNIQUE KEY uq_audit_event_id (event_id),
    KEY idx_audit_user_date (user_id, created_at),
    KEY idx_audit_org_date (organization_id, created_at),
    KEY idx_audit_action_date (action, created_at),
    KEY idx_audit_category_date (event_category, created_at),
    KEY idx_audit_entity (entity_type, entity_id),
    KEY idx_audit_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS login_attempt (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(150) NOT NULL,
    attempted_at DATETIME NOT NULL,
    success TINYINT(1) NOT NULL DEFAULT 0,
    KEY idx_login_email_date (email, attempted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
