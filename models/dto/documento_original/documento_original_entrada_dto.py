from datetime import datetime

from models.dto.common_dto import DTOBase


class DocumentoOriginalEntradaDTO(DTOBase):
    doc_id: str
    titulo: str
    tipo_documento: str
    modalidad: str
    version: str
    fecha_publicacion: datetime
    url_fuente: str
    contenido_completo: str
