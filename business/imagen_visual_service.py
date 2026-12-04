from __future__ import annotations

from data.image_storage_client import DownloadedImage, ImageStorageClient
from models.dto.busqueda_vectorial.imagen_resultado_dto import ImagenResultadoBusquedaDTO


class ImagenVisualService:
    _MAX_IMAGES = 3
    _MAX_TOTAL_BYTES = 10 * 1024 * 1024

    def __init__(
        self,
        *,
        image_storage_client: ImageStorageClient | None = None,
    ) -> None:
        self.image_storage_client = image_storage_client or ImageStorageClient()

    def adjuntar_imagenes(
        self,
        resultados: list[ImagenResultadoBusquedaDTO],
    ) -> list[tuple[ImagenResultadoBusquedaDTO, DownloadedImage]]:
        if len(resultados) > self._MAX_IMAGES:
            raise ValueError(f"Se permite mostrar un máximo de {self._MAX_IMAGES} imágenes")

        displayed: list[tuple[ImagenResultadoBusquedaDTO, DownloadedImage]] = []
        total_bytes = 0
        for result in resultados:
            downloaded = self.image_storage_client.download(result.url_storage)
            total_bytes += len(downloaded.data)
            if total_bytes > self._MAX_TOTAL_BYTES:
                raise ValueError("La respuesta supera el límite total de imágenes de 10 MiB")
            displayed.append((result, downloaded))
        return displayed
