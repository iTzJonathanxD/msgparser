from datetime import date

import pytest

from app.extractores import detectar_estado, extraer_fecha, extraer_numero
from app.modelos import EstadoReserva


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("La reserva 4821 fue cancelada", "4821"),
        ("Reserva #5512 confirmada", "5512"),
        ("reserva nº 7781 modificada", "7781"),
        ("Reserva número 3300 recibida", "3300"),
        ("#9001 modificada", "9001"),
        ("Hola, quisiera información", None),
    ],
)
def test_extraer_numero(texto, esperado):
    assert extraer_numero(texto) == esperado


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("La reserva 4821 fue cancelada", EstadoReserva.cancelada),
        ("Reserva 5512 CONFIRMADA", EstadoReserva.confirmada),
        ("Cambio de fechas en la reserva 7781", EstadoReserva.modificada),
        ("Nueva reserva 3300 recibida", EstadoReserva.pendiente),
    ],
)
def test_detectar_estado(texto, esperado):
    assert detectar_estado(texto) == esperado


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("Llegada el 15/10/2026", date(2026, 10, 15)),
        ("Llegada el 2026-11-02", date(2026, 11, 2)),
        ("Llegada el 3-12-2026", date(2026, 12, 3)),
        ("Llegada el 31/02/2026", None),
        ("Sin fecha", None),
    ],
)
def test_extraer_fecha(texto, esperado):
    assert extraer_fecha(texto) == esperado
