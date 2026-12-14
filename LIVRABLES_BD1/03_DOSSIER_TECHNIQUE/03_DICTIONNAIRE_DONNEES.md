# 3. DICTIONNAIRE DES DONNÉES (synthèse alignée MPD)

> Référence : `05_SQL/schema_postgresql.sql`. Types indicatifs PostgreSQL.

## ORGANISATION
| Attribut | Type | Oblig. | Défaut | Contraintes / Domaine | Clé |
|---|---|---|---|---|---|
| id_organisation | BIGINT | Oui | IDENTITY | >=1 | PK |
| nom | VARCHAR(150) | Oui | — | non vide (app) | — |
| type_organisation | VARCHAR(30) | Oui | — | IN (INSTITUTION_PUBLIQUE, ONG) | — |
| description | TEXT | Non | NULL | — | — |
| email | VARCHAR(150) | Non | NULL | format email (app) | — |
| telephone | VARCHAR(30) | Non | NULL | — | — |

## UTILISATEUR
| Attribut | Type | Oblig. | Défaut | Contraintes / Domaine | Clé |
|---|---|---|---|---|---|
| id_utilisateur | BIGINT | Oui | IDENTITY | >=1 | PK |
| nom | VARCHAR(100) | Oui | — | — | — |
| prenom | VARCHAR(100) | Oui | — | — | — |
| email | VARCHAR(150) | Oui | — | unique, format (app) | UQ |
| telephone | VARCHAR(30) | Non | NULL | — | — |
| mot_de_passe_hash | VARCHAR(255) | Oui | — | hash (bcrypt/argon2 côté app) | — |
| role | VARCHAR(30) | Oui | — | IN (ADMIN, CHEF_PROJET, MEMBRE) | — |
| date_inscription | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |
| actif | BOOLEAN | Oui | TRUE | — | — |

## EQUIPE
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_equipe | BIGINT | Oui | IDENTITY | — | PK |
| nom_equipe | VARCHAR(150) | Oui | — | — | — |
| description | TEXT | Non | NULL | — | — |
| id_organisation | BIGINT | Oui | — | FK → ORGANISATION | FK |

## EQUIPE_MEMBRE
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_equipe | BIGINT | Oui | — | FK → EQUIPE (CASCADE) | PK, FK |
| id_utilisateur | BIGINT | Oui | — | FK → UTILISATEUR (CASCADE) | PK, FK |
| date_adhesion | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |

## PROJET
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_projet | BIGINT | Oui | IDENTITY | — | PK |
| titre | VARCHAR(200) | Oui | — | — | — |
| description | TEXT | Non | NULL | — | — |
| budget_alloue | NUMERIC(14,2) | Oui | 0 | >= 0 | — |
| date_debut | DATE | Oui | — | — | — |
| date_fin_prevue | DATE | Oui | — | >= date_debut | — |
| statut | VARCHAR(30) | Oui | EN_PLANIFICATION | IN (EN_PLANIFICATION, EN_COURS, EN_PAUSE, TERMINE) | — |
| priorite | VARCHAR(20) | Oui | MOYENNE | IN (HAUTE, MOYENNE, BASSE) | — |
| id_equipe | BIGINT | Oui | — | FK → EQUIPE (RESTRICT) | FK |

## PROJET_UTILISATEUR
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_projet | BIGINT | Oui | — | FK → PROJET (CASCADE) | PK, FK |
| id_utilisateur | BIGINT | Oui | — | FK → UTILISATEUR (RESTRICT) | PK, FK |
| role_projet | VARCHAR(30) | Oui | MEMBRE | IN (CHEF_PROJET, MEMBRE) | — |
| date_association | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |

## TACHE
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_tache | BIGINT | Oui | IDENTITY | — | PK |
| titre | VARCHAR(200) | Oui | — | — | — |
| description | TEXT | Non | NULL | — | — |
| date_debut_prevue | DATE | Oui | — | — | — |
| date_fin_prevue | DATE | Oui | — | >= date_debut_prevue | — |
| avancement | NUMERIC(5,2) | Oui | 0 | 0..100 | — |
| statut | VARCHAR(20) | Oui | A_FAIRE | IN (A_FAIRE, EN_COURS, TERMINE, BLOQUE) | — |
| priorite | VARCHAR(20) | Oui | MOYENNE | IN (HAUTE, MOYENNE, BASSE) | — |
| id_projet | BIGINT | Oui | — | FK → PROJET (CASCADE) | FK |

## TACHE_ASSIGNEE
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_tache | BIGINT | Oui | — | FK → TACHE (CASCADE) | PK, FK |
| id_utilisateur | BIGINT | Oui | — | FK → UTILISATEUR (RESTRICT) | PK, FK |
| date_affectation | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |

## ACTIVITE (journal)
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_activite | BIGINT | Oui | IDENTITY | — | PK |
| id_tache | BIGINT | Oui | — | FK → TACHE (CASCADE) | FK |
| id_utilisateur | BIGINT | Oui | — | FK → UTILISATEUR (RESTRICT) | FK |
| type_activite | VARCHAR(40) | Oui | — | IN (COMMENTAIRE, MISE_A_JOUR_STATUT, AJOUT_DOCUMENT, REASSIGNATION, MISE_A_JOUR, CREATION) | — |
| description | TEXT | Oui | — | — | — |
| date_heure | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |

## DOCUMENT
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_document | BIGINT | Oui | IDENTITY | — | PK |
| nom_fichier | VARCHAR(255) | Oui | — | — | — |
| type_mime | VARCHAR(150) | Oui | — | — | — |
| taille_octets | BIGINT | Oui | — | > 0 | — |
| chemin_stockage | TEXT | Oui | — | — | — |
| date_upload | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |
| id_utilisateur | BIGINT | Oui | — | FK → UTILISATEUR (RESTRICT) | FK |
| id_projet | BIGINT | Non | NULL | FK → PROJET (CASCADE) si renseigné | FK |
| id_tache | BIGINT | Non | NULL | FK → TACHE (CASCADE) si renseigné | FK |
| — | — | — | — | XOR : (projet non nul ET tache nul) OU inverse | CHECK |

## NOTIFICATION
| Attribut | Type | Oblig. | Défaut | Contraintes | Clé |
|---|---|---|---|---|---|
| id_notification | BIGINT | Oui | IDENTITY | — | PK |
| id_utilisateur | BIGINT | Oui | — | FK → UTILISATEUR (CASCADE) | FK |
| message | TEXT | Oui | — | — | — |
| type_notification | VARCHAR(40) | Oui | — | ex. NOUVELLE_TACHE, CHANGEMENT_STATUT, COMMENTAIRE, DOCUMENT (libre à cadrer) | — |
| statut_lecture | VARCHAR(15) | Oui | NON_LU | IN (LU, NON_LU) | — |
| date_creation | TIMESTAMPTZ | Oui | CURRENT_TIMESTAMP | — | — |