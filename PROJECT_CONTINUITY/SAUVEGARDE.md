---
noteId: "c30a7d20f76811f196983b9fb0ce4c21"
tags: []

---

# Sauvegarde et restauration (guide opérationnel)

## Code et documentation (non secrète)
- **Git** : dépôt principal sur GitHub `malitech7480-lgtm/exam_Big_Data.git`, branche `main`.
- Sauvegarde = commits réguliers + `git push origin main` quand le réseau et l’auth le permettent.
- Vérifier : `git status`, `git log --oneline -5`, `git fetch origin && git log --oneline origin/main -5`.

## Secrets
- Ne jamais committer `.env`. Conserver localement une copie sécurisée hors dépôt si nécessaire (attention aux accès).
- Sur Streamlit Cloud / Render : secrets `DATABASE_URL` et `SECRET_KEY` dans l’interface ;
  ne jamais les écrire dans un fichier versionné.
- Le mot de passe admin historique a été rotaté le 2026-12-14 ; ne pas réutiliser les anciennes valeurs.

## Base MySQL (FreeDB — projet)
- Base : `freedb_qBrrljLI` (ne pas toucher `freedb_zTSUbT3l`).
- Avant migrations risquées : exporter (si possible) avec `mysqldump` vers un fichier local hors dépôt, puis vérifier le fichier.
- Aucune procédure destructive automatique dans ce projet.

## Reprise après interruption
1. Lire `REPRISE_DEMAIN.md`.
2. `git pull` (si remote à jour) ou continuer depuis l’état local documenté.
3. Recréer `.env` localement si manquant (modèle `.env.example`).
4. Relancer `python3 -m pytest -q` pour repère rapide.

## Intégrité
- Un commit = un état traçable. En cas de doute, créer un commit de “checkpoint” avec message clair même si travail partiel, en décrivant l’état dans `JOURNAL_TRAVAIL.md` et `REPRISE_DEMAIN.md`.
