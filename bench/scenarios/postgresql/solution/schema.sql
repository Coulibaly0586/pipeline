-- Le schéma de Mémo, et 1 000 notes de démonstration
CREATE TABLE IF NOT EXISTS notes (
  id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  texte    text        NOT NULL CHECK (length(texte) BETWEEN 1 AND 500),
  cree_le  timestamptz NOT NULL DEFAULT now()
);
INSERT INTO notes (texte) SELECT 'note ' || n FROM generate_series(1, 1000) AS n;
