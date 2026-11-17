from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_entrada_dto import ConsultaResultadoImagenEntradaDTO
from models.dto.consulta_resultado_imagen.consulta_resultado_imagen_salida_dto import ConsultaResultadoImagenSalidaDTO
from models.entity.embebidos.consulta_resultado_imagen import ConsultaResultadoImagen
from models.entity.imagen_entity import ImagenEntity
from models.mappers.consulta_imagen_ref.consulta_imagen_ref_mapper import ConsultaImagenRefMapper


class ConsultaResultadoImagenMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaResultadoImagenEntradaDTO, *, imagen: ImagenEntity
    ) -> ConsultaResultadoImagen:
        return ConsultaResultadoImagen(
            tipo_resultado=dto.tipo_resultado,
            ranking=dto.ranking,
            score_similitud=dto.score_similitud,
            imagen_ref=ConsultaImagenRefMapper.toEntity(dto.imagen_ref, imagen=imagen),
            descripcion=dto.descripcion,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaResultadoImagen) -> ConsultaResultadoImagenSalidaDTO:
        return ConsultaResultadoImagenSalidaDTO(
            tipo_resultado=entity.tipo_resultado,
            ranking=entity.ranking,
            score_similitud=entity.score_similitud,
            imagen_ref=ConsultaImagenRefMapper.toResponseDTO(entity.imagen_ref),
            descripcion=entity.descripcion,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaResultadoImagen]) -> list[ConsultaResultadoImagenSalidaDTO]:
        return [ConsultaResultadoImagenMapper.toResponseDTO(entity) for entity in entities]
