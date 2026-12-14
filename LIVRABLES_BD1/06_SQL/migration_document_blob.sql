-- ============================================================
-- Migration incrémentale NON DESTRUCTIVE — stockage documentaire en base
-- Base cible : MySQL / FreeDB (freedb_qBrrljLI)
-- Peut être exécutée plusieurs fois sans perte de données.
-- ============================================================
CREATE TABLE IF NOT EXISTS document_blob (
    id_document BIGINT NOT NULL PRIMARY KEY,
    contenu     LONGBLOB NOT NULL,
    sha256      CHAR(64) NOT NULL,
    CONSTRAINT fk_docblob_document FOREIGN KEY (id_document)
        REFERENCES document(id_document) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
