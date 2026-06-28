"""Endpoints REST do CAR Vivo."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from ..schemas import (
    Pendencia,
    PedidoNotificacao,
    RespostaNotificacao,
    ResultadoTraducao,
    StatusCiclo,
)
from ..services import canais, pendencias, traducao

router = APIRouter()


@router.get("/pendencias", response_model=list[Pendencia], tags=["pendências"])
def get_pendencias() -> list[Pendencia]:
    """Lista as pendências de retificação disponíveis (lidas do SICAR)."""
    return pendencias.listar_pendencias()


@router.get("/pendencias/{car_id}", response_model=Pendencia, tags=["pendências"])
def get_pendencia(car_id: str) -> Pendencia:
    """Detalha uma pendência específica."""
    p = pendencias.buscar_pendencia(car_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Pendência não encontrada.")
    return p


@router.post("/traduzir", response_model=ResultadoTraducao, tags=["tradução"])
def post_traduzir(pendencia: Pendencia) -> ResultadoTraducao:
    """
    Traduz uma pendência para linguagem simples.

    Útil para o painel do analista pré-visualizar o texto antes de notificar.
    """
    return traducao.traduzir(pendencia)


@router.post("/notificar", response_model=RespostaNotificacao, tags=["notificação"])
def post_notificar(pedido: PedidoNotificacao) -> RespostaNotificacao:
    """
    Fluxo completo: traduz (se necessário) e entrega pelos canais escolhidos.

    Se o analista já revisou o texto, ele vem em `mensagem_revisada` e a IA
    não é chamada de novo — respeitando o princípio "a IA aponta, o humano
    decide". Registra o ciclo no status NOTIFICADO.
    """
    if pedido.mensagem_revisada:
        resultado_traducao = ResultadoTraducao(
            texto_simples=pedido.mensagem_revisada,
            base_legal_citada=pedido.pendencia.base_legal,
            modo="revisado_pelo_analista",
        )
    else:
        resultado_traducao = traducao.traduzir(pedido.pendencia)

    # Link que leva o produtor à página de condução ao SICAR.
    link_app = f"https://carvivo.gov.br/p/{pedido.pendencia.car_id}"

    entregas = canais.entregar(
        contato=pedido.contato,
        canais=pedido.canais,
        texto=resultado_traducao.texto_simples,
        link_app=link_app,
    )

    return RespostaNotificacao(
        car_id=pedido.pendencia.car_id,
        traducao=resultado_traducao,
        entregas=entregas,
        status=StatusCiclo.NOTIFICADO,
        registrado_em=datetime.now(timezone.utc),
    )
