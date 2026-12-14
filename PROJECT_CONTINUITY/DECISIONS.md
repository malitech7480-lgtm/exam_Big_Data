---
noteId: "4c7d1000f76811f196983b9fb0ce4c21"
tags: []

---

# Décisions techniques (archivées)

| Date | Décision | Contexte | Alternatives rejetées (bref) |
|------|----------|----------|------------------------------|
| 2026-03 | Cible démo prioritaire = Streamlit (`streamlit_app.py`) + Flask conservé | Demande utilisateur, déploiement Cloud plus simple possible | Supprimer Flask (rejeté : travail existant) |
| 2026-03 | MySQL dédié `freedb_qBrrljLI`, jamais `freedb_zTSUbT3l` | Directive projet | Réinitialiser base (rejeté) |
| 2026-03 | Mots de passe via Werkzeug hash | Cohérent modèles Flask | Texte clair (rejeté) |
| 2026-03 | Continuité via dossier `PROJECT_CONTINUITY/` + commits Git | Demande “sauvegarde permanente / reprise demain” | Mémoire seule (rejeté) |
