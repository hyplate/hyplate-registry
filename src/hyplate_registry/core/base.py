from __future__ import annotations

import logging
import re
from collections.abc import Generator, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import blake2b
from itertools import islice
from pathlib import Path
from typing import Any, ClassVar, Self

from dateutil.parser import parse
from polyfactory.factories.base import BaseFactory
from polyfactory.factories.pydantic_factory import ModelFactory
from pydantic import (
    AliasGenerator,
    AnyHttpUrl,
    ConfigDict,
    SerializerFunctionWrapHandler,
    model_serializer,
)
from pydantic import (
    BaseModel as _PydanticBaseModel,
)



PACKAGE = "hyplate"
ROOT = Path(__file__).parent.parent.parent

DB_DIR = ROOT / "data/db"
RESOURCES_DIR = ROOT / "data/resources"
BIB_DIR = RESOURCES_DIR / "bib"

_CONFIG_DICT = ConfigDict(
    use_enum_values=True,
    validate_default=True,
    arbitrary_types_allowed=True,
    alias_generator=AliasGenerator(
        validation_alias=lambda field: field.lower(),
        serialization_alias=lambda field: field.lower(),
    ),
    str_strip_whitespace=True,
)

_URL_PREFIX = re.compile(r"^https?://((?:[^/?#@]*@)?)(?:www\.)?", re.IGNORECASE)


@dataclass
class BaseConfig:
    """Fixed defaults shared by every class through ``_Base.__config__``."""

    max_batch_size: int = 50
    hex_digit_size: int = 16
    request_timeout: int = 60


class PydanticBaseModel(_PydanticBaseModel):
    """Pydantic model with the package's input and output helpers."""

    @classmethod
    def _str_to_list(cls, fields: list[str], data: dict, delimiter=r",") -> dict:
        """Split the string values of ``fields`` in ``data``, in place.

        Values are split on the ``delimiter`` regex. Missing, empty and non-string
        values are left alone, as is ``data`` when it is not a dictionary.
        """
        if isinstance(data, dict):  # todo
            for _f in fields:
                if _ff := data.get(_f):  # noqa: SIM102
                    if isinstance(_ff, str):
                        data[_f] = re.split(delimiter, _ff)
        return data

    @classmethod
    def str_to_list(cls, fields: list[str], data: dict, delimiter=r",") -> dict:
        """Return ``data`` with the string values of ``fields`` split into lists."""
        if _d := cls._str_to_list(fields, data, delimiter):
            data = _d
        return data

    def to_dict(self, **kwargs: Any) -> dict[str, Any] | None:
        """Convert the model to a dictionary."""
        return self.model_dump(mode="json", **kwargs)


class _Base:
    """Shared helpers for ids, dates, requests, logging and the class registry."""

    __package__: ClassVar[str] = PACKAGE
    __registry__: ClassVar[dict[str, Any]] = dict[str, Any]()
    __config__: ClassVar[BaseConfig] = BaseConfig()
    __schema_registry__: ClassVar[dict[str, Any]] = dict[str, Any]()
    __logger__: ClassVar[logging.Logger] = logging.getLogger(
        __name__
    )  # TODO: Configure the logger properly
    __logger__.setLevel(logging.ERROR)
    __db_dir__: ClassVar[Path] = DB_DIR
    __resources_dir__: ClassVar[Path] = RESOURCES_DIR
    __bib_dir__: ClassVar[Path] = BIB_DIR

    def __init_subclass__(cls, *args, **kwargs):
        """Record each new subclass in ``__registry__`` under its class name."""
        super().__init_subclass__(*args, **kwargs)
        cls.__registry__[cls.__name__] = cls

    @classmethod
    def now(cls, **kwargs: Any) -> datetime:
        """Return the current time in UTC."""
        return datetime.now(tz=UTC, **kwargs)

    @classmethod
    def parse_date(cls, date_str: str, **kwargs: Any) -> float | None:
        """Parse a date found anywhere in a string into a UTC Unix timestamp."""
        return parse(date_str, fuzzy=True, **kwargs).astimezone(UTC).timestamp()

    @classmethod
    def __log_critical__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at critical level, tagged with the calling class."""
        cls.__logger__.critical(f"💥 Critical: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_error__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at error level, tagged with the calling class."""
        cls.__logger__.error(f"❌ Error: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_warning__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at warning level, tagged with the calling class."""
        cls.__logger__.warning(f"⚠️ Warning: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_debug__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at debug level, tagged with the calling class."""
        cls.__logger__.debug(f"🐞 Debug: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_info__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at info level, tagged with the calling class."""
        cls.__logger__.info(f"ℹ️ Info: {msg} in {cls.__name__}", **kwargs)

    def make_id(self, data: Any, **kwargs: Any) -> str:
        """Return a hex digest of ``str(data)``, stable across runs."""
        return blake2b(
            str(data).encode(), digest_size=self.__config__.hex_digit_size, **kwargs
        ).hexdigest()


class Factory[T](ModelFactory, BaseFactory[T]):
    """Polyfactory factory that builds a model from its field examples."""

    __model__: type[T]
    __use_examples__ = True
    __is_base_factory__ = True

    @classmethod
    def create(cls, **kwargs) -> type[BaseFactory[T]]:
        """Return a new factory class for ``__model__``, ignoring ``kwargs``."""
        return cls.create_factory(model=cls.__model__)


class BaseModel(_Base):
    """Base class for the package's models, adding batching to the shared helpers."""

    def __init_subclass__(cls, **kwargs: Any):
        """Record each new subclass in ``__registry__`` under its class name."""
        super().__init_subclass__(**kwargs)
        cls.__registry__[cls.__name__] = cls

    def batch(
        self,
        items: Iterable[Any],
        max_batch_size: int | None = None,
    ) -> Generator[list[Any]]:
        """Lazily yield lists of up to ``max_batch_size`` items, in order."""
        batch_size = max_batch_size or self.__config__.max_batch_size
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")

        iterator = iter(items)
        while batch := list(islice(iterator, batch_size)):
            yield batch


def _round_floats(value: Any) -> Any:
    """Round floats to four decimals, recursing through dictionaries and lists."""
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: _round_floats(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_round_floats(v) for v in value]
    return value


class BaseSchema(PydanticBaseModel, BaseModel):
    """Base class for all schemas."""

    model_config = _CONFIG_DICT

    @model_serializer(mode="wrap", when_used="json")
    def _serialize(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """Round the floats in JSON output."""
        return _round_floats(handler(self))

    @classmethod
    def get_factory(cls) -> type[BaseFactory[Self]]:
        """Return a factory class that builds this schema."""
        return type(f"Mock{cls.__name__}", (Factory,), {"__model__": cls}).create()

    @classmethod
    def mock_me(cls, **kwargs: Any) -> Self:
        """Create a mock instance of the schema class."""
        return cls.get_factory().build(**kwargs)

    def to_dict(self, **kwargs: Any) -> dict[str, Any]:
        """Convert the model to a dictionary."""
        return self.model_dump(mode="json", **kwargs)
