# Hyplate Codebook Registry

Hyplate Codebook Registry is the planned authoritative record of Hyplate's labels, metrics and scoring rules. Git history will let a reviewer trace a definition back to a specific change and reproduce which rules applied to an earlier score. Consumers will be able to use a versioned snapshot locally without a running database service.

## Current snapshot

The private [schema directory](schema/) preserves the initial design transferred from Hyplate Codebook. See the [taxonomy diagram and mapping rules](schema/taxonomy.md), [PostgreSQL schema](schema/codebook.sql), [SQLModel definitions](schema/models.py), [Python requirements](schema/requirements.txt) and [taxonomy and relationship scores](schema/codebook-taxonomy-scores.csv).

These files are design references pending review. The CSV describes label–metric relationships. It contains no article-level scores. The transfer did not create a database, run the models or publish a registry release.

## What belongs here

- Stable identifiers, names, definitions, categories, annotation boundaries, exclusions, examples and citations for each label.
- Metric formulas, units, denominators, applicable media, required evidence, thresholds, limitations and validation status.
- Relationships between labels and metrics, including rationale, provenance and unresolved mappings.
- Reference examples with expected results, version history, deprecations and migration guidance.

The starting references include the Codebook v2 label overview, the v3.1 research framework of 95 proposed metrics, the draft set of 28 detailed definitions and their crosswalk. A research proposal does not establish a validated measure. Reconcile identifiers and document conflicts before adopting a definition.

## Proposed change process

1. Propose a focused change with its source, rationale and affected identifiers. Retain retired identifiers for historical results.
2. Check record structure, references and applicability. Small Python reference calculations would rerun affected examples on each change and show previous and proposed scores together.
3. Ask Codebook to review annotation meaning and Metrics to check numerical behaviour. Record the effect on existing annotations, models and published analyses.
4. After review, tag a release with compatibility notes. Consumers should record the registry version and commit used for each result.

JSON is the proposed editable format. Excel could support bulk review and SQLite could provide a portable queryable snapshot. File formats and automation remain open for review.

## Responsibilities

Hyplate Codebook Registry maintains the versioned records and reference results. [Hyplate Codebook](https://github.com/hyplate/hyplate-codebook) stewards the annotation guidance and presents the methodology on the documentation site. [Hyplate Metrics](https://github.com/hyplate/hyplate-metrics) owns the Python library and checks its output against the reference results.

Annotator and Intelligence would pin compatible releases for annotation and model work. Operational records, article collections, private evaluation labels, model weights and credentials belong outside this repository.
