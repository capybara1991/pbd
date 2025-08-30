\set ON_ERROR_STOP on

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='app_admin') THEN
    CREATE ROLE app_admin LOGIN PASSWORD 'app_admin_pass' CREATEDB CREATEROLE;
  ELSE
    -- на случай, если уже создан без нужных атрибутов
    ALTER ROLE app_admin CREATEDB CREATEROLE;
  END IF;
END$$;

SELECT 'CREATE DATABASE gym OWNER app_admin'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'gym') \gexec
