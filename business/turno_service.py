from business._service_utils import contador_para, obtener_entidad, repositorio_relacionado
from business.contador_service import ContadorService
from data.conductor_repository import ConductorRepository
from data.entity_document import from_document, to_document
from data.ruta_repository import RutaRepository
from data.turno_repository import TurnoRepository
from data.vehiculo_repository import VehiculoRepository
from models.dto.turno.turno_entrada_dto import TurnoEntradaDTO
from models.dto.turno.turno_salida_dto import TurnoSalidaDTO
from models.dto.turno.turno_update_dto import TurnoUpdateDTO
from models.entity.conductor_entity import ConductorEntity
from models.entity.ruta_entity import RutaEntity
from models.entity.turno_entity import TurnoEntity
from models.entity.vehiculo_entity import VehiculoEntity
from models.mappers.turno.turno_mapper import TurnoMapper


class TurnoService:
    def __init__(
        self,
        repository: TurnoRepository | None = None,
        contador_service: ContadorService | None = None,
        *,
        conductor_repository: ConductorRepository | None = None,
        vehiculo_repository: VehiculoRepository | None = None,
        ruta_repository: RutaRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else TurnoRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )
        self.conductor_repository = (
            conductor_repository if conductor_repository is not None
            else repositorio_relacionado(self.repository, ConductorRepository)
        )
        self.vehiculo_repository = (
            vehiculo_repository if vehiculo_repository is not None
            else repositorio_relacionado(self.repository, VehiculoRepository)
        )
        self.ruta_repository = (
            ruta_repository if ruta_repository is not None
            else repositorio_relacionado(self.repository, RutaRepository)
        )

    def _resolver_relaciones(
        self, dto: TurnoEntradaDTO
    ) -> tuple[ConductorEntity, VehiculoEntity, RutaEntity]:
        conductor = obtener_entidad(self.conductor_repository, dto.conductor_id, ConductorEntity)
        vehiculo = obtener_entidad(self.vehiculo_repository, dto.vehiculo_id, VehiculoEntity)
        ruta = obtener_entidad(self.ruta_repository, dto.ruta_id, RutaEntity)
        return conductor, vehiculo, ruta

    def crear_turno(self, dto: TurnoEntradaDTO) -> TurnoSalidaDTO:
        conductor, vehiculo, ruta = self._resolver_relaciones(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        entity = TurnoMapper.toEntity(
            dto, entity_id=entity_id, conductor=conductor, vehiculo=vehiculo, ruta=ruta,
            placa_o_identificador=vehiculo.placa_o_identificador,
        )
        saved = self.repository.create(to_document(entity))
        return TurnoMapper.toResponseDTO(from_document(TurnoEntity, saved))

    def listar_turnos(self, limit: int = 100, offset: int = 0) -> list[TurnoSalidaDTO]:
        entities = [
            from_document(TurnoEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ]
        return TurnoMapper.toResponseDTOList(entities)

    def obtener_turno(self, entity_id: int) -> TurnoSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            TurnoMapper.toResponseDTO(from_document(TurnoEntity, item))
            if item is not None else None
        )

    def actualizar_turno(
        self, entity_id: int, dto: TurnoUpdateDTO
    ) -> TurnoSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        conductor, vehiculo, ruta = self._resolver_relaciones(dto)
        entity = TurnoMapper.toEntity(
            dto, entity_id=entity_id, conductor=conductor, vehiculo=vehiculo, ruta=ruta,
            placa_o_identificador=vehiculo.placa_o_identificador,
        )
        saved = self.repository.update(entity_id, to_document(entity))
        return (
            TurnoMapper.toResponseDTO(from_document(TurnoEntity, saved))
            if saved is not None else None
        )

    def eliminar_turno(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
