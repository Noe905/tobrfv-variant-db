-- Esquema de tobrfv-variant-db
-- Tres tablas: samples (muestras), variants (variantes únicas), calls (unión)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS samples (
    sample_id       TEXT PRIMARY KEY,
    bioproject      TEXT NOT NULL,
    run             TEXT,
    biosample       TEXT,
    platform        TEXT,
    country         TEXT,
    collection_date TEXT
);

CREATE TABLE IF NOT EXISTS variants (
    variant_id   INTEGER PRIMARY KEY,
    chrom        TEXT    NOT NULL,
    position     INTEGER NOT NULL,
    ref          TEXT    NOT NULL,
    alt          TEXT    NOT NULL,
    var_type     TEXT,              -- SNV, insertion, deletion
    feature_id   TEXT,
    gene         TEXT,
    feature_type TEXT,
    effect_basic TEXT,              -- synonymous_snv, nonsynonymous_snv, ...
    aa_change    TEXT,              -- p126:L202L
    UNIQUE (chrom, position, ref, alt)
);

CREATE TABLE IF NOT EXISTS calls (
    call_id    INTEGER PRIMARY KEY,
    sample_id  TEXT    NOT NULL REFERENCES samples(sample_id),
    variant_id INTEGER NOT NULL REFERENCES variants(variant_id),
    qual       REAL,
    filter     TEXT,
    depth      INTEGER,             -- extraido de DP= en INFO
    info       TEXT,
    UNIQUE (sample_id, variant_id)
);

CREATE INDEX IF NOT EXISTS idx_variants_position ON variants(position);
CREATE INDEX IF NOT EXISTS idx_variants_gene     ON variants(gene);
CREATE INDEX IF NOT EXISTS idx_calls_sample      ON calls(sample_id);
CREATE INDEX IF NOT EXISTS idx_calls_variant     ON calls(variant_id);
