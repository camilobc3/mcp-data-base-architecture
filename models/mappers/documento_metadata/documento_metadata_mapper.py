from models.dto.documento_metadata.documento_metadata_entrada_dto import (
    DocumentoMetadataEntradaDTO,
)
from models.dto.documento_metadata.documento_metadata_salida_dto import (
    DocumentoMetadataSalidaDTO,
)
from models.entity.embebidos.documento_metadata import DocumentoMetadata


class DocumentoMetadataMapper:
    @staticmethod
    def toEntity(dto: DocumentoMetadataEntradaDTO) -> DocumentoMetadata:
        return DocumentoMetadata(
            vehiculo_id=dto.vehiculo_id,
            categoria=dto.categoria,
            marca=dto.marca,
            modelo_vehiculo=dto.modelo_vehiculo,
            tipo_vehiculo=dto.tipo_vehiculo,
            modo_transporte=dto.modo_transporte,
            ambito=dto.ambito,
        )

    @staticmethod
    def toResponseDTO(entity: DocumentoMetadata) -> DocumentoMetadataSalidaDTO:
        return DocumentoMetadataSalidaDTO(
            vehiculo_id=entity.vehiculo_id,
            categoria=entity.categoria,
            marca=entity.marca,
            modelo_vehiculo=entity.modelo_vehiculo,
            tipo_vehiculo=entity.tipo_vehiculo,
            modo_transporte=entity.modo_transporte,
            ambito=entity.ambito,
        )

    @staticmethod
    def toResponseDTOList(
        entities: list[DocumentoMetadata],
    ) -> list[DocumentoMetadataSalidaDTO]:
        return [DocumentoMetadataMapper.toResponseDTO(entity) for entity in entities]
