from models.dto.common_dto import DTOBase


class DocumentoMetadataEntradaDTO(DTOBase):
    vehiculo_id: int | None
    categoria: str
    marca: str | None = None
    modelo_vehiculo: str | None = None
    tipo_vehiculo: str | None = None
    modo_transporte: str | None = None
    ambito: str | None = None
