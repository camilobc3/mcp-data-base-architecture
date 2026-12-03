from dataclasses import dataclass


@dataclass
class ImagenEmbeddingBusquedaEntity:
    embedding_imagen: list[float] | None
