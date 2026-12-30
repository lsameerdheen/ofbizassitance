-- Runs once on first PostgreSQL container initialization (/docker-entrypoint-initdb.d).
-- Creates OFBiz databases UTF8 from template0 and grants ALL to the ofbiz role (skill 3.1).
\set ON_ERROR_STOP on

SELECT 'CREATE DATABASE ofbizolap WITH OWNER ofbiz ENCODING ''UTF8'' TEMPLATE template0'
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'ofbizolap')\gexec

SELECT 'CREATE DATABASE ofbiztenant WITH OWNER ofbiz ENCODING ''UTF8'' TEMPLATE template0'
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'ofbiztenant')\gexec

GRANT ALL PRIVILEGES ON DATABASE ofbiz TO ofbiz;
GRANT ALL PRIVILEGES ON DATABASE ofbizolap TO ofbiz;
GRANT ALL PRIVILEGES ON DATABASE ofbiztenant TO ofbiz;
