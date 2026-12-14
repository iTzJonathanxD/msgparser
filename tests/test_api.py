import json

from ollama import ResponseError


def test_usa_la_respuesta_del_llm(cliente, usar_llm):
    falso = usar_llm(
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
        "origen": "llm",
    }
    assert falso.llamadas == 1


def test_reintenta_si_el_llm_devuelve_json_invalido(cliente, usar_llm):
    falso = usar_llm(
        "esto no es json",
        json.dumps({"numero_reserva": "4821", "estado": "cancelada", "fecha": None}),
    )
    respuesta = cliente.post("/mensajes", json={"texto": "La reserva 4821 fue cancelada"})
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "cancelada"
    assert respuesta.json()["origen"] == "llm"
    assert falso.llamadas == 2


def test_usa_regex_si_el_llm_falla_dos_veces(cliente, usar_llm):
    falso = usar_llm(
        json.dumps({"numero_reserva": "4821", "estado": "perdida"}),
        json.dumps({"estado": "cancelada"}),
    )
    respuesta = cliente.post("/mensajes", json={"texto": "Reserva 4821 confirmada el 15/10/2026"})
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "numero_reserva": "4821",
        "estado": "confirmada",
        "fecha": "2026-10-15",
        "origen": "regex",
    }
    assert falso.llamadas == 2


def test_no_reintenta_si_ollama_devuelve_error(cliente, usar_llm):
    falso = usar_llm(ResponseError("model not found", 404))
    respuesta = cliente.post("/mensajes", json={"texto": "La reserva 4821 fue cancelada"})
    assert respuesta.status_code == 200
    assert respuesta.json()["numero_reserva"] == "4821"
    assert respuesta.json()["origen"] == "regex"
    assert falso.llamadas == 1


def test_llm_caido_usa_regex(cliente, llm_caido):
    respuesta = cliente.post("/mensajes", json={"texto": "La reserva 4821 fue cancelada"})
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "cancelada"
    assert respuesta.json()["origen"] == "regex"
    assert llm_caido.llamadas == 1


def test_mensaje_completo(cliente):
    respuesta = cliente.post(
        "/mensajes", json={"texto": "Reserva #5512 confirmada para el 15/10/2026"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "numero_reserva": "5512",
        "estado": "confirmada",
        "fecha": "2026-10-15",
        "origen": "regex",
    }


def test_texto_corto_devuelve_422(cliente):
    respuesta = cliente.post("/mensajes", json={"texto": "hi"})
    assert respuesta.status_code == 422


def test_mensaje_sin_numero_devuelve_422(cliente):
    respuesta = cliente.post("/mensajes", json={"texto": "Hola, quisiera información"})
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"] == "No se encontró el número de reserva en el mensaje"


def test_salud(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}
