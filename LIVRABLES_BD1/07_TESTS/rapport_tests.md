# Rapport de tests

## Tests automatisés (à exécuter)
Commande :
```bash
cd /home/anonymous/Documents/data_base/Examen
pytest -q
```

## État actuel
- Aucun test pytest implémenté dans cette itération (squelette app livré).  
- Tests recommandés : login, protection routes, création projet/tâche (intégration) avec base de test.

## Tests manuels suggérés
1. Lancer app avec SQLite ou Postgres local.
2. Créer admin via `scripts/create_admin.py`.
3. Se connecter, vérifier dashboard.
4. Vérifier redirection si non connecté.

> Mettre à jour ce rapport après exécution réelle (`pytest`, navigation).
