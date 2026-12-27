CREATE EXTENSION IF NOT EXISTS vector;

-- One row per scheme: the facts plus the simple filter rules.
CREATE TABLE IF NOT EXISTS schemes (
    id           SERIAL PRIMARY KEY,
    name         TEXT UNIQUE NOT NULL,
    ministry     TEXT,
    benefits     TEXT,
    eligibility  TEXT,
    documents    TEXT,
    how_to_apply TEXT,
    source_url   TEXT NOT NULL,
    date_checked DATE NOT NULL,
    min_age      INT,     -- NULL = no lower limit
    max_age      INT,     -- NULL = no upper limit
    states       TEXT[]   -- NULL = all of India
);

-- Many chunks per scheme, each with its embedding.
CREATE TABLE IF NOT EXISTS chunks (
    id          SERIAL PRIMARY KEY,
    scheme_id   INT NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    chunk_index INT NOT NULL,
    content     TEXT NOT NULL,
    embedding   VECTOR(768) NOT NULL
);
-- No vector index on purpose: with a few hundred chunks an exact scan is fast
-- and never misses results after filtering. Add HNSW if you reach ~100k chunks.
