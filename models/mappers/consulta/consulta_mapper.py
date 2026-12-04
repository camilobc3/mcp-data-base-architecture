from models.dto.consulta.consulta_entrada_dto import ConsultaEntradaDTO
from models.dto.consulta.consulta_salida_dto import ConsultaSalidaDTO
from models.entity.consulta_entity import ConsultaEntity
from models.entity.documento_chunk_entity import DocumentoChunkEntity
from models.entity.imagen_entity import ImagenEntity
from models.mappers.consulta_caso_prueba.consulta_caso_prueba_mapper import ConsultaCasoPruebaMapper
from models.mappers.consulta_ejecucion.consulta_ejecucion_mapper import ConsultaEjecucionMapper
from models.mappers.consulta_filtros.consulta_filtros_mapper import ConsultaFiltrosMapper


class ConsultaMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaEntradaDTO,
        *,
        entity_id: int,
        documentos_por_id: dict[int, DocumentoChunkEntity],
        imagenes_por_id: dict[int, ImagenEntity],
    ) -> ConsultaEntity:
        return ConsultaEntity(
            _id=entity_id,
            tipo_consulta=dto.tipo_consulta,
            texto_pregunta=dto.texto_pregunta,
            imagen_origen=dto.imagen_origen,
            fecha=dto.fecha,
            filtros=ConsultaFiltrosMapper.toEntity(dto.filtros),
            caso_prueba=(
                ConsultaCasoPruebaMapper.toEntity(dto.caso_prueba)
                if dto.caso_prueba is not None
                else None
            ),
            ejecuciones=[
                ConsultaEjecucionMapper.toEntity(
                    ejecucion,
                    documentos_por_id=documentos_por_id,
                    imagenes_por_id=imagenes_por_id,
                )
                for ejecucion in dto.ejecuciones
            ],
            origen=dto.origen,
            herramienta=dto.herramienta,
            parametros=dto.parametros,
            consulta_generada=dto.consulta_generada,
            total_resultados=dto.total_resultados,
            duracion_ms=dto.duracion_ms,
            estado=dto.estado,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaEntity) -> ConsultaSalidaDTO:
        if entity._id is None:
            raise ValueError("La consulta todavia no tiene ID")
        return ConsultaSalidaDTO(
            id=entity._id,
            tipo_consulta=entity.tipo_consulta,
            texto_pregunta=entity.texto_pregunta,
            imagen_origen=entity.imagen_origen,
            fecha=entity.fecha,
            filtros=ConsultaFiltrosMapper.toResponseDTO(entity.filtros),
            caso_prueba=(
                ConsultaCasoPruebaMapper.toResponseDTO(entity.caso_prueba)
                if entity.caso_prueba is not None
                else None
            ),
            ejecuciones=ConsultaEjecucionMapper.toResponseDTOList(entity.ejecuciones),
            origen=entity.origen,
            herramienta=entity.herramienta,
            parametros=entity.parametros,
            consulta_generada=entity.consulta_generada,
            total_resultados=entity.total_resultados,
            duracion_ms=entity.duracion_ms,
            estado=entity.estado,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaEntity]) -> list[ConsultaSalidaDTO]:
        return [ConsultaMapper.toResponseDTO(entity) for entity in entities]
