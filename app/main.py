from fastapi import FastAPI, HTTPException

from app.modelos import MensajeEntrada, ResultadoReserva
from app.procesador import extraer_datos

app = FastAPI(
    title="MsgParser",
    description="Extrae número, estado y fecha de mensajes de reservas con un LLM local.",
    version="0.1.0",
)


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.post("/mensajes", response_model=ResultadoReserva)
def procesar_mensaje(mensaje: MensajeEntrada) -> ResultadoReserva:
    datos = extraer_datos(mensaje.texto)
    if datos is None:
        raise HTTPException(
            status_code=422,
            detail="No se encontró el número de reserva en el mensaje",
        )
    return datos
