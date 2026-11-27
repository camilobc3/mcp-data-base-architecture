from abc import ABC, abstractmethod
from typing import Any


class Repository(ABC):
    @abstractmethod
    def findAll(self) -> Any:
        """Return all entities from the repository."""
        raise NotImplementedError

    @abstractmethod
    def findById(self, entity_id: Any) -> Any:
        """Return an entity by its identifier."""
        raise NotImplementedError

    @abstractmethod
    def save(self, entity: Any) -> Any:
        """Persist an entity."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, entity_id: Any) -> Any:
        """Delete an entity by its identifier."""
        raise NotImplementedError

    @abstractmethod
    def query(
        self, query: str, limit: int = 100, offset: int = 0, *,
        allowed_fields: frozenset[str] | None = None, dinamica: bool = False,
    ) -> list[dict[str, Any]]:
        """Execute a validated JSON filter or a global read-only dynamic query."""
        raise NotImplementedError
