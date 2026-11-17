import logging
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

from bson.errors import InvalidDocument
from fastmcp.exceptions import ToolError
from pydantic import ValidationError
from pymongo.errors import DuplicateKeyError, PyMongoError


logger = logging.getLogger(__name__)
P = ParamSpec("P")
R = TypeVar("R")


def manejar_errores_mcp(function: Callable[P, R]) -> Callable[P, R]:
    @wraps(function)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return function(*args, **kwargs)
        except ToolError:
            raise
        except ValidationError as error:
            logger.exception("Datos incompatibles al ejecutar %s", function.__name__)
            raise ToolError("Los datos almacenados no coinciden con el modelo actual. Revise el registro del servidor.") from error
        except DuplicateKeyError as error:
            logger.exception("Conflicto al ejecutar %s", function.__name__)
            raise ToolError("La operacion entra en conflicto con un registro existente.") from error
        except PyMongoError as error:
            logger.exception("Error de MongoDB al ejecutar %s", function.__name__)
            raise ToolError("No fue posible completar la operacion en MongoDB. Revise la conexion y el registro del servidor.") from error
        except ValueError as error:
            raise ToolError(str(error).strip() or "Los argumentos de la operacion no son validos.") from error
        except (InvalidDocument, OverflowError) as error:
            logger.exception("Documento BSON incompatible al ejecutar %s", function.__name__)
            raise ToolError("Los datos no pueden almacenarse como un documento BSON valido.") from error
        except Exception as error:
            logger.exception("Error inesperado al ejecutar %s", function.__name__)
            raise ToolError("No se pudo completar la operacion. Revise el registro del servidor.") from error

    return wrapped
