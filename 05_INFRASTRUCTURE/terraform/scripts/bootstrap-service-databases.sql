-- Reference 46 disposable AWS lab: create one PostgreSQL database per DB-backed service.
-- Run manually as the RDS master user against the maintenance database "postgres" AFTER
-- approved Terraform apply and BEFORE expecting ECS tasks to become healthy.
-- No password is stored here: the ECS task definitions read the RDS-managed master
-- secret ARN in Secrets Manager for DB_USERNAME / DB_PASSWORD. Production should use
-- separate roles/secrets per service (Vault reference 43 / HashiCorp lab 58).
\set ON_ERROR_STOP on
SELECT 'CREATE DATABASE orders' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'orders')\gexec
SELECT 'CREATE DATABASE inventory' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'inventory')\gexec
SELECT 'CREATE DATABASE payments' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'payments')\gexec
SELECT 'CREATE DATABASE invoices' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'invoices')\gexec
SELECT 'CREATE DATABASE audit' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'audit')\gexec
SELECT 'CREATE DATABASE notifications' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'notifications')\gexec
SELECT 'CREATE DATABASE analytics' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'analytics')\gexec
