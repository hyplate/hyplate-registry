"""Typed Codebook catalog for PostgreSQL. Importing this module performs no I/O."""
from decimal import Decimal
from pathlib import Path
import re

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Index, MetaData, Numeric, Text, text
from sqlalchemy.dialects.postgresql import DOMAIN
from sqlalchemy.engine import Connection
from sqlalchemy.schema import CreateSchema
from sqlmodel import Field, SQLModel


class CodebookModel(SQLModel):
    metadata = MetaData(schema="codebook")


score_type = DOMAIN("similarity_score", Numeric, schema="codebook", check="VALUE BETWEEN 0 AND 1")


class TaxonomyTier(CodebookModel, table=True):
    __tablename__ = "taxonomy_tier"
    __table_args__ = (
        CheckConstraint("tier_number > 0"),
    )

    tier_number: int = Field(primary_key=True, sa_column_kwargs={"autoincrement": False})
    name: str = Field(unique=True, sa_type=Text)
    definition: str = Field(sa_type=Text)


class TaxonomyDomain(CodebookModel, table=True):
    __tablename__ = "taxonomy_domain"

    name: str = Field(primary_key=True, sa_type=Text)
    definition: str = Field(sa_type=Text)


class LabelSecondaryLevel1(CodebookModel, table=True):
    __tablename__ = "label_secondary_level_1"

    domain_name: str = Field(primary_key=True, foreign_key="codebook.taxonomy_domain.name", sa_type=Text)
    name: str = Field(primary_key=True, sa_type=Text)
    definition: str = Field(sa_type=Text)


class TaxonomyFamily(CodebookModel, table=True):
    __tablename__ = "taxonomy_family"

    name: str = Field(primary_key=True, sa_type=Text)
    definition: str = Field(sa_type=Text)


class Label(CodebookModel, table=True):
    __tablename__ = "label"
    __table_args__ = (
        ForeignKeyConstraint(["parent_id"], ["codebook.label.label_id"], deferrable=True, initially="DEFERRED"),
        CheckConstraint("parent_id <> label_id"),
        ForeignKeyConstraint(
            ["domain_name", "secondary_level_1_name"],
            ["codebook.label_secondary_level_1.domain_name", "codebook.label_secondary_level_1.name"],
        ),
    )

    label_id: str = Field(primary_key=True, sa_type=Text)
    name: str = Field(sa_type=Text)
    definition: str = Field(sa_type=Text)
    source_definition: str = Field(sa_type=Text)
    tier_number: int = Field(foreign_key="codebook.taxonomy_tier.tier_number")
    family_name: str = Field(foreign_key="codebook.taxonomy_family.name", sa_type=Text)
    domain_name: str = Field(sa_type=Text)
    secondary_level_1_name: str = Field(sa_type=Text)
    secondary_domain: str | None = Field(default=None, foreign_key="codebook.taxonomy_domain.name", sa_type=Text)
    parent_id: str | None = Field(default=None, sa_type=Text)


class MetricSecondaryFamily1(CodebookModel, table=True):
    __tablename__ = "metric_secondary_family_1"

    family_code: str = Field(primary_key=True, sa_type=Text)
    name: str = Field(unique=True, sa_type=Text)
    definition: str = Field(sa_type=Text)


class MetricSecondaryFamily2(CodebookModel, table=True):
    __tablename__ = "metric_secondary_family_2"

    name: str = Field(primary_key=True, sa_type=Text)


class Metric(CodebookModel, table=True):
    __tablename__ = "metric"

    metric_code: str = Field(primary_key=True, sa_type=Text)
    framework_number: int = Field(unique=True)
    name: str = Field(sa_type=Text)
    definition: str = Field(sa_type=Text)
    source_definition: str = Field(sa_type=Text)
    secondary_family_1_code: str | None = Field(default=None, foreign_key="codebook.metric_secondary_family_1.family_code", sa_type=Text)
    secondary_family_2_name: str = Field(foreign_key="codebook.metric_secondary_family_2.name", sa_type=Text)
    cti_tier: str | None = Field(default=None, sa_type=Text)
    direction: str | None = Field(default=None, sa_type=Text)
    score_range: str | None = Field(default=None, sa_type=Text)


class MeasurementLevel(CodebookModel, table=True):
    __tablename__ = "measurement_level"

    name: str = Field(primary_key=True, sa_type=Text)


class MetricLevel(CodebookModel, table=True):
    __tablename__ = "metric_level"

    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    level_name: str = Field(primary_key=True, foreign_key="codebook.measurement_level.name", sa_type=Text)


class LabelLevel(CodebookModel, table=True):
    __tablename__ = "label_level"

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    level_name: str = Field(primary_key=True, foreign_key="codebook.measurement_level.name", sa_type=Text)
    role: str = Field(sa_type=Text)
    mode: str = Field(sa_type=Text)
    evidence: str | None = Field(default=None, sa_type=Text)


class LabelAlias(CodebookModel, table=True):
    __tablename__ = "label_alias"

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    alias: str = Field(primary_key=True, sa_type=Text)


class LabelConfusable(CodebookModel, table=True):
    __tablename__ = "label_confusable"
    __table_args__ = (
        CheckConstraint("other_label_id <> label_id"),
    )

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    other_label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)


