---
noteId: "a5867dd0f98411f19e1eeb5657188fa5"
tags: []

---

# Sécurité

## Principes
- Ne jamais committer `.env`, `.streamlit/secrets.toml`, tokens, sauvegardes ou identifiants.
- Ne jamais modifier la base `freedb_zTSUbT3l` ; seule `freedb_qBrrljLI` est utilisée.
- Appliquer des migrations non destructives (`CREATE TABLE IF NOT EXISTS` uniquement).

## Contrôles implémentés
- **Mots de passe** : hachage Werkzeug, complexité minimale (8 caractères, minuscule, majuscule,
  chiffre), changement/reset soumis à la même politique.
- **Connexion** : verrouillage serveur après 5 échecs sur 15 minutes (verrou 15 minutes),
  journalisation des tentatives (`login_attempt`) et événements d'audit.
- **Sessions** : expiration Streamlit après 8 h, cookies Flask `HttpOnly`/`SameSite`, CSRF
  Flask-WTF, protection XSRF Streamlit activée.
- **RBAC** : contrôles côté serveur dans `services.py` (organisations, équipes, projets, tâches,
  participants, documents, notifications), menus admin masqués aux non-admins.
- **Journal d'audit** : table append-only en pratique, acteur et organisation issus du serveur,
  chaîne SHA-256 (`prev_hash`/`entry_hash`), consultation/export réservés aux administrateurs,
  export CSV lui-même audité.
- **Documents** : liste blanche d'extensions, refus des fichiers exécutables/HTML/SVG/JS,
  vérification des signatures binaires (PDF, PNG, JPEG, GIF, ZIP, DOCX), stockage `LONGBLOB`.
- **XSS** : échappement HTML de toutes les valeurs utilisateur affichées dans les composants HTML.
- **Erreurs** : message générique côté utilisateur, détail uniquement dans les logs serveur
  (`APP_DEBUG=1` pour le développement).

## Configuration de production
- Définir `DATABASE_URL`, `SECRET_KEY`, `ADMIN_PASSWORD`, `DEMO_PASSWORD` via les secrets de
  l'hébergeur.
- `SECRET_KEY` long et aléatoire ; ne pas utiliser la valeur de développement.
- `.streamlit/config.toml` : `enableCORS = true`, `enableXsrfProtection = true`.
- Docker : exécution avec utilisateur non-root `appuser`.

## Hygiène des secrets
- Les identifiants FreeDB, les mots de passe de démonstration et le token GitHub ayant circulé
  dans des échanges ou d'anciens documents doivent être considérés comme exposés et renouvelés.
- `HANDOFF_REPRISE_IA.md` est ignoré par Git et ne contient plus de secrets en clair.
- Un scan des fichiers suivis a été effectué : aucune valeur secrète de `.env` n'est présente
  dans les fichiers versionnés.
