from ollama import Client

from app.config import configuracion
from app.modelos import DatosReserva

INSTRUCCIONES_LLM = (
    "Extrae los datos de la reserva del mensaje del usuario y responde solo con JSON. "
    "numero_reserva: el número de la reserva como texto. "
    "estado: confirmada, cancelada, modificada o pendiente. "
    "fecha: la fecha mencionada en formato AAAA-MM-DD, o null si no aparece.\n\n"
    "Ejemplos:\n"
    'Mensaje: "El pedido de reserva 501 quedó anulado" -> '
    '{"numero_reserva": "501", "estado": "cancelada", "fecha": null}\n'
    'Mensaje: "Booking 777 confirmed for 2030-02-01" -> '
    '{"numero_reserva": "777", "estado": "confirmada", "fecha": "2030-02-01"}'
)

cliente_llm = Client(host=configuracion.url, timeout=configuracion.timeout)


def extraer_con_llm(texto: str) -> DatosReserva:
    respuesta = cliente_llm.chat(
        model=configuracion.modelo,
        messages=[
            {"role": "system", "content": INSTRUCCIONES_LLM},
            {"role": "user", "content": texto},
        ],
        format=DatosReserva.model_json_schema(),
        options={"temperature": 0},
    )
    return DatosReserva.model_validate_json(respuesta.message.content)
