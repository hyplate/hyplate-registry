"""SQLModel models for the metric / label research registry.

Metric and Label sit at the centre. Each links many-to-many to Tier, Domain,
Family and Bibliography, and Metric links many-to-many to Label. Bibliography
also links directly to Tier, Domain and Family.

Every many-to-many relationship goes through its own link (junction) table,
and every link table carries:
    score   cosine similarity (0 to 1) between the two records it links
    source  'manual' (a researcher linked it) or 'computed' (the pipeline did)

Only direct links are stored. A metric or label also inherits the
bibliographies of the tiers, domains and families it is linked to; that is
worked out when reading (see schemas.py), not stored here.

IDs are text slugs built from the name (title for bibliography), e.g.
"Customer Churn Rate" -> "customer-churn-rate". schemas.py builds them.

Column prefixes:
    Tier          tr_
    Domain        dom_
    Family        fam_
    Metric        met_
    Label         lab_
    Bibliography  bib_
"""

from typing import Optional

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel, create_engine

from .types import (
    DomainType,
    FamilyType,
    LinkSource,
    ModalityType,
    TierType,
)
from .base import BIB_DIR, DB_DIR, RESOURCES_DIR
# ---------------------------------------------------------------------------
# Link tables (many-to-many)
# ---------------------------------------------------------------------------

class MetricTierLink(SQLModel, table=True):
    """A scored link between a metric and a tier."""

    __tablename__ = "metric_tier" # pyright: ignore[reportAssignmentType]
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_metric_tier_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_metric_tier_source"),
    )
    met_id: str = Field(
        foreign_key="metric.met_id",
        primary_key=True,
        title="Metric ID",
        description="Identifier of the linked metric entry.",
    )
    tr_id: str = Field(
        foreign_key="tier.tr_id",
        primary_key=True,
        title="Tier ID",
        description="Identifier of the linked tier entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class MetricDomainLink(SQLModel, table=True):
    """A scored link between a metric and a domain."""

    __tablename__ = "metric_domain"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_metric_domain_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_metric_domain_source"),
    )
    met_id: str = Field(
        foreign_key="metric.met_id",
        primary_key=True,
        title="Metric ID",
        description="Identifier of the linked metric entry.",
    )
    dom_id: str = Field(
        foreign_key="domain.dom_id",
        primary_key=True,
        title="Domain ID",
        description="Identifier of the linked domain entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class MetricFamilyLink(SQLModel, table=True):
    """A scored link between a metric and a family."""

    __tablename__ = "metric_family"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_metric_family_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_metric_family_source"),
    )
    met_id: str = Field(
        foreign_key="metric.met_id",
        primary_key=True,
        title="Metric ID",
        description="Identifier of the linked metric entry.",
    )
    fam_id: str = Field(
        foreign_key="family.fam_id",
        primary_key=True,
        title="Family ID",
        description="Identifier of the linked family entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class MetricBibliographyLink(SQLModel, table=True):
    """A scored link between a metric and a bibliographic reference."""

    __tablename__ = "metric_bibliography"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_metric_bibliography_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_metric_bibliography_source"),
    )
    met_id: str = Field(
        foreign_key="metric.met_id",
        primary_key=True,
        title="Metric ID",
        description="Identifier of the linked metric entry.",
    )
    bib_id: str = Field(
        foreign_key="bibliography.bib_id",
        primary_key=True,
        title="Bibliography ID",
        description="Identifier of the linked bibliography entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class LabelTierLink(SQLModel, table=True):
    """A scored link between a label and a tier."""

    __tablename__ = "label_tier"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_label_tier_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_label_tier_source"),
    )
    lab_id: str = Field(
        foreign_key="label.lab_id",
        primary_key=True,
        title="Label ID",
        description="Identifier of the linked label entry.",
    )
    tr_id: str = Field(
        foreign_key="tier.tr_id",
        primary_key=True,
        title="Tier ID",
        description="Identifier of the linked tier entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class LabelDomainLink(SQLModel, table=True):
    """A scored link between a label and a domain."""

    __tablename__ = "label_domain"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_label_domain_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_label_domain_source"),
    )
    lab_id: str = Field(
        foreign_key="label.lab_id",
        primary_key=True,
        title="Label ID",
        description="Identifier of the linked label entry.",
    )
    dom_id: str = Field(
        foreign_key="domain.dom_id",
        primary_key=True,
        title="Domain ID",
        description="Identifier of the linked domain entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class LabelFamilyLink(SQLModel, table=True):
    """A scored link between a label and a family."""

    __tablename__ = "label_family"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_label_family_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_label_family_source"),
    )
    lab_id: str = Field(
        foreign_key="label.lab_id",
        primary_key=True,
        title="Label ID",
        description="Identifier of the linked label entry.",
    )
    fam_id: str = Field(
        foreign_key="family.fam_id",
        primary_key=True,
        title="Family ID",
        description="Identifier of the linked family entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class LabelBibliographyLink(SQLModel, table=True):
    """A scored link between a label and a bibliographic reference."""

    __tablename__ = "label_bibliography"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_label_bibliography_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_label_bibliography_source"),
    )
    lab_id: str = Field(
        foreign_key="label.lab_id",
        primary_key=True,
        title="Label ID",
        description="Identifier of the linked label entry.",
    )
    bib_id: str = Field(
        foreign_key="bibliography.bib_id",
        primary_key=True,
        title="Bibliography ID",
        description="Identifier of the linked bibliography entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class MetricLabelLink(SQLModel, table=True):
    """A scored link between a metric and a label."""

    __tablename__ = "metric_label"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_metric_label_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_metric_label_source"),
    )
    met_id: str = Field(
        foreign_key="metric.met_id",
        primary_key=True,
        title="Metric ID",
        description="Identifier of the linked metric entry.",
    )
    lab_id: str = Field(
        foreign_key="label.lab_id",
        primary_key=True,
        title="Label ID",
        description="Identifier of the linked label entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class TierBibliographyLink(SQLModel, table=True):
    """A scored link between a tier and a bibliographic reference."""

    __tablename__ = "tier_bibliography"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_tier_bibliography_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_tier_bibliography_source"),
    )
    tr_id: str = Field(
        foreign_key="tier.tr_id",
        primary_key=True,
        title="Tier ID",
        description="Identifier of the linked tier entry.",
    )
    bib_id: str = Field(
        foreign_key="bibliography.bib_id",
        primary_key=True,
        title="Bibliography ID",
        description="Identifier of the linked bibliography entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class DomainBibliographyLink(SQLModel, table=True):
    """A scored link between a domain and a bibliographic reference."""

    __tablename__ = "domain_bibliography"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_domain_bibliography_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_domain_bibliography_source"),
    )
    dom_id: str = Field(
        foreign_key="domain.dom_id",
        primary_key=True,
        title="Domain ID",
        description="Identifier of the linked domain entry.",
    )
    bib_id: str = Field(
        foreign_key="bibliography.bib_id",
        primary_key=True,
        title="Bibliography ID",
        description="Identifier of the linked bibliography entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )

class FamilyBibliographyLink(SQLModel, table=True):
    """A scored link between a family and a bibliographic reference."""

    __tablename__ = "family_bibliography"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 1", name="ck_family_bibliography_score"),
        CheckConstraint("source IN ('manual', 'computed')", name="ck_family_bibliography_source"),
    )
    fam_id: str = Field(
        foreign_key="family.fam_id",
        primary_key=True,
        title="Family ID",
        description="Identifier of the linked family entry.",
    )
    bib_id: str = Field(
        foreign_key="bibliography.bib_id",
        primary_key=True,
        title="Bibliography ID",
        description="Identifier of the linked bibliography entry.",
    )
    score: float = Field(
        ge=0,
        le=1,
        title="Similarity score",
        description="Cosine similarity, 0 to 1",
    )
    source: str = Field(
        default="computed",
        index=True,
        title="Link source",
        description="'manual' or 'computed'",
    )


