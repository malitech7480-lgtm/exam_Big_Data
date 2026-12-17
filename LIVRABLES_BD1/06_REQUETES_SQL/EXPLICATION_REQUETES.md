---
noteId: "7e00a200f9ba11f19e1eeb5657188fa5"
tags: []

---

# Explication des 30 requêtes SQL — FASO-BARA

Toutes les requêtes sont en lecture seule (SELECT), compatibles MySQL 8+ et alignées sur le schéma `LIVRABLES_BD1/06_SQL/schema_mysql.sql`.

## Simples (S01-S10)
| ID | Intitulé | Objectif | Résultat attendu |
|---|---|---|---|
| S01 | Lister les projets | Vue globale des projets | Liste des projets avec dates/statut/priorité |
| S02 | Utilisateurs actifs | Comptes actifs | Utilisateurs avec actif=1 |
| S03 | Tâches d’un projet | Détail projet | Tâches du projet ciblé |
| S04 | Équipes et organisations | Rattachement | Chaque équipe avec son organisation |
| S05 | Activités d’une tâche | Journal | Historique des actions/commentaires |
| S06 | Notifications non lues | Alertes utilisateur | Notifications NON_LU |
| S07 | Documents d’un projet | GED projet | Fichiers liés au projet |
| S08 | Membres d’une équipe | Composition | Utilisateurs membres |
| S09 | Organisations ONG | Filtre type | ONG uniquement |
| S10 | Tâches d’un utilisateur | Charge perso | Tâches assignées |

## Intermédiaires (I01-I10)
| ID | Intitulé | Objectif | Résultat attendu |
|---|---|---|---|
| I01 | Projets par statut | Pilotage | Comptage par statut |
| I02 | Tâches par statut | Suivi exécution | Comptage par statut |
| I03 | Tâches par priorité | Priorisation | Comptage par priorité |
| I04 | Tâches par utilisateur | Charge | Nombre d’affectations |
| I05 | Projets par organisation | Activité org | Comptage projets |
| I06 | Non lues par utilisateur | Suivi notifications | Comptage NON_LU |
| I07 | Documents par projet | Volumétrie | Comptage documents |
| I08 | Avancement moyen par projet | Progression | Moyenne avancement |
| I09 | Activités par type | Typologie | Comptage par type |
| I10 | Membres par équipe | Taille équipe | Comptage membres |

## Avancées (A01-A10)
| ID | Intitulé | Objectif | Résultat attendu |
|---|---|---|---|
| A01 | Projets en retard | Risque calendrier | Projets non terminés dépassés |
| A02 | Tâches en retard | Retards opérationnels | Tâches non terminées dépassées |
| A03 | Top 5 utilisateurs actifs | Engagement | 5 utilisateurs avec plus d’activités |
| A04 | Projets sans tâche | Qualité planification | Projets vides |
| A05 | Tâches sans affectation | Backlog | Tâches non assignées |
| A06 | Taux avancement projet | KPI projet | Moyenne + nb tâches |
| A07 | Affectations hors équipe projet | Contrôle cohérence | Cas incohérents éventuels |
| A08 | Projets avec tâches bloquées | Blocages | Projets avec nb bloquées |
| A09 | Historique d’un projet | Traçabilité | Activités liées aux tâches du projet |
| A10 | Synthèse par équipe | Pilotage équipe | Projets/tâches/avancement moyen |
