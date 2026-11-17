from collections.abc import Mapping
from dataclasses import asdict
from typing import Any, TypeVar

from pydantic import TypeAdapter


T = TypeVar("T")


def from_document(entity_type: type[T], document: Mapping[str, Any]) -> T:
    return TypeAdapter(entity_type).validate_python(dict(document))


def to_document(entity: Any) -> dict[str, Any]:
    return asdict(entity)
