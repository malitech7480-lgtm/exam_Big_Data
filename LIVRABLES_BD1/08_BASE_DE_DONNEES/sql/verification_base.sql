-- Vérifications post-déploiement (exécuter après import)
-- 1) Lister tables
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;

-- 2) Compter enregistrements clés
SELECT 'organisation' AS t, COUNT(*) FROM organisation
UNION ALL SELECT 'utilisateur', COUNT(*) FROM utilisateur
UNION ALL SELECT 'equipe', COUNT(*) FROM equipe
UNION ALL SELECT 'projet', COUNT(*) FROM projet
UNION ALL SELECT 'tache', COUNT(*) FROM tache
UNION ALL SELECT 'activite', COUNT(*) FROM activite
UNION ALL SELECT 'document', COUNT(*) FROM document
UNION ALL SELECT 'notification', COUNT(*) FROM notification;

-- 3) Vérifier contraintes FK (exemple: tâches sans projet invalide impossible si FK OK)
-- 4) Tester une requête avancée A01
SELECT t.id_tache, t.titre, t.statut, t.date_fin_prevue
FROM tache t
WHERE t.statut <> 'TERMINE' AND t.date_fin_prevue < CURRENT_DATE;
