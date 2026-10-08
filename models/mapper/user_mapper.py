from collections.abc import Mapping
from typing import Any

from models.dto.user_dto import User, UserCreate
from models.entity.user_entity import UserEntity


class UserMapper:
    """Maps users between DTOs, entities, and MongoDB documents."""

    @staticmethod
    def to_entity(user_dto: UserCreate) -> UserEntity:
        data = user_dto.model_dump(by_alias=True)
        return UserEntity(**data)

    @staticmethod
    def to_dto(user: UserEntity | Mapping[str, Any]) -> User:
        data = dict(user) if isinstance(user, Mapping) else {
            "_id": user._id,
            "tipo_documento": user.tipo_documento,
            "documento": user.documento,
            "nombre": user.nombre,
            "email": user.email,
            "telefono": user.telefono,
            "fecha_registro": user.fecha_registro,
        }
        return User.model_validate(data)
