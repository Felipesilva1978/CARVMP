"""
Motor de tradução jurídico → linguagem simples.

Usa a API da Anthropic (Claude) quando há chave configurada, com o texto
ancorado no corpus legal (grounding) e guardrails anti-alucinação definidos
no system prompt. Sem chave, cai em MODO MOCK: gera uma tradução de exemplo
determinística, permitindo rodar o fluxo inteiro sem rede nem custo.
"""
from __future__ import annotations

from ..core.config import get_config
from ..core.legal import (
    CORPUS_LEGAL,
    SYSTEM_PROMPT,
    montar_prompt_usuario,
)
from ..schemas import Pendencia, ResultadoTraducao


def _traducao_mock(p: Pendencia, regra: dict[str, str]) -> ResultadoTraducao:
    """Tradução de exemplo, sem chamar a API. Usada em demonstração."""
    if p.valor_declarado and p.valor_exigido:
        corpo = (
            f"Olá! Sobre o seu CAR do {p.imovel_nome}: encontramos um ponto a "
            f"ajustar. A regra pede {p.valor_exigido}, mas o seu cadastro hoje "
            f"mostra {p.valor_declarado}. É simples de corrigir e a gente te "
            f"mostra como — toque no botão para ver o passo a passo. "
            f"Prazo: {p.prazo_dias} dias."
        )
    else:
        corpo = (
            f"Olá! Sobre o seu CAR do {p.imovel_nome}: há um ponto a regularizar "
            f"no seu cadastro. A gente explica em passos simples e te leva até o "
            f"sistema oficial para concluir. Prazo: {p.prazo_dias} dias."
        )
    return ResultadoTraducao(
        texto_simples=corpo,
        base_legal_citada=regra["base"],
        modo="mock",
    )


def _traducao_llm(p: Pendencia, regra: dict[str, str]) -> ResultadoTraducao:
    """Tradução real via API da Anthropic, ancorada na norma."""
    # Import tardio: a lib só é necessária quando há chave configurada.
    from anthropic import Anthropic

    cfg = get_config()
    client = Anthropic(api_key=cfg.anthropic_api_key)

    user_prompt = montar_prompt_usuario(
        imovel_nome=p.imovel_nome,
        descricao_tecnica=p.descricao_tecnica,
        base_legal=regra["base"],
        regra=regra["regra"],
        valor_declarado=p.valor_declarado,
        valor_exigido=p.valor_exigido,
        prazo_dias=p.prazo_dias,
    )

    resp = client.messages.create(
        model=cfg.modelo,
        max_tokens=cfg.max_tokens,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    texto = "".join(
        bloco.text for bloco in resp.content if getattr(bloco, "type", "") == "text"
    ).strip()

    return ResultadoTraducao(
        texto_simples=texto,
        base_legal_citada=regra["base"],
        modo="llm",
    )


def traduzir(pendencia: Pendencia) -> ResultadoTraducao:
    """
    Traduz uma pendência para linguagem simples.

    Escolhe automaticamente entre LLM e mock conforme a configuração.
    A base legal vem do corpus por tipo de pendência — é o grounding que
    impede a IA de inventar norma.
    """
    regra = CORPUS_LEGAL.get(pendencia.tipo.value)
    if regra is None:  # tipo sem corpus mapeado — fallback seguro
        regra = {
            "base": pendencia.base_legal,
            "regra": pendencia.descricao_tecnica,
        }

    if get_config().modo_mock:
        return _traducao_mock(pendencia, regra)
    return _traducao_llm(pendencia, regra)
