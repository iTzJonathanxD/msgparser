from datetime import date

from app.modelos import DatosReserva, EstadoReserva
from evaluacion.evaluar import CAMPOS, Caso, cargar_casos, comparar, evaluar, tabla_markdown


def datos(numero="4821", estado=EstadoReserva.cancelada, fecha=None):
    return DatosReserva(numero_reserva=numero, estado=estado, fecha=fecha)


def test_el_conjunto_de_mensajes_es_valido():
    casos = cargar_casos()
    assert len(casos) == 30
    assert len({caso.texto for caso in casos}) == 30


def test_comparar_campo_por_campo():
    resultado = comparar(datos(fecha=date(2027, 1, 1)), datos(fecha=None))
    assert resultado == {"numero_reserva": True, "estado": True, "fecha": False}


def test_comparar_ignora_mayusculas_y_espacios_en_el_numero():
    assert comparar(datos(numero="BK-55"), datos(numero=" bk-55 "))["numero_reserva"]


def test_comparar_sin_resultado():
    assert comparar(datos(), None) == dict.fromkeys(CAMPOS, False)


def test_evaluar_cuenta_aciertos_y_fallos():
    casos = [Caso("primero", datos()), Caso("segundo", datos(numero="9999"))]
    resultado = evaluar("Fijo", lambda texto: datos(), casos)
    assert resultado.total == 2
    assert resultado.completos == 1
    assert resultado.aciertos == {"numero_reserva": 1, "estado": 2, "fecha": 2}
    assert [caso.texto for caso, _ in resultado.fallos] == ["segundo"]
    assert "| Fijo | 50% | 100% | 100% | 50% |" in tabla_markdown([resultado])


def test_evaluar_cuenta_como_fallo_cuando_no_hay_resultado():
    resultado = evaluar("Vacío", lambda texto: None, [Caso("texto", datos())])
    assert resultado.completos == 0
    assert resultado.fallos[0][1] is None
