-- 1) Групповая роль (NOLOGIN)
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'analytic') THEN
    CREATE ROLE analytic NOLOGIN;
  END IF;
END$$;

-- 2) Права только на чтение (и дефолтные привилегии на будущее)
GRANT USAGE  ON SCHEMA public TO analytic;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytic;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO analytic;

-- 3) Пользователи из переменной окружения ANALYST_NAMES
-- Flyway подставит строку вместо ${analyst_names}, например "alice,bob,charlie"
DO $$
DECLARE
  v_user text;
BEGIN
  FOREACH v_user IN ARRAY string_to_array('${analyst_names}', ',')
  LOOP
    v_user := trim(v_user);
    IF v_user IS NULL OR v_user = '' THEN CONTINUE; END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = v_user) THEN
      EXECUTE format(
        'CREATE ROLE %I LOGIN PASSWORD %L IN ROLE analytic',
        v_user, v_user || '_123'
      );
    END IF;
  END LOOP;
END$$;
