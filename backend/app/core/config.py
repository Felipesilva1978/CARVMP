"""Configuração central do CAR Vivo, carregada de variáveis de ambiente."""
from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel


class Config(BaseModel):
    """
    Configuração da aplicação.

    Se ANTHROPIC_API_KEY não estiver definida, o sistema opera em
    MODO MOCK — retorna traduções de exemplo, sem custo e sem rede.
    Isso permite rodar e demonstrar o fluxo completo sem credenciais.
    """

    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    # Modelo de tradução. Sonnet equilibra qualidade e custo para texto curto.
    modelo: str = os.getenv("CAR_VIVO_MODELO", "claude-sonnet-4-6")
    max_tokens: int = int(os.getenv("CAR_VIVO_MAX_TOKENS", "600"))
    # Canais habilitados nesta instância.
    canais_habilitados: str = os.getenv("CAR_VIVO_CANAIS", "email,whatsapp,telegram")

    @property
    def modo_mock(self) -> bool:
        """True quando não há chave de API — roda em demonstração."""
        return not self.anthropic_api_key


@lru_cache
def get_config() -> Config:
    return Config()
