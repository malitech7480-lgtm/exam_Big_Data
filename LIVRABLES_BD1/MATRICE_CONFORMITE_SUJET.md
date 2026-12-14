# Matrice de conformité (sujet `Seujet.docx`) — état au 2026-12-14

| Exigence (résumé) | Statut | Preuve / commentaire |
|---|---|---|
| Modélisation MCD/MLD/MPD | Conforme | `LIVRABLES_BD1/04_MODELISATION/*`, `LIVRABLES_BD1/06_SQL/schema_mysql.sql` |
| Dictionnaire des données / contraintes / règles | Conforme | `LIVRABLES_BD1/03_DOSSIER_TECHNIQUE/*` |
| 10+10+10 requêtes SQL | Conforme | `LIVRABLES_BD1/06_SQL/30_REQUETES_BD1.sql` ; **30/30 exécutées** en lecture seule via `scripts/verify_sql_queries.py` |
| Écrans / maquettes | Conforme | `LIVRABLES_BD1/06_INTERFACES/*` + application Streamlit opérationnelle |
| Application web testable | Conforme localement | Streamlit + Flask ; déploiement public bloqué par l’authentification hébergeur (T13) |
| Gestion utilisateurs | Conforme | Table `utilisateur`, page admin Streamlit (création, rôle, activation, reset mdp) |
| Équipes et rattachement organisation | Conforme | Pages Organisations/Équipes, ajout/retrait de membres, contrôles RBAC |
| Projets | Conforme | CRUD, filtres, participants, suppression admin contrôlée |
| Tâches et affectations multiples | Conforme | CRUD, affectations `tache_assignee`, mise à jour par membres affectés |
| Activités / journal | Conforme | Historique par tâche, commentaires, types d’action |
| Documents | Conforme | Upload/liste/téléchargement/suppression, stockage `document_blob` |
| Notifications | Conforme | Liste, marquage lu, suppression des lues, notifications métier |
| Tests automatisés | Conforme | 22 tests avec MySQL : services, RBAC, Flask/CSRF, AppTest Streamlit, MySQL réel |
| Sécurité (hash, rôles, isolation) | Conforme | Werkzeug, CSRF, cookies, en-têtes, verrouillage login, contrôles serveur multi-organisations |
| Déploiement public avec URL testée | Non terminé | Aucun accès compte cloud ; configurations Docker/Render prêtes |
| Documentation / reprise | Conforme | `README.md`, `LIVRABLES_BD1/`, `PROJECT_CONTINUITY/` |

**Conclusion** : le périmètre fonctionnel principal est réalisé et testé localement sur la base
MySQL dédiée. Le seul écart bloquant restant est le déploiement public, qui requiert une
authentification sur un hébergeur externe.
