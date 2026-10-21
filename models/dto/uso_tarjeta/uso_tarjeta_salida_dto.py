from datetime import datetime

from pydantic import Field

from models.dto.common_dto import DTOBase
from models.dto.tarjeta.tarjeta_resumen_dto import TarjetaResumenDTO
from models.dto.torniquete.torniquete_resumen_dto import TorniqueteResumenDTO


class UsoTarjetaSalidaDTO(DTOBase):
    id: int = Field(alias="_id")
    tarjeta: TarjetaResumenDTO
    fecha_hora: datetime
    monto_descontado: float
    saldo_resultante: float
    torniquete: TorniqueteResumenDTO
