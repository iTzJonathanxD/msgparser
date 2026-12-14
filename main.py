import logging

import httpx
from fastapi import FastAPI, HTTPException
from ollama import ResponseError
from pydantic import ValidationError

from app.config import configuracion
from app.extractores import extraer_con_regex
from app.llm import extraer_con_llm
from app.modelos import DatosReserva, MensajeEntrada

logger = logging.getLogger("msgparser")


def extraer_datos(texto: str) -> DatosReserva | None:
    for intento in range(1, configuracion.intentos + 1):
        try:
            return extraer_con_llm(texto)
        except ValidationError as error:
            logger.warning("El LLM devolvió datos inválidos (intento %d): %s", intento, error)
        except (ConnectionError, ResponseError, httpx.HTTPError) as error:
            logger.warning("No se pudo consultar el LLM: %s", error)
            break
    logger.info("Usando extracción con regex como respaldo")
    return extraer_con_regex(texto)


app = FastAPI(title="MsgParser")


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.post("/mensajes", response_model=DatosReserva)
def procesar_mensaje(mensaje: MensajeEntrada) -> DatosReserva:
    datos = extraer_datos(mensaje.texto)
    if datos is None:
        raise HTTPException(
            status_code=422,
            detail="No se encontró el número de reserva en el mensaje",
        )
    return datos
