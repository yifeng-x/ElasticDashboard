-- Run after earlier migrations. Unknown historical timestamps stay NULL.

SELECT GROUP_CONCAT(CONCAT('ADD COLUMN ', fields.name, ' BIGINT NULL') SEPARATOR ', ')
INTO @missing FROM (
    SELECT 'created_at' AS name UNION ALL SELECT 'updated_at'
) fields LEFT JOIN information_schema.columns c ON c.table_schema=DATABASE()
    AND c.table_name='jobs' AND c.column_name=fields.name
WHERE c.column_name IS NULL;
SET @ddl=IF(@missing IS NULL,'SELECT 1',CONCAT('ALTER TABLE jobs ',@missing));
PREPARE audit_upgrade FROM @ddl;
EXECUTE audit_upgrade;
DEALLOCATE PREPARE audit_upgrade;

SELECT GROUP_CONCAT(CONCAT('ADD COLUMN ', fields.name, ' BIGINT NULL') SEPARATOR ', ')
INTO @missing FROM (
    SELECT 'created_at' AS name UNION ALL SELECT 'updated_at'
) fields LEFT JOIN information_schema.columns c ON c.table_schema=DATABASE()
    AND c.table_name='elastic_events' AND c.column_name=fields.name
WHERE c.column_name IS NULL;
SET @ddl=IF(@missing IS NULL,'SELECT 1',CONCAT('ALTER TABLE elastic_events ',@missing));
PREPARE audit_upgrade FROM @ddl;
EXECUTE audit_upgrade;
DEALLOCATE PREPARE audit_upgrade;

SELECT GROUP_CONCAT(CONCAT('ADD COLUMN ', fields.name, ' BIGINT NULL') SEPARATOR ', ')
INTO @missing FROM (
    SELECT 'created_at' AS name UNION ALL SELECT 'updated_at'
) fields LEFT JOIN information_schema.columns c ON c.table_schema=DATABASE()
    AND c.table_name='cluster_baselines' AND c.column_name=fields.name
WHERE c.column_name IS NULL;
SET @ddl=IF(@missing IS NULL,'SELECT 1',CONCAT('ALTER TABLE cluster_baselines ',@missing));
PREPARE audit_upgrade FROM @ddl;
EXECUTE audit_upgrade;
DEALLOCATE PREPARE audit_upgrade;
