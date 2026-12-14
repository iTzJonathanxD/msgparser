import pytest
from pydantic import ValidationError

from app.config import Configuracion


def test_valores_por_defecto(monkeypatch):
    monkeypatch.delenv("OLLAMA_MODELO", raising=False)
    configuracion = Configuracion(_env_file=None)
    assert configuracion.modelo == "llama3.2"
    assert configuracion.intentos == 2


def test_lee_variables_de_entorno(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODELO", "qwen2.5:7b")
    monkeypatch.setenv("OLLAMA_TIMEOUT", "10")
    configuracion = Configuracion()
    assert configuracion.modelo == "qwen2.5:7b"
    assert configuracion.timeout == 10


def test_rechaza_timeout_negativo(monkeypatch):
    monkeypatch.setenv("OLLAMA_TIMEOUT", "-5")
    with pytest.raises(ValidationError):
        Configuracion()
