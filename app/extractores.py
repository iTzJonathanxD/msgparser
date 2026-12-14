import re
from datetime import date

from app.modelos import DatosReserva, EstadoReserva

PATRON_NUMERO = re.compile(
    r"(?:reserva|#)\s*(?:(?:n[úu]mero|n[°º.o]*)\s*)?#?\s*(\d{3,})",
    re.IGNORECASE,
)
PATRON_FECHA_ISO = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
PATRON_FECHA = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b")

PALABRAS_ESTADO = {
    EstadoReserva.cancelada: ("cancelada", "cancelado", "cancelación", "cancelacion", "anulada"),
    EstadoReserva.modificada: (
        "modificada",
        "modificado",
        "modificación",
        "modificacion",
        "cambio",
    ),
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


def extraer_con_regex(texto: str) -> DatosReserva | None:
    numero = extraer_numero(texto)
    if numero is None:
        return None
    return DatosReserva(
        numero_reserva=numero,
        estado=detectar_estado(texto),
        fecha=extraer_fecha(texto),
    )
