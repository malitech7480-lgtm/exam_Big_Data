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
| 2026-12-14 | Documents persistés en base (`document_blob`) | Disque éphémère Streamlit Cloud/Render | Fichiers locaux seuls (perte au redéploiement) |
| 2026-12-14 | Normalisation `mysql://` → `mysql+pymysql://` dans `services.py` | URI FreeDB souvent sans pilote | Dupliquer la logique dans chaque entrée |
| 2026-12-14 | CSRF Flask-WTF + cookies sécurisés + verrouillage login | Durcissement Flask demandé | Rester sans CSRF (rejeté) |
| 2026-12-14 | Déploiement Docker/Render préparé, URL bloquée par auth externe | Aucun compte cloud accessible | Déclarer un faux déploiement (rejeté) |
| 2026-12-16 | Journal d'audit chaîné SHA-256 en base (`audit_log`) | Traçabilité exigée et vérifiable | Fichiers logs applicatifs (rejeté : non centralisé/altérable) |
| 2026-12-16 | Limitation des connexions stockée en base (`login_attempt`) | Efficace même multi-processus Streamlit | Compteur en session (rejeté : contournable) |
| 2026-12-16 | `enableCORS=true` + XSRF activé | Avertissement Streamlit et durcissement | Laisser CORS désactivé (rejeté) |
