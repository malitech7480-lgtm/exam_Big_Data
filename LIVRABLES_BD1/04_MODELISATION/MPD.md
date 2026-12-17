---
noteId: "3cfca6a1f9ba11f19e1eeb5657188fa5"
tags: []

---

# MPD — Modèle Physique de Données (MySQL)

## SGBD cible
MySQL 8 / InnoDB / utf8mb4 (compatible FreeDB). Script de référence : `../06_SQL/schema_mysql.sql`.

## Choix physiques
| Élément | Choix |
|---|---|
| Identifiants | BIGINT AUTO_INCREMENT |
| Montants | DECIMAL(14,2) |
| Avancement | DECIMAL(5,2) CHECK 0..100 |
| Dates calendrier | DATE |
| Horodatage | DATETIME DEFAULT CURRENT_TIMESTAMP |
| Textes longs | TEXT |
| Email | VARCHAR(150) UNIQUE |
| Booléen actif | TINYINT(1) |
| Binaire document | LONGBLOB dans DOCUMENT_BLOB |

## Contraintes physiques
- PK sur toutes les tables.
- FK avec RESTRICT/CASCADE selon dépendance.
- CHECK : rôles, statuts, priorités, budget >= 0, avancement 0..100, dates cohérentes, XOR document, taille document > 0.
- UNIQUE : email utilisateur, event_id audit.
- Index : FK/lookup (`idx_equipe_organisation`, `idx_projet_equipe`, `idx_tache_projet`, `idx_activite_tache_date`, `idx_document_projet`, `idx_document_tache`, `idx_notification_utilisateur`, `idx_tache_assignee_user`, index audit/login_attempt).

## Extensions non exigées par le sujet minimal
`document_blob`, `audit_log`, `login_attempt` : extensions techniques/sécurité du prototype FASO-BARA, conservées et documentées.
