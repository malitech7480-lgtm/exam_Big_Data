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

### État au moment de l’arrêt (checkpoint 2026-03-13)
- **Dernier commit local attendu après ce tour** : à créer (modifs `streamlit_app.py`, `PROJECT_CONTINUITY/*`). Vérifier avec `git log --oneline -3`.
- **Travail fait ce tour** : membres d’équipe (ajout + liste), affectations tâches (ajout + liste), page Notifications (lecture + marquer lues), tests `pytest` OK (4 passed).
- **Prochaine tâche prioritaire (suggérée)** : T03 (confronter `Seujet.docx` + `MATRICE_CONFORMITE_SUJET.md`), puis T08 (documents upload/list/download), T10 (permissions/filtrage par organisation côté Streamlit), T11 (tests élargis).
- **Commandes utiles** :
  ```bash
  cd /home/anonymous/Documents/data_base/Examen
  git status
  git log --oneline -5
  python3 -m pytest -q
  ```
- **Blocages connus** : déploiement Streamlit Cloud = action humaine (Secrets `DATABASE_URL`). Documents sur disque local non adaptés au cloud sans stockage persistant — à concevoir.

### Règle de fin de session
Avant d’arrêter : commit + push si possible, mettre à jour ce fichier (état réel, prochain pas, commits). Ne jamais laisser un travail important non décrit ici.
