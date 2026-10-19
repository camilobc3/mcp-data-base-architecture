from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel


def model_data(value: BaseModel) -> dict[str, Any]:
    return value.model_dump(by_alias=True)


def related_data(value: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if not value:
        return None
    return dict(value)
