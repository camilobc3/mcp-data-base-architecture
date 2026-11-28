from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase


class DocumentoOriginalSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    doc_id: str
    titulo: str
    tipo_documento: str
    modalidad: str
    version: str
    fecha_publicacion: datetime
    url_fuente: str
    contenido_completo: str
