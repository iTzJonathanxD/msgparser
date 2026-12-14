import logging

import httpx
from ollama import ResponseError
from pydantic import ValidationError

from app.config import configuracion
from app.extractores import extraer_con_regex
from app.llm import extraer_con_llm
from app.modelos import DatosReserva, OrigenDatos, ResultadoReserva

logger = logging.getLogger("msgparser")


def con_origen(datos: DatosReserva, origen: OrigenDatos) -> ResultadoReserva:
    return ResultadoReserva(**datos.model_dump(), origen=origen)


def extraer_datos(texto: str) -> ResultadoReserva | None:
    for intento in range(1, configuracion.intentos + 1):
        try:
            datos = extraer_con_llm(texto)
        except ValidationError as error:
            logger.warning("El LLM devolvió datos inválidos (intento %d): %s", intento, error)
        except (ConnectionError, ResponseError, httpx.HTTPError) as error:
            logger.warning("No se pudo consultar el LLM: %s", error)
            break
        else:
            return con_origen(datos, OrigenDatos.llm)
    logger.info("Usando extracción con regex como respaldo")
    datos = extraer_con_regex(texto)
    return con_origen(datos, OrigenDatos.regex) if datos else None
