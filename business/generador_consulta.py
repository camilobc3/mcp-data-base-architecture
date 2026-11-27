from abc import ABC, abstractmethod


class GeneradorConsulta(ABC):
    @abstractmethod
    def generar(self, consulta: str, contexto: str) -> str:
        """Devuelve exclusivamente una consulta MongoDB en JSON."""
        raise NotImplementedError
