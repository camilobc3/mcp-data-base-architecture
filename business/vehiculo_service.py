from business._service_utils import contador_para
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.vehiculo_repository import VehiculoRepository
from models.dto.bus.bus_entrada_dto import BusEntradaDTO
from models.dto.cable.cable_entrada_dto import CableEntradaDTO
from models.dto.metro.metro_entrada_dto import MetroEntradaDTO
from models.dto.vehiculo.vehiculo_entrada_dto import VehiculoEntradaDTO
from models.dto.vehiculo.vehiculo_salida_dto import VehiculoSalidaDTO
from models.dto.vehiculo.vehiculo_update_dto import VehiculoUpdateDTO
from models.entity.vehiculo_entity import VehiculoEntity
from models.mappers.vehiculo.vehiculo_mapper import VehiculoMapper


class VehiculoService:
    def __init__(
        self,
        repository: VehiculoRepository | None = None,
        contador_service: ContadorService | None = None,
    ) -> None:
        self.repository = repository if repository is not None else VehiculoRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )

    @staticmethod
    def _validar_detalles(dto: VehiculoEntradaDTO) -> None:
        tipo_detalles = {
            "BUS": BusEntradaDTO,
            "METRO": MetroEntradaDTO,
            "CABLE_AEREO": CableEntradaDTO,
        }.get(dto.tipo_vehiculo)
        if tipo_detalles is None or not isinstance(dto.detalles_especificos, tipo_detalles):
            raise ValueError("Los detalles especificos no corresponden al tipo de vehiculo")

    def crear_vehiculo(self, dto: VehiculoEntradaDTO) -> VehiculoSalidaDTO:
        self._validar_detalles(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        vehiculo = VehiculoMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.create(to_document(vehiculo))
        return VehiculoMapper.toResponseDTO(from_document(VehiculoEntity, saved))

    def listar_vehiculos(self, limit: int = 100, offset: int = 0) -> list[VehiculoSalidaDTO]:
        return VehiculoMapper.toResponseDTOList([
            from_document(VehiculoEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ])

    def obtener_vehiculo(self, entity_id: int) -> VehiculoSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            VehiculoMapper.toResponseDTO(from_document(VehiculoEntity, item))
            if item is not None else None
        )

    def actualizar_vehiculo(
        self, entity_id: int, dto: VehiculoUpdateDTO
    ) -> VehiculoSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        self._validar_detalles(dto)
        vehiculo = VehiculoMapper.toEntity(dto, entity_id=entity_id)
        saved = self.repository.update(entity_id, to_document(vehiculo))
        return (
            VehiculoMapper.toResponseDTO(from_document(VehiculoEntity, saved))
            if saved is not None else None
        )

    def eliminar_vehiculo(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
