from models.dto.bus.bus_entrada_dto import BusEntradaDTO
from models.dto.cable.cable_entrada_dto import CableEntradaDTO
from models.dto.common_dto import DTOBase
from models.dto.metro.metro_entrada_dto import MetroEntradaDTO


class VehiculoEntradaDTO(DTOBase):
    placa_o_identificador: str
    modelo: str
    marca: str
    a_fabricacion: int
    capacidad_max: int
    estado: str
    tipo_vehiculo: str
    detalles_especificos: BusEntradaDTO | CableEntradaDTO | MetroEntradaDTO
