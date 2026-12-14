from datetime import date
from enum import Enum

from fastapi import FastAPI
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


app = FastAPI(title="MsgParser")


@app.post("/mensajes", response_model=DatosReserva)
def procesar_mensaje(mensaje: MensajeEntrada) -> DatosReserva:
    return DatosReserva(numero_reserva="0000", estado=EstadoReserva.pendiente)
