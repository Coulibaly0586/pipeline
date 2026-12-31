-- Les rôles de Mémo, au moindre privilège. Rejouable ; les mots de passe viennent de .env :
--   psql -v mdp_app="$MEMO_APP_PASSWORD" -v mdp_lecture="$MEMO_LECTURE_PASSWORD" < roles.sql
SELECT format('CREATE ROLE %I LOGIN', r) FROM unnest(ARRAY['memo_app', 'memo_lecture']) AS r
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) \gexec

ALTER ROLE memo_app PASSWORD :'mdp_app' CONNECTION LIMIT 20;
ALTER ROLE memo_lecture PASSWORD :'mdp_lecture';
ALTER ROLE memo_lecture SET statement_timeout = '30s';

GRANT CONNECT ON DATABASE memo TO memo_app, memo_lecture;
GRANT USAGE ON SCHEMA public TO memo_app, memo_lecture;
GRANT SELECT, INSERT, UPDATE, DELETE ON notes TO memo_app;
GRANT USAGE ON SEQUENCE notes_id_seq TO memo_app;
GRANT SELECT ON notes TO memo_lecture;
