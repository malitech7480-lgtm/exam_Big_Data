# Guide de déploiement — Streamlit + MySQL

## Objectif
Publier l’application Streamlit avec une URL HTTPS et une base MySQL distante, sans perdre les
documents (stockés dans `document_blob`).

## Pré-requis
- Dépôt GitHub à jour, sans `.env` ni secrets.
- Base MySQL accessible depuis l’hébergeur (FreeDB `freedb_qBrrljLI` ou base dédiée équivalente).
- `SECRET_KEY` fort et `DATABASE_URL` complet (`mysql+pymysql://...`).
- Schéma appliqué : `LIVRABLES_BD1/06_SQL/schema_mysql.sql` sur une base vide, ou
  `migration_document_blob.sql` puis `migration_audit_log.sql` (ou
  `python scripts/migrate_audit_log.py`) sur une base existante.

## Option A — Streamlit Community Cloud
1. Se connecter à Streamlit Community Cloud avec le compte GitHub.
2. Créer une app : dépôt `malitech7480-lgtm/exam_Big_Data`, branche `main`,
   fichier `streamlit_app.py`.
3. Dans **Settings > Secrets**, coller :
   ```toml
   DATABASE_URL = "mysql+pymysql://USER:PASSWORD@HOST:3306/DBNAME?charset=utf8mb4"
   SECRET_KEY = "valeur-forte-aleatoire"
   ```
4. Déployer, puis vérifier `/_stcore/health` et les parcours de connexion.
5. Ne jamais mettre les secrets dans un fichier suivi par Git.

## Option B — Render (Docker)
1. Créer un Web Service depuis le dépôt GitHub, runtime Docker (`Dockerfile` fourni).
2. Utiliser le blueprint `render.yaml` ou configurer manuellement :
   - port `8501` ;
   - health check `/_stcore/health` ;
   - variables `DATABASE_URL`, `SECRET_KEY`, `UPLOAD_FOLDER=/tmp/uploads`.
3. Déployer et vérifier l’URL `https://...onrender.com`.
4. Vérifier la connectivité MySQL (FreeDB peut restreindre les hôtes entrants).

## Option C — Tunnel temporaire (démonstration uniquement)
```bash
streamlit run streamlit_app.py --server.port 8501
# autre terminal, si cloudflared est installé :
cloudflared tunnel --url http://localhost:8501
# ou :
ssh -R 80:localhost:8501 nokey@localhost.run
```
Cette URL est **temporaire** et ne remplace pas un déploiement permanent.

## Variables d’environnement
| Variable | Rôle |
|---|---|
| `DATABASE_URL` | URI MySQL SQLAlchemy (`mysql+pymysql://...`) |
| `SECRET_KEY` | Signature des sessions Flask / sécurité |
| `UPLOAD_FOLDER` | Repli local pour anciens documents (optionnel en prod) |
| `ADMIN_PASSWORD` | Seed/rotation admin uniquement |
| `DEMO_PASSWORD` | Seed des comptes de démonstration uniquement |

## Vérifications post-déploiement
- `GET /_stcore/health` → `ok`.
- Connexion ADMIN, CHEF_PROJET, MEMBRE.
- Isolation : un membre d’une autre organisation ne voit pas les projets/tâches.
- Upload/téléchargement d’un document, puis persistances après redémarrage.
- Changement de mot de passe.
- Absence de secrets dans les logs et le dépôt.

## État actuel (2026-12-16)
Les configurations sont prêtes (`Dockerfile`, `render.yaml`, `Procfile`, `.streamlit/config.toml`),
et la migration audit a été appliquée sur `freedb_qBrrljLI` (14 tables, chaîne d'audit valide).
L'URL publique existante redirige (`303`) vers l'authentification viewer de Streamlit Cloud ;
**la validation publique reste à effectuer depuis un compte autorisé**. Voir
`PROJECT_EXECUTION_STATUS.md`.