# ---------------------------------------------------------------------------
# Classification tables
# ---------------------------------------------------------------------------

class Tier(SQLModel, table=True):
    """A publication level at which a label or metric applies."""

    __tablename__ = "tier"
    __table_args__ = (
        CheckConstraint(f"tr_type IN {tuple(TierType.choices())}", name="ck_tier_type"),
    )
    tr_id: str = Field(
        primary_key=True,
        title="Tier ID",
        description="Slug of tr_name",
    )
    tr_name: str = Field(
        index=True,
        unique=True,
        title="Tier name",
        description="Unique display name of the tier.",
    )
    tr_type: str = Field(
        index=True,
        title="Tier type",
        description="Classification code for the tier.",
    )
    tr_short_description: str = Field(
        index=True,
        title="Tier description",
        description="A short human readable description of the tier.",
        min_length=10,
        max_length=500,
    )
    tr_long_description: str = Field(
        index=True,
        title="Tier long description",
        description="A detailed human readable description of the tier.",
        min_length=50,
        max_length=2000,
    )

    metrics: list["Metric"] = Relationship(back_populates="tiers", link_model=MetricTierLink)
    labels: list["Label"] = Relationship(back_populates="tiers", link_model=LabelTierLink)
    bibliographies: list["Bibliography"] = Relationship(back_populates="tiers", link_model=TierBibliographyLink)


class Domain(SQLModel, table=True):
    """A subject area shared by labels and metrics."""

    __tablename__ = "domain"
    __table_args__ = (
        CheckConstraint(f"dom_type IN {tuple(DomainType.choices())}", name="ck_domain_type"),
    )
    dom_id: str = Field(
        primary_key=True,
        title="Domain ID",
        description="Slug of dom_name",
    )
    dom_name: str = Field(
        index=True,
        unique=True,
        title="Domain name",
        description="Unique display name of the domain.",
    )
    dom_type: str = Field(
        index=True,
        title="Domain type",
        description="Classification code for the domain.",
    )
    dom_short_description: str = Field(
        index=True,
        title="Domain short description",
        description="A short human readable description of the domain.",
        min_length=10,
        max_length=500,
    )
    dom_long_description: str = Field(
        index=True,
        title="Domain long description",
        description="A detailed human readable description of the domain.",
        min_length=50,
        max_length=2000,
    )

    metrics: list["Metric"] = Relationship(back_populates="domains", link_model=MetricDomainLink)
    labels: list["Label"] = Relationship(back_populates="domains", link_model=LabelDomainLink)
    bibliographies: list["Bibliography"] = Relationship(back_populates="domains", link_model=DomainBibliographyLink)


