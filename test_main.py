import json
from datetime import date
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from ollama import ResponseError

from app import llm
from app.extractores import detectar_estado, extraer_fecha, extraer_numero
from app.main import app
from app.modelos import EstadoReserva

cliente = TestClient(app)


class LLMFalso:
    def __init__(self, *respuestas):
        self.respuestas = list(respuestas)
        self.llamadas = 0

    def chat(self, **kwargs):
        self.llamadas += 1
        respuesta = self.respuestas.pop(0)
        if isinstance(respuesta, Exception):
            raise respuesta
        return SimpleNamespace(message=SimpleNamespace(content=respuesta))


@pytest.fixture(autouse=True)
def llm_caido(monkeypatch):
    falso = LLMFalso(*[ConnectionError("Ollama no disponible")] * 5)
    monkeypatch.setattr(llm, "cliente_llm", falso)
    return falso


def usar_llm(monkeypatch, *respuestas):
    falso = LLMFalso(*respuestas)
    monkeypatch.setattr(llm, "cliente_llm", falso)
    return falso


def test_usa_la_respuesta_del_llm(monkeypatch):
    falso = usar_llm(
        monkeypatch,
        json.dumps({"numero_reserva": "A-77", "estado": "modificada", "fecha": "2026-12-20"}),
    )
    respuesta = cliente.post(
        "/mensajes", json={"texto": "El huésped de la A-77 cambió su llegada al 20 de diciembre"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "numero_reserva": "A-77",
        "estado": "modificada",
        "fecha": "2026-12-20",
    }
    assert falso.llamadas == 1


def test_reintenta_si_el_llm_devuelve_json_invalido(monkeypatch):
    falso = usar_llm(
        monkeypatch,
        "esto no es json",
        json.dumps({"numero_reserva": "4821", "estado": "cancelada", "fecha": None}),
    )
    respuesta = cliente.post("/mensajes", json={"texto": "La reserva 4821 fue cancelada"})
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "cancelada"
    assert falso.llamadas == 2


def test_usa_regex_si_el_llm_falla_dos_veces(monkeypatch):
    falso = usar_llm(
        monkeypatch,
        json.dumps({"numero_reserva": "4821", "estado": "perdida"}),
        json.dumps({"estado": "cancelada"}),
    )
    respuesta = cliente.post("/mensajes", json={"texto": "Reserva 4821 confirmada el 15/10/2026"})
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "numero_reserva": "4821",
        "estado": "confirmada",
        "fecha": "2026-10-15",
    }
    assert falso.llamadas == 2


def test_no_reintenta_si_ollama_devuelve_error(monkeypatch):
    falso = usar_llm(monkeypatch, ResponseError("model not found", 404))
    respuesta = cliente.post("/mensajes", json={"texto": "La reserva 4821 fue cancelada"})
    assert respuesta.status_code == 200
    assert respuesta.json()["numero_reserva"] == "4821"
    assert falso.llamadas == 1


def test_llm_caido_usa_regex(llm_caido):
    respuesta = cliente.post("/mensajes", json={"texto": "La reserva 4821 fue cancelada"})
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "cancelada"
    assert llm_caido.llamadas == 1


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
