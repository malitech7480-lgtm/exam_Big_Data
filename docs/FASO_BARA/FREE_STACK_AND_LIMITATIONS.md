---
noteId: "76ffbaa3f9af11f19e1eeb5657188fa5"
tags: []

---

# Stack gratuite & limites

## Stack utilisée (gratuite/open source)
- Python, Streamlit, SQLAlchemy, PyMySQL, Plotly, Pandas, pytest.
- MySQL (FreeDB) — contrainte: pas de base `_test` dédiée accessible pour intégration CI réelle.
- GitHub + GitHub Actions (CI). 
- Streamlit Community Cloud (hébergement public, accès owner requis pour secrets/logs).

## Limites réelles
- Disponibilité/veille/ressources Streamlit Community Cloud non garanties.
- Pas de stockage fichiers persistant local fiable en cloud éphémère => documents en BDD (`document_blob`).
- Pas d'email transactionnel configuré => récupération mot de passe non implémentée.
- Pas de facturation/paiement réel.
- Rotation secrets exposés historiquement nécessite action propriétaire.

## Services non ajoutés
Redis, S3, Stripe, service email: non intégrés (inutile/nécessite comptes/risques). Alternative: rester sur stack actuelle.
