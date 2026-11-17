from business._service_utils import contador_para, obtener_entidad, repositorio_relacionado
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.mantenimiento_repository import MantenimientoRepository
from data.mecanico_repository import MecanicoRepository
from data.vehiculo_repository import VehiculoRepository
from models.dto.mantenimiento.mantenimiento_entrada_dto import MantenimientoEntradaDTO
from models.dto.mantenimiento.mantenimiento_salida_dto import MantenimientoSalidaDTO
from models.dto.mantenimiento.mantenimiento_update_dto import MantenimientoUpdateDTO
from models.entity.mantenimiento_entity import MantenimientoEntity
from models.entity.mecanico_entity import MecanicoEntity
from models.entity.vehiculo_entity import VehiculoEntity
from models.mappers.mantenimiento.mantenimiento_mapper import MantenimientoMapper


class MantenimientoService:
    def __init__(
        self,
        repository: MantenimientoRepository | None = None,
        contador_service: ContadorService | None = None,
        *,
        vehiculo_repository: VehiculoRepository | None = None,
        mecanico_repository: MecanicoRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else MantenimientoRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )
        self.vehiculo_repository = (
            vehiculo_repository if vehiculo_repository is not None
            else repositorio_relacionado(self.repository, VehiculoRepository)
        )
        self.mecanico_repository = (
            mecanico_repository if mecanico_repository is not None
            else repositorio_relacionado(self.repository, MecanicoRepository)
        )

    def _resolver_relaciones(
        self, dto: MantenimientoEntradaDTO
    ) -> tuple[VehiculoEntity, MecanicoEntity]:
        vehiculo = obtener_entidad(self.vehiculo_repository, dto.vehiculo_id, VehiculoEntity)
        mecanico = obtener_entidad(self.mecanico_repository, dto.mecanico_id, MecanicoEntity)
        return vehiculo, mecanico

    def crear_mantenimiento(self, dto: MantenimientoEntradaDTO) -> MantenimientoSalidaDTO:
        vehiculo, mecanico = self._resolver_relaciones(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        entity = MantenimientoMapper.toEntity(
            dto, entity_id=entity_id, vehiculo=vehiculo, mecanico=mecanico,
            placa_o_identificador=vehiculo.placa_o_identificador,
        )
        saved = self.repository.create(to_document(entity))
        return MantenimientoMapper.toResponseDTO(from_document(MantenimientoEntity, saved))

    def listar_mantenimientos(
        self, limit: int = 100, offset: int = 0
    ) -> list[MantenimientoSalidaDTO]:
        entities = [
            from_document(MantenimientoEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ]
        return MantenimientoMapper.toResponseDTOList(entities)

    def obtener_mantenimiento(self, entity_id: int) -> MantenimientoSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            MantenimientoMapper.toResponseDTO(from_document(MantenimientoEntity, item))
            if item is not None else None
        )

    def actualizar_mantenimiento(
        self, entity_id: int, dto: MantenimientoUpdateDTO
    ) -> MantenimientoSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        vehiculo, mecanico = self._resolver_relaciones(dto)
        entity = MantenimientoMapper.toEntity(
            dto, entity_id=entity_id, vehiculo=vehiculo, mecanico=mecanico,
            placa_o_identificador=vehiculo.placa_o_identificador,
        )
        saved = self.repository.update(entity_id, to_document(entity))
        return (
            MantenimientoMapper.toResponseDTO(from_document(MantenimientoEntity, saved))
            if saved is not None else None
        )

    def eliminar_mantenimiento(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
