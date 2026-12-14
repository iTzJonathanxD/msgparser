from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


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


class OrigenDatos(str, Enum):
    llm = "llm"
    regex = "regex"


class ResultadoReserva(DatosReserva):
    origen: OrigenDatos
