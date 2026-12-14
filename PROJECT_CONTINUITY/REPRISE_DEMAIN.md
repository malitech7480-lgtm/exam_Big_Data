---
noteId: "b13f2140f76811f196983b9fb0ce4c21"
tags: []

---

# Reprise demain (à lire en premier)

## INSTRUCTIONS POUR LA PROCHAINE SESSION

Reprends la mission BD1 à partir de l’état sauvegardé. Lis d’abord :
1. `PROJECT_CONTINUITY/ETAT_PROJET.md`
2. `PROJECT_CONTINUITY/TASK_BOARD.md`
3. `PROJECT_CONTINUITY/JOURNAL_TRAVAIL.md` (dernières entrées)
4. `PROJECT_CONTINUITY/AGENTS_STATUS.md`

Vérifie ensuite : `git status`, `git log --oneline -10`, `git remote -v`.

Ne recommence aucune tâche marquée **VERIFIED** sans raison (changement de besoin). Ne modifie pas `freedb_zTSUbT3l`. Ne commite pas de secrets.

### État au moment de l’arrêt (checkpoint)
- **Dernier commit local** : `6a65814` (chore: add PROJECT_CONTINUITY checkpoint files). Précédents: `369a2e4`, `15ad129`, …
- **Travail en cours** : continuité posée ; développement Streamlit (org/équipes/projets/tâches/activités/mdp/admin lecture) présent mais fonctionnalités sujet encore incomplètes (documents, notifications UI, permissions fines, affectations UI complètes, etc.).
- **Prochaine tâche prioritaire (suggérée)** : T03 (relire `Seujet.docx` + matrice) puis T04/T05/T10 (durcir permissions côté serveur dans `streamlit_app.py`, compléter écrans clés).
- **Commandes utiles** :
  ```bash
  cd /home/anonymous/Documents/data_base/Examen
  git status
  git log --oneline -5
  python3 -m pytest -q
  ```
- **Blocages connus** : déploiement Streamlit Cloud nécessite action humaine (compte, Secrets `DATABASE_URL`). Accès réseau FreeDB depuis cloud à tester. Pas de push effectué dans ce checkpoint si réseau/auth non vérifié ici — vérifier avant de clore la journée.

### Règle de fin de session
Avant d’arrêter : commit + push si possible, mettre à jour ce fichier (état réel, prochain pas, commits). Ne jamais laisser un travail important non décrit ici.
