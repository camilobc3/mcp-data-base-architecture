from dataclasses import dataclass
from datetime import datetime


@dataclass
class DocumentoOriginalEntity:
    _id: int
    doc_id: str
    titulo: str
    tipo_documento: str
    modalidad: str
    version: str
    fecha_publicacion: datetime
    url_fuente: str
    contenido_completo: str
