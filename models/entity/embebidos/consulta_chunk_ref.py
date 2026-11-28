from dataclasses import dataclass


@dataclass
class ConsultaChunkRef:
    documento_id: int
    doc_id: str
    chunk_id: str
