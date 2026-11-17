from typing import TypeVar

from business.contador_service import ContadorService
from data.contador_repository import ContadorRepository
from data.entity_document import from_document
from data.mongo_repository import MongoRepository


R = TypeVar("R", bound=MongoRepository)
T = TypeVar("T")


def contador_para(repository: MongoRepository) -> ContadorService:
    database = repository.collection.database
    return ContadorService(ContadorRepository(database_name=database.name, client=database.client))


def repositorio_relacionado(repository: MongoRepository, repository_type: type[R]) -> R:
    database = repository.collection.database
    return repository_type(database_name=database.name, client=database.client)


def obtener_entidad(repository: MongoRepository, entity_id: int, entity_type: type[T]) -> T:
    document = repository.findById(entity_id)
    if document is None:
        raise ValueError(f"{entity_type.__name__} con id {entity_id} no existe")
    return from_document(entity_type, document)
