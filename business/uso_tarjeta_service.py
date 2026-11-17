from business._service_utils import contador_para, obtener_entidad, repositorio_relacionado
from business.contador_service import ContadorService
from data.entity_document import from_document, to_document
from data.estacion_repository import EstacionRepository
from data.tarjeta_repository import TarjetaRepository
from data.uso_tarjeta_repository import UsoTarjetaRepository
from models.dto.uso_tarjeta.uso_tarjeta_entrada_dto import UsoTarjetaEntradaDTO
from models.dto.uso_tarjeta.uso_tarjeta_salida_dto import UsoTarjetaSalidaDTO
from models.dto.uso_tarjeta.uso_tarjeta_update_dto import UsoTarjetaUpdateDTO
from models.entity.embebidos.torniquete_entity import TorniqueteEntity
from models.entity.estacion_entity import EstacionEntity
from models.entity.tarjeta_entity import TarjetaEntity
from models.entity.uso_tarjeta_entity import UsoTarjetaEntity
from models.mappers.uso_tarjeta.uso_tarjeta_mapper import UsoTarjetaMapper


class UsoTarjetaService:
    def __init__(
        self,
        repository: UsoTarjetaRepository | None = None,
        contador_service: ContadorService | None = None,
        *,
        tarjeta_repository: TarjetaRepository | None = None,
        estacion_repository: EstacionRepository | None = None,
    ) -> None:
        self.repository = repository if repository is not None else UsoTarjetaRepository()
        self.contador_service = (
            contador_service if contador_service is not None else contador_para(self.repository)
        )
        self.tarjeta_repository = (
            tarjeta_repository if tarjeta_repository is not None
            else repositorio_relacionado(self.repository, TarjetaRepository)
        )
        self.estacion_repository = (
            estacion_repository if estacion_repository is not None
            else repositorio_relacionado(self.repository, EstacionRepository)
        )

    def _resolver_relaciones(
        self, dto: UsoTarjetaEntradaDTO
    ) -> tuple[TarjetaEntity, EstacionEntity, TorniqueteEntity]:
        tarjeta = obtener_entidad(self.tarjeta_repository, dto.tarjeta_id, TarjetaEntity)
        estacion = obtener_entidad(self.estacion_repository, dto.estacion_id, EstacionEntity)
        coincidencias = [
            torniquete for torniquete in estacion.torniquetes
            if torniquete.torniquete_id == dto.torniquete_id
        ]
        if len(coincidencias) != 1:
            raise ValueError(
                f"El torniquete con id {dto.torniquete_id} en la estacion con id "
                f"{dto.estacion_id} debe tener exactamente una coincidencia; "
                f"se encontraron {len(coincidencias)}"
            )
        torniquete = coincidencias[0]
        return tarjeta, estacion, torniquete

    def crear_uso_tarjeta(self, dto: UsoTarjetaEntradaDTO) -> UsoTarjetaSalidaDTO:
        tarjeta, estacion, torniquete = self._resolver_relaciones(dto)
        entity_id = self.contador_service.obtenerSiguienteId(self.repository.collection.name)
        entity = UsoTarjetaMapper.toEntity(
            dto, entity_id=entity_id, tarjeta=tarjeta, estacion=estacion, torniquete=torniquete
        )
        saved = self.repository.create(to_document(entity))
        return UsoTarjetaMapper.toResponseDTO(from_document(UsoTarjetaEntity, saved))

    def listar_usos_tarjeta(self, limit: int = 100, offset: int = 0) -> list[UsoTarjetaSalidaDTO]:
        entities = [
            from_document(UsoTarjetaEntity, item)
            for item in self.repository.findAll(limit=limit, offset=offset)
        ]
        return UsoTarjetaMapper.toResponseDTOList(entities)

    def obtener_uso_tarjeta(self, entity_id: int) -> UsoTarjetaSalidaDTO | None:
        item = self.repository.findById(entity_id)
        return (
            UsoTarjetaMapper.toResponseDTO(from_document(UsoTarjetaEntity, item))
            if item is not None else None
        )

    def actualizar_uso_tarjeta(
        self, entity_id: int, dto: UsoTarjetaUpdateDTO
    ) -> UsoTarjetaSalidaDTO | None:
        if self.repository.findById(entity_id) is None:
            return None
        tarjeta, estacion, torniquete = self._resolver_relaciones(dto)
        entity = UsoTarjetaMapper.toEntity(
            dto, entity_id=entity_id, tarjeta=tarjeta, estacion=estacion, torniquete=torniquete
        )
        saved = self.repository.update(entity_id, to_document(entity))
        return (
            UsoTarjetaMapper.toResponseDTO(from_document(UsoTarjetaEntity, saved))
            if saved is not None else None
        )

    def eliminar_uso_tarjeta(self, entity_id: int) -> bool:
        return self.repository.delete(entity_id)
