from typing import Any

from models.dto.common_dto import DTOBase


class ConsultaDinamicaSalidaDTO(DTOBase):
    resultados: list[dict[str, Any]]
    total: int
