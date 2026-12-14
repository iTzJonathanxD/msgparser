import re
from datetime import date
from enum import Enum

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


class EstadoReserva(str, Enum):
    confirmada = "confirmada"
    cancelada = "cancelada"
    modificada = "modificada"
    pendiente = "pendiente"


class MensajeEntrada(BaseModel):
    texto: str = Field(min_length=5)


class DatosReserva(BaseModel):
    numero_reserva: str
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


app = FastAPI(title="MsgParser")


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.post("/mensajes", response_model=DatosReserva)
def procesar_mensaje(mensaje: MensajeEntrada) -> DatosReserva:
    numero = extraer_numero(mensaje.texto)
    if numero is None:
        raise HTTPException(
            status_code=422,
            detail="No se encontró el número de reserva en el mensaje",
        )
    return DatosReserva(
        numero_reserva=numero,
        estado=detectar_estado(mensaje.texto),
        fecha=extraer_fecha(mensaje.texto),
    )
