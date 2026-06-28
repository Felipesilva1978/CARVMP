"""
Leitura de pendências do CAR.

Em produção, este módulo consultaria as APIs documentadas do SICAR no
Conecta gov.br (acesso restrito a órgãos públicos) para obter as pendências
de retificação reais de um cadastro. Como esse acesso não está disponível no
hackathon, lemos de um arquivo de exemplo (`data/exemplos/pendencias.json`),
exatamente como a organização orientou: o protótipo não exige integração real.

A fronteira é clara: o CAR Vivo apenas LÊ a pendência. Ele nunca escreve no
banco do CAR — a retificação só se efetiva dentro do SICAR oficial.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..schemas import Pendencia

# data/exemplos/pendencias.json, relativo à raiz do repositório.
_CAMINHO_EXEMPLOS = (
    Path(__file__).resolve().parents[3] / "data" / "exemplos" / "pendencias.json"
)


def listar_pendencias() -> list[Pendencia]:
    """Retorna as pendências disponíveis (do arquivo de exemplo)."""
    if not _CAMINHO_EXEMPLOS.exists():
        return []
    dados = json.loads(_CAMINHO_EXEMPLOS.read_text(encoding="utf-8"))
    return [Pendencia(**item) for item in dados]


def buscar_pendencia(car_id: str) -> Pendencia | None:
    """Busca uma pendência específica pelo identificador do CAR."""
    for p in listar_pendencias():
        if p.car_id == car_id:
            return p
    return None
