"""
CAR Vivo — API.

O motor da solução: lê pendências do CAR, traduz a exigência técnica para
linguagem simples (com IA ancorada na norma) e entrega ao produtor por
múltiplos canais, conduzindo-o de volta ao SICAR.

Rode com:  uvicorn app.main:app --reload
Docs em:   http://localhost:8000/docs
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_config
from .routers import router

app = FastAPI(
    title="CAR Vivo",
    description=(
        "O elo de comunicação que traz o produtor de volta à fila do CAR. "
        "A IA aponta, o humano decide. A retificação só vale no SICAR."
    ),
    version="0.1.0",
)

# CORS liberado para os protótipos de front rodarem localmente.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/health", tags=["sistema"])
def health() -> dict:
    """Status do serviço e modo de operação (mock ou IA real)."""
    cfg = get_config()
    return {
        "status": "ok",
        "modo": "mock (sem ANTHROPIC_API_KEY)" if cfg.modo_mock else "llm",
        "modelo": cfg.modelo,
    }
