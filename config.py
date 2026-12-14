from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="OLLAMA_")

    url: str = "http://127.0.0.1:11434"
    modelo: str = "llama3.2"
    timeout: float = Field(default=30, gt=0)
    intentos: int = Field(default=2, ge=1)


configuracion = Configuracion()
