from models.dto.common_dto import DTOBase


class ConsultaFiltrosEntradaDTO(DTOBase):
    tipo_vehiculo: str | None = None
    modalidad: str | None = None
    tipo_documento: str | None = None
