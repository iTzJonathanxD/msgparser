from datetime import date

import pytest
from fastapi.testclient import TestClient

from main import EstadoReserva, app, detectar_estado, extraer_fecha, extraer_numero

cliente = TestClient(app)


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


def test_mensaje_completo():
    respuesta = cliente.post(
        "/mensajes", json={"texto": "Reserva #5512 confirmada para el 15/10/2026"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "numero_reserva": "5512",
        "estado": "confirmada",
        "fecha": "2026-10-15",
    }


def test_texto_corto_devuelve_422():
    respuesta = cliente.post("/mensajes", json={"texto": "hi"})
    assert respuesta.status_code == 422


def test_mensaje_sin_numero_devuelve_422():
    respuesta = cliente.post("/mensajes", json={"texto": "Hola, quisiera información"})
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"] == "No se encontró el número de reserva en el mensaje"


def test_salud():
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}
