# MsgParser

[![CI](https://github.com/iTzJonathanxD/msgparser/actions/workflows/ci.yml/badge.svg)](https://github.com/iTzJonathanxD/msgparser/actions/workflows/ci.yml)

API en FastAPI que lee mensajes de reservas y devuelve los datos en formato estructurado: número de reserva, estado y fecha.

## Cómo funciona

1. El mensaje se envía a un modelo local de [Ollama](https://ollama.com) con el esquema JSON de `DatosReserva` como formato de salida obligatorio.
2. La respuesta del modelo se valida con Pydantic. Si el JSON es inválido o no cumple el esquema, se reintenta una vez.
3. Si el modelo sigue fallando o Ollama no está disponible, se usa la extracción con expresiones regulares como respaldo.

## Requisitos

- Python 3.10 o superior
- [Ollama](https://ollama.com/download) con un modelo descargado (opcional: sin él la API usa solo regex)

```bash
ollama pull llama3.2
```

## Configuración

| Variable | Por defecto | Descripción |
|---|---|---|
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Dirección del servidor de Ollama |
| `OLLAMA_MODELO` | `llama3.2` | Modelo que extrae los datos |
| `OLLAMA_TIMEOUT` | `30` | Segundos máximos de espera por respuesta |
| `OLLAMA_INTENTOS` | `2` | Intentos con el LLM antes de usar regex |

Copia `.env.example` como `.env` y ajusta los valores. El archivo `.env` no se sube al repositorio.

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac o Linux
pip install -e ".[dev]"
```

## Uso

```bash
fastapi dev app/main.py
```

La documentación interactiva queda en http://127.0.0.1:8000/docs

## Docker

Levanta la API y Ollama con un solo comando. La primera vez descarga el modelo, unos 2 GB:

```bash
docker compose up --build
```

Con una GPU NVIDIA, agrega el archivo de GPU:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build
```

Para usar otro modelo, define `OLLAMA_MODELO` antes de levantar los servicios.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/salud` | Comprueba que la API está activa |
| POST | `/mensajes` | Procesa un mensaje y devuelve los datos de la reserva |

### Ejemplo

Petición:

```json
{"texto": "Reserva #5512 confirmada para el 15/10/2026"}
```

Respuesta:

```json
{"numero_reserva": "5512", "estado": "confirmada", "fecha": "2026-10-15", "origen": "llm"}
```

`origen` indica si los datos los extrajo el LLM (`llm`) o el respaldo con expresiones regulares (`regex`). Si el mensaje no trae número de reserva, la API responde 422.

## Evaluación

Para medir cuánto aporta el LLM, `evaluacion/mensajes.jsonl` contiene 30 mensajes etiquetados a mano: en español e inglés, con códigos alfanuméricos, fechas escritas en palabras y estados que se deducen del contexto. El script compara campo por campo lo que extrae cada método:

```bash
python -m evaluacion.evaluar --salida evaluacion/resultados.md
```

Resultados con `llama3.2` en una GPU de portátil (RTX 4050, 6 GB):

| Método | Número | Estado | Fecha | Todo correcto | Tiempo medio |
|---|---|---|---|---|---|
| LLM (llama3.2) | 100% | 100% | 100% | 100% | 0.48 s |
| Regex | 77% | 47% | 70% | 47% | 0.00 s |

El detalle de cada fallo está en [evaluacion/resultados.md](evaluacion/resultados.md).

### Cómo se mejoró el prompt

| Versión del prompt | Todo correcto | Problema |
|---|---|---|
| Solo instrucciones | 93% | Inventaba fechas en mensajes que no tenían ninguna |
| Instrucciones + "nunca inventes una fecha" | 77% | Empeoró: inventó fechas en más mensajes |
| Instrucciones + dos ejemplos (few-shot) | 100% | — |

Los ejemplos del prompt no forman parte del conjunto de evaluación. Con 30 mensajes el resultado es orientativo: un conjunto más grande daría una medida más fiable.

## Estructura

```
app/
  main.py         Endpoints de la API
  procesador.py   Orquesta el LLM, los reintentos y el respaldo con regex
  llm.py          Cliente de Ollama con salida estructurada
  extractores.py  Extracción con expresiones regulares
  modelos.py      Modelos de Pydantic
  config.py       Configuración desde variables de entorno o .env
evaluacion/       Mensajes etiquetados y script que compara LLM y regex
tests/            Pruebas con pytest (el LLM se simula)
```

## Pruebas

```bash
pytest
ruff check .
ruff format --check .
```

Las pruebas simulan el modelo, así que no necesitan Ollama en ejecución. GitHub Actions ejecuta el lint, el formato y las pruebas en Python 3.10, 3.11 y 3.12 en cada push, y además construye la imagen de Docker y comprueba que la API responde.
