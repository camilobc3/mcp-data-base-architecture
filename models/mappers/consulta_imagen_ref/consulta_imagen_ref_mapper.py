from models.dto.consulta_imagen_ref.consulta_imagen_ref_entrada_dto import ConsultaImagenRefEntradaDTO
from models.dto.consulta_imagen_ref.consulta_imagen_ref_salida_dto import ConsultaImagenRefSalidaDTO
from models.entity.embebidos.consulta_imagen_ref import ConsultaImagenRef
from models.entity.imagen_entity import ImagenEntity


class ConsultaImagenRefMapper:
    @staticmethod
    def toEntity(
        dto: ConsultaImagenRefEntradaDTO, *, imagen: ImagenEntity
    ) -> ConsultaImagenRef:
        return ConsultaImagenRef(
            imagen_id=dto.imagen_id,
            codigo_imagen=imagen.codigo_imagen,
        )

    @staticmethod
    def toResponseDTO(entity: ConsultaImagenRef) -> ConsultaImagenRefSalidaDTO:
        return ConsultaImagenRefSalidaDTO(
            imagen_id=entity.imagen_id,
            codigo_imagen=entity.codigo_imagen,
        )

    @staticmethod
    def toResponseDTOList(entities: list[ConsultaImagenRef]) -> list[ConsultaImagenRefSalidaDTO]:
        return [ConsultaImagenRefMapper.toResponseDTO(entity) for entity in entities]
