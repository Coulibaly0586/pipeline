// Connexion PostgreSQL — le host "postgres" est résolu par le DNS
// interne de Docker (127.0.0.11) sur le réseau "internal".
module.exports = ({ env }) => ({
  connection: {
    client: "postgres",
    connection: {
      host: env("DATABASE_HOST", "postgres"),
      port: env.int("DATABASE_PORT", 5432),
      database: env("DATABASE_NAME", "nourri"),
      user: env("DATABASE_USERNAME", "nourri"),
      password: env("DATABASE_PASSWORD", "nourri"),
      ssl: env.bool("DATABASE_SSL", false),
    },
    pool: { min: 0, max: 10 },
    acquireConnectionTimeout: env.int("DATABASE_CONNECTION_TIMEOUT", 60000),
  },
});
