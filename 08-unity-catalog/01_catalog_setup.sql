-- 08 — Unity Catalog setup: catalogs, schemas, volumes, grants
-- Run as a workspace admin. Replace <group> and <you> with real names.

-- A catalog per environment keeps dev and prod data apart
CREATE CATALOG IF NOT EXISTS learning_dev COMMENT 'Learning workspace — dev';
CREATE CATALOG IF NOT EXISTS learning_prod COMMENT 'Learning workspace — prod';

-- Schemas inside the catalog
CREATE SCHEMA IF NOT EXISTS learning_dev.bronze;
CREATE SCHEMA IF NOT EXISTS learning_dev.silver;
CREATE SCHEMA IF NOT EXISTS learning_dev.gold;

-- A volume for landing files (replaces DBFS /FileStore for governed data)
CREATE VOLUME IF NOT EXISTS learning_dev.bronze.landing
COMMENT 'Raw files land here (Auto Loader watches this)';

-- Grants: readers can read gold, writers can write silver, nobody touches bronze directly
GRANT USE CATALOG ON CATALOG learning_dev TO `<group>-analysts`;
GRANT USE SCHEMA ON SCHEMA learning_dev.gold TO `<group>-analysts`;
GRANT SELECT ON SCHEMA learning_dev.gold TO `<group>-analysts`;

GRANT USE CATALOG ON CATALOG learning_dev TO `<group>-engineers`;
GRANT ALL PRIVILEGES ON SCHEMA learning_dev.silver TO `<group>-engineers`;
GRANT ALL PRIVILEGES ON SCHEMA learning_dev.bronze TO `<group>-engineers`;

-- Inspect what exists (works for any user with USE CATALOG)
SELECT * FROM learning_dev.information_schema.schemata;
SELECT table_catalog, table_schema, table_name, table_type
FROM learning_dev.information_schema.tables;
SHOW GRANTS ON SCHEMA learning_dev.gold;
