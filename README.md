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

## Pruebas

```bash
pytest
```
