# Sauvegarde et restauration (PostgreSQL / FreeDB)

## Sauvegarde (ne pas inclure d’identifiants en clair dans les docs partagées)
Utiliser `pg_dump` avec la variable d’environnement `DATABASE_URL` ou les paramètres fournis localement.

Exemple (local) :
```bash
pg_dump "$DATABASE_URL" --no-owner --no-privileges -F p -f sauvegarde_plateforme_$(date +%Y%m%d).sql
```

## Restauration
```bash
psql "$DATABASE_URL" -f sauvegarde_plateforme_YYYYMMDD.sql
```

## Limites FreeDB (gratuit) — à vérifier dans votre compte
- Espace de stockage limité.
- Connexions limitées / éventuelles pauses d’inactivité selon politique du service.
- **Recommandation** : conserver systématiquement une copie locale des dumps et des scripts SQL du dépôt.

## Avertissement
Ne pas exécuter de `DROP DATABASE` / `DROP SCHEMA` en production sans autorisation explicite.