class Family(SQLModel, table=True):
    """A group of related labels and metrics."""

    __tablename__ = "family"
    __table_args__ = (
        CheckConstraint(f"fam_type IN {tuple(FamilyType.choices())}", name="ck_family_type"),
    )
    fam_id: str = Field(
        primary_key=True,
        title="Family ID",
        description="Slug of fam_name",
    )
    fam_name: str = Field(
        index=True,
        unique=True,
        title="Family name",
        description="Unique display name of the family.",
    )
    fam_type: str = Field(
        index=True,
        title="Family type",
        description="Classification code for the family.",
    )
    fam_short_description: str = Field(
        index=True,
        title="Family short description",
        description="A short human readable description of the family.",
        min_length=10,
        max_length=500,
    )
    fam_long_description: str = Field(
        index=True,
        title="Family long description",
        description="A detailed human readable description of the family.",
        min_length=50,
        max_length=2000,
    )

    metrics: list["Metric"] = Relationship(back_populates="families", link_model=MetricFamilyLink)
    labels: list["Label"] = Relationship(back_populates="families", link_model=LabelFamilyLink)
    bibliographies: list["Bibliography"] = Relationship(back_populates="families", link_model=FamilyBibliographyLink)


class Bibliography(SQLModel, table=True):
    """A reference cited by a registry entry."""

    __tablename__ = "bibliography"
    bib_id: str = Field(
        primary_key=True,
        title="Bibliography ID",
        description="Slug of bib_title",
    )
    bib_title: str = Field(
        index=True,
        title="Bibliography title",
        description="Title of the cited work.",
    )
    bib_authors: Optional[str] = None
    bib_year: Optional[int] = None
    bib_url: Optional[str] = None

    metrics: list["Metric"] = Relationship(back_populates="bibliographies", link_model=MetricBibliographyLink)
    labels: list["Label"] = Relationship(back_populates="bibliographies", link_model=LabelBibliographyLink)
    tiers: list[Tier] = Relationship(back_populates="bibliographies", link_model=TierBibliographyLink)
    domains: list[Domain] = Relationship(back_populates="bibliographies", link_model=DomainBibliographyLink)
    families: list[Family] = Relationship(back_populates="bibliographies", link_model=FamilyBibliographyLink)


# ---------------------------------------------------------------------------
# Core tables
# ---------------------------------------------------------------------------

class Metric(SQLModel, table=True):
    """A measure used to assess news content or its sources."""

    __tablename__ = "metric"
    met_id: str = Field(
        primary_key=True,
        title="Metric ID",
        description="Slug of met_name",
    )
    met_name: str = Field(
        index=True,
        unique=True,
        title="Metric name",
        description="Unique display name of the metric.",
    )
    met_description: Optional[str] = None

    tiers: list[Tier] = Relationship(back_populates="metrics", link_model=MetricTierLink)
    domains: list[Domain] = Relationship(back_populates="metrics", link_model=MetricDomainLink)
    families: list[Family] = Relationship(back_populates="metrics", link_model=MetricFamilyLink)
    bibliographies: list[Bibliography] = Relationship(back_populates="metrics", link_model=MetricBibliographyLink)
    labels: list["Label"] = Relationship(back_populates="metrics", link_model=MetricLabelLink)


class Label(SQLModel, table=True):
    """An annotation category for identifying a feature of news coverage."""

    __tablename__ = "label"
    lab_id: str = Field(
        primary_key=True,
        title="Label ID",
        description="Slug of lab_name",
    )
    lab_name: str = Field(
        index=True,
        unique=True,
        title="Label name",
        description="Unique display name of the label.",
    )
    lab_description: Optional[str] = None

    tiers: list[Tier] = Relationship(back_populates="labels", link_model=LabelTierLink)
    domains: list[Domain] = Relationship(back_populates="labels", link_model=LabelDomainLink)
    families: list[Family] = Relationship(back_populates="labels", link_model=LabelFamilyLink)
    bibliographies: list[Bibliography] = Relationship(back_populates="labels", link_model=LabelBibliographyLink)
    metrics: list[Metric] = Relationship(back_populates="labels", link_model=MetricLabelLink)


# ---------------------------------------------------------------------------
# Create the tables
# ---------------------------------------------------------------------------

def create_db(url: str = "sqlite:///metrics.db", echo: bool = False):
    engine = create_engine(url, echo=echo)
    SQLModel.metadata.create_all(engine)
    return engine


if __name__ == "__main__":
    create_db(echo=True)