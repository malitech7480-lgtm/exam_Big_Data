-- Vérifications MySQL
SELECT TABLE_NAME FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME;

SELECT 'organisation' AS t, COUNT(*) AS n FROM organisation
UNION ALL SELECT 'utilisateur', COUNT(*) FROM utilisateur
UNION ALL SELECT 'equipe', COUNT(*) FROM equipe
UNION ALL SELECT 'projet', COUNT(*) FROM projet
UNION ALL SELECT 'tache', COUNT(*) FROM tache;
