from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import llm
from app.config import configuracion
from app.main import app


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
    monkeypatch.setattr(configuracion, "intentos", 2)
    falso = LLMFalso(*[ConnectionError("Ollama no disponible")] * 5)
    monkeypatch.setattr(llm, "cliente_llm", falso)
    return falso


@pytest.fixture
def usar_llm(monkeypatch):
    def configurar(*respuestas):
        falso = LLMFalso(*respuestas)
        monkeypatch.setattr(llm, "cliente_llm", falso)
        return falso

    return configurar


@pytest.fixture
def cliente():
    return TestClient(app)
