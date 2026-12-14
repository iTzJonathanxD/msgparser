# MsgParser

API en FastAPI que lee mensajes de reservas y devuelve los datos en formato estructurado: número de reserva, estado y fecha.

## Requisitos

- Python 3.10 o superior

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac o Linux
pip install -r requirements.txt
```

## Uso

```bash
fastapi dev main.py
```

La documentación interactiva queda en http://127.0.0.1:8000/docs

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
{"numero_reserva": "5512", "estado": "confirmada", "fecha": "2026-10-15"}
```

Si el mensaje no trae número de reserva, la API responde 422.

## Pruebas

```bash
pytest
```
