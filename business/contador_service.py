from data.contador_repository import ContadorRepository


class ContadorService:
    def __init__(self, repository: ContadorRepository | None = None) -> None:
        self.repository = repository if repository is not None else ContadorRepository()

    def obtenerSiguienteId(self, nombre_coleccion: str) -> int:
        return self.repository.obtenerSiguienteId(nombre_coleccion)
