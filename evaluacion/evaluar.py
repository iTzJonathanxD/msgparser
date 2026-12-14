import argparse
import json
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from ollama import ResponseError
from pydantic import ValidationError

from app.config import configuracion
from app.extractores import extraer_con_regex
from app.llm import cliente_llm, extraer_con_llm
from app.modelos import DatosReserva

RUTA_MENSAJES = Path(__file__).parent / "mensajes.jsonl"
CAMPOS = ("numero_reserva", "estado", "fecha")

Extractor = Callable[[str], DatosReserva | None]


@dataclass
class Caso:
    texto: str
    esperado: DatosReserva


@dataclass
class Resultado:
    metodo: str
    total: int = 0
    completos: int = 0
    segundos: float = 0.0
    aciertos: dict[str, int] = field(default_factory=lambda: dict.fromkeys(CAMPOS, 0))
    fallos: list[tuple[Caso, DatosReserva | None]] = field(default_factory=list)

    def porcentaje(self, cantidad: int) -> str:
        return f"{100 * cantidad / self.total:.0f}%" if self.total else "-"

    def tiempo_medio(self) -> float:
        return self.segundos / self.total if self.total else 0.0


def cargar_casos(ruta: Path = RUTA_MENSAJES) -> list[Caso]:
    casos = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            dato = json.loads(linea)
            casos.append(Caso(dato["texto"], DatosReserva.model_validate(dato["esperado"])))
    return casos


def comparar(esperado: DatosReserva, obtenido: DatosReserva | None) -> dict[str, bool]:
    if obtenido is None:
        return dict.fromkeys(CAMPOS, False)
    return {
        "numero_reserva": esperado.numero_reserva.strip().upper()
        == obtenido.numero_reserva.strip().upper(),
        "estado": esperado.estado == obtenido.estado,
        "fecha": esperado.fecha == obtenido.fecha,
    }


def evaluar(metodo: str, extractor: Extractor, casos: list[Caso]) -> Resultado:
    resultado = Resultado(metodo)
    for caso in casos:
        inicio = time.perf_counter()
        try:
            obtenido = extractor(caso.texto)
        except (ValidationError, ResponseError):
            obtenido = None
        resultado.segundos += time.perf_counter() - inicio
        resultado.total += 1
        campos = comparar(caso.esperado, obtenido)
        for campo, correcto in campos.items():
            resultado.aciertos[campo] += correcto
        if all(campos.values()):
            resultado.completos += 1
        else:
            resultado.fallos.append((caso, obtenido))
    return resultado


def tabla_markdown(resultados: list[Resultado]) -> str:
    lineas = [
        "| Método | Número | Estado | Fecha | Todo correcto | Tiempo medio |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        celdas = [r.porcentaje(r.aciertos[campo]) for campo in CAMPOS]
        lineas.append(
            f"| {r.metodo} | {' | '.join(celdas)} | {r.porcentaje(r.completos)} "
            f"| {r.tiempo_medio():.2f} s |"
        )
    return "\n".join(lineas)


def describir(datos: DatosReserva | None) -> str:
    if datos is None:
        return "sin resultado"
    return f"{datos.numero_reserva} · {datos.estado.value} · {datos.fecha or 'sin fecha'}"


def detalle_fallos(resultado: Resultado) -> str:
    if not resultado.fallos:
        return f"### {resultado.metodo}\n\nSin fallos."
    lineas = [f"### {resultado.metodo}", ""]
    for caso, obtenido in resultado.fallos:
        lineas.append(f"- {caso.texto}")
        lineas.append(f"  - esperado: {describir(caso.esperado)}")
        lineas.append(f"  - obtenido: {describir(obtenido)}")
    return "\n".join(lineas)


def comprobar_ollama() -> str | None:
    try:
        cliente_llm.show(configuracion.modelo)
    except ConnectionError:
        return f"No se pudo conectar con Ollama en {configuracion.url}. ¿Está en ejecución?"
    except ResponseError:
        return (
            f"El modelo {configuracion.modelo} no está descargado. "
            f"Ejecuta: ollama pull {configuracion.modelo}"
        )
    return None


def main(argumentos: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compara la extracción con el LLM y con regex.")
    parser.add_argument("--salida", type=Path, help="guarda el informe en Markdown en esta ruta")
    args = parser.parse_args(argumentos)

    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")

    if error := comprobar_ollama():
        print(error, file=sys.stderr)
        return 1

    casos = cargar_casos()
    extraer_con_llm(casos[0].texto)
    resultados = [
        evaluar(f"LLM ({configuracion.modelo})", extraer_con_llm, casos),
        evaluar("Regex", extraer_con_regex, casos),
    ]

    informe = "\n\n".join(
        [
            "# Resultados de la evaluación",
            f"{len(casos)} mensajes etiquetados en `evaluacion/mensajes.jsonl`. "
            "El tiempo medio se mide con el modelo ya cargado en memoria.",
            tabla_markdown(resultados),
            "## Fallos",
            *(detalle_fallos(r) for r in resultados),
        ]
    )
    print(informe)
    if args.salida:
        args.salida.write_text(informe + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
