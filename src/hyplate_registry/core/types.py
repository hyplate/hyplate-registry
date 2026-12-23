from enum import Enum


class BaseEnum(str, Enum):
    """Base class for all enums in the project."""

    @classmethod
    def choices(cls) -> list[str]:
        """Return a list of all enum values."""
        return [str(e.value) for e in cls]


class ModalityType(BaseEnum):
    """Enum for different types of modalities."""

    IMAGE = "image"
    TEXT = "text"
    AUDIO = "audio"
    VIDEO = "video"


class TierType(BaseEnum):
    """Enum for different tiers."""

    SOURCE = "source"
    ITEM = "item"
    SPAN = "span"


class DomainType(BaseEnum):
    """Enum for different domains."""

    APPEALS = "appeals"
    COVERAGE_PATTERNS = "coverage_patterns"
    EVIDENCE = "evidence"
    INTERACTION_AND_DELIVERY = "interaction_and_delivery"
    LANGUAGE = "language"
    REASONING = "reasoning"
    STORY_CONSTRUCTION = "story_construction"


class FamilyType(BaseEnum):
    """Enum for different families."""

    ATTACK_ON_REPUTATION = "attack_on_reputation"
    CALL = "call"
    DISTRACTION = "distraction"
    EVIDENCE_MANIPULATION = "evidence_manipulation"
    FRAMING_AND_NARRATIVE = "framing_and_narrative"
    INTERACTION_AND_DELIVERY = "interaction_and_delivery"
    JUSTIFICATION = "justification"
    MANIPULATIVE_WORDING = "manipulative_wording"
    SIMPLIFICATION = "simplification"
    SOURCING_AND_EDITORIAL_STRUCTURE = "sourcing_and_editorial_structure"
    SYSTEMIC_PATTERNS = "systemic_patterns"


class LinkSource(str, Enum):
    """Where a link came from (the `source` column on every link table)."""

    MANUAL = "manual"  # a researcher linked it by hand
    COMPUTED = "computed"  # the similarity pipeline linked it


class ExampleLevel(str, Enum):
    """What a label example's span applies to (label_example.lex_level)."""
    WORD = "word"
    SENTENCE = "sentence"
    ARTICLE = "article"


class NewsCategory(str, Enum):
    """News category an example came from (placeholders)."""
    POLITICS = "politics"
    ENTERTAINMENT = "entertainment"
    BUSINESS = "business"
    SPORT = "sport"
    TECHNOLOGY = "technology"
    HEALTH = "health"
    WORLD = "world"

class FileType(str, Enum):
    """Kind of file stored (file.fil_type)."""
    PDF = "pdf"
    DATASET = "dataset"
    NOTES = "notes"
    SPREADSHEET = "spreadsheet"
    OTHER = "other"