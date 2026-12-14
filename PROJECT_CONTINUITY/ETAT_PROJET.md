---
noteId: "d5ba13f0f76711f196983b9fb0ce4c21"
tags: []

---

# État du projet (source de vérité)

- **Date de mise à jour** : 2026-03-13 (session nocturne — reprise)
- **Projet** : Plateforme de gestion collaborative de projets/tâches/activités (BD1 M1 IA DIT)
- **Répertoire** : `/home/anonymous/Documents/data_base/Examen`
- **Dépôt** : `https://github.com/malitech7480-lgtm/exam_Big_Data.git`
- **Branche** : `main` (à jour avec `origin/main` selon `git status`)
- **Dernier commit (HEAD local)** : `d6801a8` — chore: update reprise note after checkpoint push (précédents : `6a65814`, `369a2e4`, `15ad129`, …)
- **Synchronisation GitHub** : `git status` propre, branche alignée (vérifié à cette session).


## Architecture actuelle (constat)
- **Backend Flask** : `app.py`, `app/` (auth, main), `config.py`, modèles SQLAlchemy dans `app/models.py` (Utilisateur, Organisation, Equipe, Projet, Tache, Activite, Notification ; **tables associatives et Document absents du ORM** malgré schéma SQL complet).
- **Frontend prioritaire démo** : `streamlit_app.py` (auth, dashboard, organisations, équipes, projets, tâches, activités/journal, changement mdp, liste utilisateurs admin). Lecture/écriture SQL directe via SQLAlchemy Engine (`get_engine()`).
- **Base de données** : MySQL dédiée **`freedb_qBrrljLI`** sur `sql.freedb.tech:3306` (user `u_5Uj8hz`). Schéma référence : `LIVRABLES_BD1/06_SQL/schema_mysql.sql` (11 tables). Base étrangère **`freedb_zTSUbT3l`** non touchée.
- **Configuration** : `.env` local (non committé), `DATABASE_URL=mysql+pymysql://...`, secrets Streamlit via `st.secrets` ou env.

## État fonctionnel (résumé honnête)
- **Flask** : login/logout, dashboard, changement mot de passe (route), 4 tests pytest passent.
- **Streamlit** : pages principales listées ci-dessus ; création projet/tâche restreinte ADMIN/CHEF_PROJET ; ajout activité/commentaire ; pas de CRUD complet (édition/suppression avancée limitée), pas d’UI complète documents/notifications/equipe_membres/projet_utilisateur/tache_assignee au-delà du schéma.
- **Sécurité** : mots de passe hashés (Werkzeug), rôles en session/lecture DB ; permissions fines par organisation et contrôles serveur côté Streamlit partiels (vérifier avant production).
- **Déploiement** : Procfile + gunicorn présents ; Streamlit Cloud non déployé/testé publiquement (pas d’URL vérifiée).

## Tests
- `python3 -m pytest -q` → **4 passed, 1 warning** (état connu). Pas de suite Streamlit métier complète.

## Risques / blocages connus
- Accès réseau FreeDB depuis hébergeurs cloud à vérifier (Streamlit Cloud/Render).
- Pas de migrations Alembic versionnées initialisées.
- Tokens/secrets : ne jamais committer `.env`, ne pas exposer mots de passe en clair.
