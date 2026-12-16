---
noteId: "a3b51930f98411f19e1eeb5657188fa5"
tags: []

---

# Rapport d'audit applicatif et sécurité

- **Date** : 2026-12-16
- **Périmètre** : `streamlit_app.py`, `services.py`, `app/`, `scripts/`, schémas SQL,
  configuration Streamlit/Docker, tests.
- **Référence** : `LIVRABLES_BD1/00_AUDIT/AUDIT_INITIAL.md` (audit initial du 2026-12-13).

## 1. Constats initiaux et corrections apportées

| Constat | Risque | Correction |
|---|---|---|
| Aucun journal d'audit | Non-traçabilité des actions sensibles | Table `audit_log`, service `audit_event`, chaîne SHA-256, page admin, export CSV journalisé |
| Tentatives de connexion non limitées | Force brute | Table `login_attempt`, verrouillage serveur 5 échecs / 15 min, audit `LOGIN_FAILED`/`LOGIN_BLOCKED` |
| Mots de passe peu contrôlés | Comptes faibles | `validate_password` (8+, minuscule, majuscule, chiffre) côté Streamlit, Flask et admin CLI |
| Uploads acceptés trop largement | Fichiers actifs/HTML/SVG | Liste blanche `ALLOWED_EXTENSIONS` + vérification des signatures binaires |
| Contenus utilisateur injectés en HTML | XSS stocké | `html.escape` sur KPI, badges, en-têtes, hero, sidebar |
| Erreurs techniques affichées | Fuite d'information | Messages génériques sauf `APP_DEBUG=1`, journalisation serveur |
| `enableCORS=false` | Configuration permissive | `enableCORS=true`, `enableXsrfProtection=true` |
| Secrets dans `HANDOFF_REPRISE_IA.md` | Fuite de secrets | Fichier nettoyé et ajouté au `.gitignore` |
| Validation MIME non maîtrisée | Incohérence de stockage | MIME deviné par `mimetypes`, extension contrôlée |

## 2. Contrôles en place

- **Authentification** : mots de passe hachés (Werkzeug), verrouillage temporaire, expiration de
  session Streamlit après 8 h, audit des succès/échecs/blocages.
- **Autorisations** : RBAC et isolation multi-organisations contrôlés dans `services.py` et
  appliqués côté serveur avant chaque action Streamlit/Flask.
- **Journal d'audit** : acteur issu de la session serveur (jamais du client), horodatage UTC,
  métadonnées de requête (IP, user-agent, request-id), chaîne d'intégrité vérifiable.
- **Documents** : stockage en base (`document_blob`), liste blanche d'extensions, signatures
  magiques, limite de taille configurée (20 Mo).
- **Erreurs et logs** : détails techniques non renvoyés à l'utilisateur, pas de secrets logués.
- **En-têtes et cookies Flask** : CSP, `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, cookies `HttpOnly`/`SameSite`, CSRF Flask-WTF.

## 3. Risques résiduels / points de vigilance
- Le déploiement public n'a pas pu être vérifié (URL derrière authentification Streamlit Cloud).
- Les secrets ayant circulé dans le chat ou d'anciens documents doivent être renouvelés.
- La base MySQL de test dédiée manque pour exécuter les tests d'intégration MySQL.
- Le stockage de fichiers locaux reste supporté pour d'anciens documents ; en production,
  privilégier `document_blob` en base.

## 4. Conclusion
Les vulnérabilités applicatives identifiées dans le périmètre ont été corrigées et couvertes par
des tests automatisés (`tests/test_audit.py`). La traçabilité des actions sensibles est
opérationnelle sur la base réelle. Les points bloquants restants sont externes (accès hébergeur,
rotation des secrets, base de test MySQL).
