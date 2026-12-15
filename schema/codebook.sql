-- PostgreSQL. One catalog snapshot per database. Stable codes come from the research files.
BEGIN;
CREATE SCHEMA codebook;
SET LOCAL search_path TO codebook, pg_catalog;

CREATE TABLE taxonomy_tier (
    tier_number integer PRIMARY KEY CHECK (tier_number > 0),
    name text UNIQUE NOT NULL,
    definition text NOT NULL
);

CREATE TABLE taxonomy_domain (
    name text PRIMARY KEY,
    definition text NOT NULL
);

CREATE TABLE label_secondary_level_1 (
    domain_name text NOT NULL REFERENCES taxonomy_domain,
    name text NOT NULL,
    definition text NOT NULL,
    PRIMARY KEY (domain_name, name)
);

CREATE TABLE taxonomy_family (
    name text PRIMARY KEY,
    definition text NOT NULL
);

CREATE TABLE label (
    label_id text PRIMARY KEY,
    name text NOT NULL,
    definition text NOT NULL, -- reviewed reader definition
    source_definition text NOT NULL,
    tier_number integer NOT NULL REFERENCES taxonomy_tier,
    family_name text NOT NULL REFERENCES taxonomy_family,
    domain_name text NOT NULL,
    secondary_level_1_name text NOT NULL,
    secondary_domain text REFERENCES taxonomy_domain,
    parent_id text REFERENCES label DEFERRABLE INITIALLY DEFERRED,
    CHECK (parent_id <> label_id),
    FOREIGN KEY (domain_name, secondary_level_1_name) REFERENCES label_secondary_level_1
);

CREATE TABLE metric_secondary_family_1 (
    family_code text PRIMARY KEY,
    name text UNIQUE NOT NULL,
    definition text NOT NULL
);

CREATE TABLE metric_secondary_family_2 (
    name text PRIMARY KEY
);

CREATE TABLE metric (
    metric_code text PRIMARY KEY,
    framework_number integer NOT NULL UNIQUE,
    name text NOT NULL,
    definition text NOT NULL,
    source_definition text NOT NULL,
    secondary_family_1_code text REFERENCES metric_secondary_family_1, -- CTI is a standalone composite
    secondary_family_2_name text NOT NULL REFERENCES metric_secondary_family_2,
    cti_tier text, -- framework designation, independent of taxonomy_tier
    direction text,
    score_range text
);

CREATE TABLE measurement_level (
    name text PRIMARY KEY
);

CREATE TABLE metric_level (
    metric_code text NOT NULL REFERENCES metric,
    level_name text NOT NULL REFERENCES measurement_level,
    PRIMARY KEY (metric_code, level_name)
);

CREATE TABLE label_level (
    label_id text NOT NULL REFERENCES label,
    level_name text NOT NULL REFERENCES measurement_level,
    role text NOT NULL,
    mode text NOT NULL,
    evidence text,
    PRIMARY KEY (label_id, level_name)
);

CREATE TABLE label_alias (
    label_id text NOT NULL REFERENCES label,
    alias text NOT NULL,
    PRIMARY KEY (label_id, alias)
);

CREATE TABLE label_confusable (
    label_id text NOT NULL REFERENCES label,
    other_label_id text NOT NULL REFERENCES label,
    PRIMARY KEY (label_id, other_label_id),
    CHECK (other_label_id <> label_id)
);

CREATE TABLE label_example (
    label_id text NOT NULL REFERENCES label,
    position integer NOT NULL CHECK (position > 0),
    passage text NOT NULL,
    source text,
    unit text,
    modality text,
    news_category text,
    char_start integer,
    char_end integer,
    span_text text,
    PRIMARY KEY (label_id, position),
    CHECK ((char_start IS NULL) = (char_end IS NULL)),
    CHECK (char_start >= 0 AND char_end >= char_start AND char_end <= char_length(passage)),
    CHECK (span_text IS NULL OR (char_start IS NOT NULL AND
        span_text = substring(passage FROM char_start + 1 FOR char_end - char_start)))
);

CREATE TABLE reference_work (
    ref_id text PRIMARY KEY,
    citation text NOT NULL,
    url text
);

CREATE TABLE label_citation (
    label_id text NOT NULL REFERENCES label,
    position integer NOT NULL,
    ref_id text NOT NULL REFERENCES reference_work,
    locator text,
    quotation text,
    note text,
    PRIMARY KEY (label_id, position)
);

CREATE TABLE metric_citation (
    metric_code text NOT NULL REFERENCES metric,
    position integer NOT NULL,
    ref_id text NOT NULL REFERENCES reference_work,
    PRIMARY KEY (metric_code, position)
);

