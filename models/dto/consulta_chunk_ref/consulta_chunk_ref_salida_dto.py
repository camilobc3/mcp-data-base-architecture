from models.dto.consulta_chunk_ref.consulta_chunk_ref_entrada_dto import ConsultaChunkRefEntradaDTO


class ConsultaChunkRefSalidaDTO(ConsultaChunkRefEntradaDTO):
    doc_id: int
    codigo_doc: str
