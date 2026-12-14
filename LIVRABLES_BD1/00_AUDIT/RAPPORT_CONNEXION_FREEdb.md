# Rapport connexion FreeDB (MySQL) — état au 2026-12-14

## Base dédiée au projet
- Hôte : `sql.freedb.tech`, port `3306`.
- Base : `freedb_qBrrljLI` (base dédiée au projet).
- Identifiants : uniquement dans `.env` local, jamais versionnés ni recopiés dans les rapports.
- Connexion SQLAlchemy/PyMySQL vérifiée.
- **12 tables** projet : `organisation`, `utilisateur`, `equipe`, `equipe_membre`, `projet`,
  `projet_utilisateur`, `tache`, `tache_assignee`, `activite`, `document`, `document_blob`,
  `notification`.

## Ancienne base découverte
- `freedb_zTSUbT3l` contenait des tables d’un autre domaine.
- Elle n’a **pas** été modifiée ni utilisée pour le projet.
- Le script `schema_mysql.sql` contient des `DROP TABLE` : il ne doit jamais être lancé sur une
  base existante sans sauvegarde et autorisation explicite.

## Incidents / précautions
- Le mot de passe admin applicatif historique a été rotaté.
- Les secrets base de données ne doivent apparaître ni dans les rapports, ni dans Git, ni dans
  les journaux.
- La connectivité MySQL depuis un hébergeur (Streamlit Cloud/Render) reste à vérifier lors du
  déploiement.