CREATE TABLE metric_section (
    metric_code text NOT NULL REFERENCES metric,
    section_key text NOT NULL,
    body_markdown text NOT NULL,
    PRIMARY KEY (metric_code, section_key)
);

-- Preserve every spreadsheet row. NULL denotes an unscored dimension.
CREATE DOMAIN similarity_score AS numeric CHECK (VALUE BETWEEN 0 AND 1);
CREATE TABLE label_metric_score (
    label_id text NOT NULL REFERENCES label,
    metric_code text NOT NULL REFERENCES metric,
    score similarity_score NOT NULL,
    confirmed_on_reading boolean NOT NULL,
    declared_in_framework boolean NOT NULL,
    score_definition similarity_score,
    score_content similarity_score,
    score_research similarity_score,
    score_intent similarity_score,
    score_limits similarity_score,
    score_method similarity_score,
    score_outcome similarity_score,
    PRIMARY KEY (label_id, metric_code)
);

-- Framework evidence can exist independently of spreadsheet membership.
CREATE TABLE mapping_basis (
    basis text PRIMARY KEY,
    description text NOT NULL
);
CREATE TABLE framework_mapping (
    label_id text NOT NULL REFERENCES label,
    metric_code text NOT NULL REFERENCES metric,
    basis text NOT NULL REFERENCES mapping_basis,
    is_primary boolean NOT NULL,
    note text,
    PRIMARY KEY (label_id, metric_code, basis)
);
CREATE UNIQUE INDEX framework_primary_basis ON framework_mapping (label_id, metric_code)
    WHERE is_primary;

-- IRR and ACI have framework-wide applicability with different units.
CREATE TABLE universal_metric (
    metric_code text PRIMARY KEY REFERENCES metric,
    level_name text NOT NULL REFERENCES measurement_level,
    description text NOT NULL
);

CREATE VIEW ranked_label_metric AS
SELECT label_id, metric_code, score,
    row_number() OVER (PARTITION BY label_id ORDER BY score DESC, metric_code) AS rank_for_label,
    row_number() OVER (PARTITION BY metric_code ORDER BY score DESC, label_id) AS rank_for_metric
FROM label_metric_score;

-- A reviewed assignment can classify a metric independently of any scored label.
CREATE TABLE metric_reviewed_grouping (
    metric_code text NOT NULL REFERENCES metric,
    tier_number integer NOT NULL REFERENCES taxonomy_tier,
    domain_name text NOT NULL REFERENCES taxonomy_domain,
    family_name text NOT NULL REFERENCES taxonomy_family,
    PRIMARY KEY (metric_code, tier_number, domain_name, family_name)
);

-- Preserve observed combinations. Independent joins on each axis could invent triples.
CREATE VIEW metric_grouping AS
SELECT s.metric_code, l.tier_number, l.domain_name, l.family_name
FROM label_metric_score s JOIN label l USING (label_id)
UNION
SELECT metric_code, tier_number, domain_name, family_name FROM metric_reviewed_grouping;

-- Includes every catalog entry. Missing metric classifications are visible as NULL.
CREATE VIEW catalog_grouping AS
SELECT 'label' AS entry_kind, label_id AS entry_id, tier_number, domain_name, family_name
FROM label
UNION ALL
SELECT 'metric', m.metric_code, g.tier_number, g.domain_name, g.family_name
FROM metric m LEFT JOIN metric_grouping g USING (metric_code);

CREATE VIEW family_domain_matrix AS
SELECT f.name AS family_name, d.name AS domain_name,
    count(DISTINCT g.entry_id) FILTER (WHERE g.entry_kind = 'label') AS label_count,
    count(DISTINCT g.entry_id) FILTER (WHERE g.entry_kind = 'metric') AS metric_count
FROM taxonomy_family f CROSS JOIN taxonomy_domain d
LEFT JOIN catalog_grouping g ON g.family_name = f.name AND g.domain_name = d.name
GROUP BY f.name, d.name;

-- Counts here describe scored label-metric pairs.
CREATE VIEW family_metric_secondary_family_1 AS
SELECT l.family_name, m.secondary_family_1_code,
    count(DISTINCT l.label_id) AS label_count,
    count(DISTINCT m.metric_code) AS metric_count,
    count(*) AS pair_count
FROM label_metric_score s
JOIN label l USING (label_id)
JOIN metric m USING (metric_code)
GROUP BY l.family_name, m.secondary_family_1_code;

COMMIT;
