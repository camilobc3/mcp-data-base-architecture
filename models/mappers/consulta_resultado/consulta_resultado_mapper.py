from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_entrada_dto import ConsultaResultadoImagenEntradaDTO
from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_salida_dto import ConsultaResultadoImagenSalidaDTO
from models.dto.consulta_resultado_texto.consulta_resultado_texto_entrada_dto import ConsultaResultadoTextoEntradaDTO
from models.dto.consulta_resultado_texto.consulta_resultado_texto_salida_dto import ConsultaResultadoTextoSalidaDTO
from models.entity.documento_chunk_entity import DocumentoChunkEntity
from models.entity.embebidos.consulta_resultado_imagen import ConsultaResultadoImagen
from models.entity.embebidos.consulta_resultado_texto import ConsultaResultadoTexto
from models.entity.imagen_entity import ImagenEntity
from models.mappers.consulta_resultado_imagen.consulta_resultado_imagen_mapper import ConsultaResultadoImagenMapper
from models.mappers.consulta_resultado_texto.consulta_resultado_texto_mapper import ConsultaResultadoTextoMapper


class ConsultaResultadoMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaResultadoTextoEntradaDTO | ConsultaResultadoImagenEntradaDTO,
        *,
        documentos_por_id: dict[int, DocumentoChunkEntity],
        imagenes_por_id: dict[int, ImagenEntity],
    ) -> ConsultaResultadoTexto | ConsultaResultadoImagen:
        if isinstance(dto, ConsultaResultadoTextoEntradaDTO):
            return ConsultaResultadoTextoMapper.toEntity(
                dto, documento=documentos_por_id[dto.chunk_ref.documento_id]
            )
        if isinstance(dto, ConsultaResultadoImagenEntradaDTO):
            return ConsultaResultadoImagenMapper.toEntity(
                dto, imagen=imagenes_por_id[dto.imagen_ref.imagen_id]
            )
        raise TypeError("Tipo de resultado de entrada no soportado")

    @staticmethod
    def toResponseDTO(
        entity: ConsultaResultadoTexto | ConsultaResultadoImagen,
    ) -> ConsultaResultadoTextoSalidaDTO | ConsultaResultadoImagenSalidaDTO:
        if isinstance(entity, ConsultaResultadoTexto):
            return ConsultaResultadoTextoMapper.toResponseDTO(entity)
        if isinstance(entity, ConsultaResultadoImagen):
            return ConsultaResultadoImagenMapper.toResponseDTO(entity)
        raise TypeError("Tipo de resultado no soportado")

    @staticmethod
    def toResponseDTOList(
        entities: list[ConsultaResultadoTexto | ConsultaResultadoImagen],
    ) -> list[ConsultaResultadoTextoSalidaDTO | ConsultaResultadoImagenSalidaDTO]:
        return [ConsultaResultadoMapper.toResponseDTO(entity) for entity in entities]