class LabelExample(CodebookModel, table=True):
    __tablename__ = "label_example"
    __table_args__ = (
        CheckConstraint("position > 0"),
        CheckConstraint("(char_start IS NULL) = (char_end IS NULL)"),
        CheckConstraint("char_start >= 0 AND char_end >= char_start AND char_end <= char_length(passage)"),
        CheckConstraint("span_text IS NULL OR (char_start IS NOT NULL AND span_text = substring(passage FROM char_start + 1 FOR char_end - char_start))"),
    )

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    position: int = Field(primary_key=True)
    passage: str = Field(sa_type=Text)
    source: str | None = Field(default=None, sa_type=Text)
    unit: str | None = Field(default=None, sa_type=Text)
    modality: str | None = Field(default=None, sa_type=Text)
    news_category: str | None = Field(default=None, sa_type=Text)
    char_start: int | None = Field(default=None)
    char_end: int | None = Field(default=None)
    span_text: str | None = Field(default=None, sa_type=Text)


class ReferenceWork(CodebookModel, table=True):
    __tablename__ = "reference_work"

    ref_id: str = Field(primary_key=True, sa_type=Text)
    citation: str = Field(sa_type=Text)
    url: str | None = Field(default=None, sa_type=Text)


class LabelCitation(CodebookModel, table=True):
    __tablename__ = "label_citation"

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    position: int = Field(primary_key=True)
    ref_id: str = Field(foreign_key="codebook.reference_work.ref_id", sa_type=Text)
    locator: str | None = Field(default=None, sa_type=Text)
    quotation: str | None = Field(default=None, sa_type=Text)
    note: str | None = Field(default=None, sa_type=Text)


class MetricCitation(CodebookModel, table=True):
    __tablename__ = "metric_citation"

    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    position: int = Field(primary_key=True)
    ref_id: str = Field(foreign_key="codebook.reference_work.ref_id", sa_type=Text)


class MetricSection(CodebookModel, table=True):
    __tablename__ = "metric_section"

    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    section_key: str = Field(primary_key=True, sa_type=Text)
    body_markdown: str = Field(sa_type=Text)


class LabelMetricScore(CodebookModel, table=True):
    __tablename__ = "label_metric_score"

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    score: Decimal = Field(sa_type=score_type)
    confirmed_on_reading: bool
    declared_in_framework: bool
    score_definition: Decimal | None = Field(default=None, sa_type=score_type)
    score_content: Decimal | None = Field(default=None, sa_type=score_type)
    score_research: Decimal | None = Field(default=None, sa_type=score_type)
    score_intent: Decimal | None = Field(default=None, sa_type=score_type)
    score_limits: Decimal | None = Field(default=None, sa_type=score_type)
    score_method: Decimal | None = Field(default=None, sa_type=score_type)
    score_outcome: Decimal | None = Field(default=None, sa_type=score_type)


class MappingBasis(CodebookModel, table=True):
    __tablename__ = "mapping_basis"

    basis: str = Field(primary_key=True, sa_type=Text)
    description: str = Field(sa_type=Text)


class FrameworkMapping(CodebookModel, table=True):
    __tablename__ = "framework_mapping"
    __table_args__ = (
        Index("framework_primary_basis", "label_id", "metric_code", unique=True, postgresql_where=text("is_primary")),
    )

    label_id: str = Field(primary_key=True, foreign_key="codebook.label.label_id", sa_type=Text)
    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    basis: str = Field(primary_key=True, foreign_key="codebook.mapping_basis.basis", sa_type=Text)
    is_primary: bool
    note: str | None = Field(default=None, sa_type=Text)


class UniversalMetric(CodebookModel, table=True):
    __tablename__ = "universal_metric"

    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    level_name: str = Field(foreign_key="codebook.measurement_level.name", sa_type=Text)
    description: str = Field(sa_type=Text)


class MetricReviewedGrouping(CodebookModel, table=True):
    __tablename__ = "metric_reviewed_grouping"

    metric_code: str = Field(primary_key=True, foreign_key="codebook.metric.metric_code", sa_type=Text)
    tier_number: int = Field(primary_key=True, foreign_key="codebook.taxonomy_tier.tier_number")
    domain_name: str = Field(primary_key=True, foreign_key="codebook.taxonomy_domain.name", sa_type=Text)
    family_name: str = Field(primary_key=True, foreign_key="codebook.taxonomy_family.name", sa_type=Text)


def create_catalog(connection: Connection) -> None:
    """Install a fresh catalog within the caller's PostgreSQL transaction."""
    connection.execute(CreateSchema("codebook"))
    connection.exec_driver_sql("SET LOCAL search_path TO codebook, pg_catalog")
    CodebookModel.metadata.create_all(connection, checkfirst=False)
    # Reuse the reviewed reporting queries from the companion SQL schema.
    schema_sql = Path(__file__).with_name("codebook.sql").read_text(encoding="utf-8")
    for statement in re.findall(r"^CREATE VIEW .*?;", schema_sql, flags=re.MULTILINE | re.DOTALL):
        connection.exec_driver_sql(statement)
