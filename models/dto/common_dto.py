from collections.abc import Mapping
from datetime import datetime, timezone
from types import UnionType
from typing import Annotated, Union, get_args, get_origin

from pydantic import BaseModel, ConfigDict, field_validator, model_validator


class DTOBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        from_attributes=True,
        populate_by_name=True,
        allow_inf_nan=False,
    )

    @model_validator(mode="before")
    @classmethod
    def validar_numeros_bson(cls, data):
        def validar(value, annotation, name):
            if value is None:
                return
            origin = get_origin(annotation)
            args = get_args(annotation)
            if origin is Annotated:
                validar(value, args[0], name)
            elif origin in (Union, UnionType):
                for variant in args:
                    if variant in (int, float):
                        validar(value, variant, name)
            elif origin is list and isinstance(value, list):
                for index, item in enumerate(value):
                    validar(item, args[0], f"{name}[{index}]")
            elif annotation is int:
                if isinstance(value, bool) or not isinstance(value, int):
                    raise ValueError(f"{name} debe ser un entero, no un booleano ni una cadena")
                if not -(2**63) <= value <= 2**63 - 1:
                    raise ValueError(f"{name} debe pertenecer al rango BSON de 64 bits")
            elif annotation is float and isinstance(value, bool):
                raise ValueError(f"{name} debe ser un numero, no un booleano")

        missing = object()
        for name, field in cls.model_fields.items():
            alias = field.alias or name
            if isinstance(data, Mapping):
                value = data.get(alias, data.get(name, missing))
            else:
                value = getattr(data, alias, getattr(data, name, missing))
            if value is not missing:
                validar(value, field.annotation, name)
        return data

    @field_validator("*", mode="after")
    @classmethod
    def normalizar_fechas_utc(cls, value):
        if isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            return value.astimezone(timezone.utc)
        return value
