from typing import Literal

from models.dto.common_dto import DTOBase
from models.dto.tipos_dto import BsonInt


class FuenteRAGDTO(DTOBase):
    referencia: str
    tipo: Literal["documento", "imagen"]
    fuente_id: BsonInt
    identificador: str
    titulo: str
    extracto: str
    score_similitud: float
    chunk_id: str | None = None
    url_storage: str | None = None
