import logging
import os
import re
from datetime import date
from enum import Enum

import httpx
from fastapi import FastAPI, HTTPException
from ollama import Client, ResponseError
from pydantic import BaseModel, Field, ValidationError

logger = logging.getLogger("msgparser")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODELO = os.getenv("OLLAMA_MODELO", "llama3.2")
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "30"))
INTENTOS_LLM = 2

INSTRUCCIONES_LLM = (
    "Extrae los datos de la reserva del mensaje del usuario y responde solo con JSON. "
    "numero_reserva: el número de la reserva como texto. "
    "estado: confirmada, cancelada, modificada o pendiente. "
    "fecha: la fecha mencionada en formato AAAA-MM-DD, o null si no aparece."
)


class EstadoReserva(str, Enum):
    confirmada = "confirmada"
    cancelada = "cancelada"
    modificada = "modificada"
    pendiente = "pendiente"


class MensajeEntrada(BaseModel):
    texto: str = Field(min_length=5)


class DatosReserva(BaseModel):
    numero_reserva: str = Field(min_length=1)
    estado: EstadoReserva
    fecha: date | None = None


PATRON_NUMERO = re.compile(
    r"(?:reserva|#)\s*(?:(?:n[úu]mero|n[°º.o]*)\s*)?#?\s*(\d{3,})",
    re.IGNORECASE,
)
PATRON_FECHA_ISO = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
PATRON_FECHA = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b")

PALABRAS_ESTADO = {
    EstadoReserva.cancelada: ("cancelada", "cancelado", "cancelación", "cancelacion", "anulada"),
    EstadoReserva.modificada: ("modificada", "modificado", "modificación", "modificacion", "cambio"),
    EstadoReserva.confirmada: ("confirmada", "confirmado", "confirmación", "confirmacion"),
}

cliente_llm = Client(host=OLLAMA_URL, timeout=OLLAMA_TIMEOUT)


def extraer_numero(texto: str) -> str | None:
    coincidencia = PATRON_NUMERO.search(texto)
    return coincidencia.group(1) if coincidencia else None


def detectar_estado(texto: str) -> EstadoReserva:
    texto = texto.lower()
    for estado, palabras in PALABRAS_ESTADO.items():
        if any(palabra in texto for palabra in palabras):
            return estado
    return EstadoReserva.pendiente


def extraer_fecha(texto: str) -> date | None:
    if coincidencia := PATRON_FECHA_ISO.search(texto):
        anio, mes, dia = coincidencia.groups()
    elif coincidencia := PATRON_FECHA.search(texto):
        dia, mes, anio = coincidencia.groups()
    else:
        return None
    try:
        return date(int(anio), int(mes), int(dia))
    except ValueError:
        return None


def extraer_con_regex(texto: str) -> DatosReserva | None:
    numero = extraer_numero(texto)
    if numero is None:
        return None
    return DatosReserva(
        numero_reserva=numero,
        estado=detectar_estado(texto),
        fecha=extraer_fecha(texto),
    )


def extraer_con_llm(texto: str) -> DatosReserva:
    respuesta = cliente_llm.chat(
        model=OLLAMA_MODELO,
        messages=[
            {"role": "system", "content": INSTRUCCIONES_LLM},
            {"role": "user", "content": texto},
        ],
        format=DatosReserva.model_json_schema(),
        options={"temperature": 0},
    )
    return DatosReserva.model_validate_json(respuesta.message.content)


def extraer_datos(texto: str) -> DatosReserva | None:
    for intento in range(1, INTENTOS_LLM + 1):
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
