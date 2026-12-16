---
noteId: "ae6e75b0f98411f19e1eeb5657188fa5"
tags: []

---

# Guide administrateur

## Gestion des utilisateurs
Menu **Utilisateurs** (visible uniquement pour le rôle `ADMIN`) : création, modification du rôle,
activation/désactivation, réinitialisation du mot de passe. Toutes ces actions sont auditées.

## Journal d'audit
Menu **Journal d'audit** :
- Filtres par période, catégorie, action, statut, organisation, utilisateur, entité.
- Pagination des événements.
- **Export CSV** : l'export est lui-même enregistré dans le journal.
- **Vérifier la chaîne** : contrôle l'intégrité SHA-256 de tous les événements et indique le
  premier événement rompu le cas échéant.

## Sécurité opérationnelle
- Ne jamais committer `.env`, `.streamlit/secrets.toml` ou des sauvegardes.
- Faire tourner `SECRET_KEY`, `ADMIN_PASSWORD`, `DEMO_PASSWORD` et le mot de passe MySQL s'ils
  ont été exposés.
- Appliquer uniquement des migrations non destructives sur la base de production.
- Ne jamais exécuter de `DROP`/reset sur la base distante sans accord explicite.

## Scripts utiles
```bash
python scripts/migrate_audit_log.py    # migration idempotente audit/login_attempt
python scripts/verify_sql_queries.py   # contrôle lecture seule
python scripts/seed_demo.py            # seed demo (usage contrôlé)
```
