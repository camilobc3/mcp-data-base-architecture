from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.estacion.estacion_resumen_dto import EstacionResumenDTO
from models.dto.tarjeta.tarjeta_resumen_dto import TarjetaResumenDTO
from models.dto.vendedor.vendedor_resumen_dto import VendedorResumenDTO


class RecargaSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    tarjeta: TarjetaResumenDTO
    vendedor: VendedorResumenDTO
    fecha_hora: datetime
    monto: float
    forma_pago: str
    estacion: EstacionResumenDTO
