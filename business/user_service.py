from typing import Any

from data.user_repository import UserRepository
from models.dto.user_dto import User, UserCreate, UserUpdate
from models.mapper.user_mapper import UserMapper


class UserService:
    """Business service for users persisted in MongoDB."""

    def __init__(self, repository: UserRepository | None = None) -> None:
        self.repository = repository or UserRepository()

    def create_user(self, user_dto: UserCreate) -> User:
        existing = self.repository.findById(user_dto.id)
        if existing is not None:
            raise ValueError(f"User with id {user_dto.id} already exists")

        user = UserMapper.to_entity(user_dto)
        saved = self.repository.save({
            "_id": user._id,
            "tipo_documento": user.tipo_documento,
            "documento": user.documento,
            "nombre": user.nombre,
            "email": user.email,
            "telefono": user.telefono,
            "fecha_registro": user.fecha_registro,
        })
        return UserMapper.to_dto(saved)

    def list_users(self) -> list[User]:
        return [
            UserMapper.to_dto(user)
            for user in self.repository.findAll()
        ]

    def get_user(self, user_id: int) -> User | None:
        user = self.repository.findById(user_id)
        return UserMapper.to_dto(user) if user is not None else None

    def update_user(self, user_id: int, update: UserUpdate) -> User | None:
        current = self.repository.findById(user_id)
        if current is None:
            return None

        changes = update.model_dump(exclude_unset=True, exclude_none=True)
        updated: dict[str, Any] = {**current, **changes, "_id": user_id}
        validated = User.model_validate(updated)
        saved = self.repository.save(validated.model_dump(by_alias=True))
        return UserMapper.to_dto(saved)

    def delete_user(self, user_id: int) -> bool:
        return self.repository.delete(user_id)

    def query_users(self, query: str) -> list[User]:
        return [
            UserMapper.to_dto(user)
            for user in self.repository.query(query)
        ]
