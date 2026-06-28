"""
Schemas (contratos de dados) do CAR Vivo.

Definem a estrutura canônica de uma pendência do CAR e das mensagens
trafegadas pelo sistema. O schema canônico é o que torna a solução
interoperável: qualquer estado pode mapear suas pendências para este
formato e reusar todo o restante do CAR Vivo.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TipoPendencia(str, Enum):
    """Tipos de pendência de retificação previstos no fluxo do CAR."""

    APP_CURSO_DAGUA = "app_curso_dagua"
    APP_NASCENTE = "app_nascente"
    RESERVA_LEGAL = "reserva_legal"
    SOBREPOSICAO = "sobreposicao"
    USO_RESTRITO = "uso_restrito"
    DOCUMENTACAO = "documentacao"


class Canal(str, Enum):
    """Canais de entrega suportados (adapters plugáveis)."""

    EMAIL = "email"
    WHATSAPP = "whatsapp"
    TELEGRAM = "telegram"
    GOVBR = "govbr"


class StatusCiclo(str, Enum):
    """Estados do ciclo de uma notificação — a métrica-norte do projeto."""

    NOTIFICADO = "notificado"
    ABERTO = "aberto"  # produtor abriu a pendência traduzida
    CONCLUIDO = "concluido"  # retificação concluída no SICAR


class Pendencia(BaseModel):
    """
    Representação canônica de uma pendência de retificação do CAR.

    É a entrada do motor de tradução. Os campos `valor_declarado` e
    `valor_exigido` permitem que a IA contextualize a explicação ao imóvel
    (ex.: "hoje 18 m, necessário 30 m") em vez de citar a lei no abstrato.
    """

    car_id: str = Field(..., examples=["RJ-3304-047"])
    imovel_nome: str = Field(..., examples=["Sítio Cachoeira"])
    municipio: str = Field(..., examples=["Bom Jardim/RJ"])
    tipo: TipoPendencia
    base_legal: str = Field(
        ...,
        description="Referência à norma oficial que fundamenta a exigência.",
        examples=["Código Florestal (Lei 12.651/2012), art. 4º, I"],
    )
    descricao_tecnica: str = Field(
        ...,
        description="Texto técnico original da exigência, como sai do SICAR.",
    )
    valor_declarado: Optional[str] = Field(None, examples=["18 m"])
    valor_exigido: Optional[str] = Field(None, examples=["30 m"])
    prazo_dias: int = Field(30, ge=1)


class ContatoProdutor(BaseModel):
    """
    Contatos do produtor. `eh_orfao` sinaliza o caso em que o contato
    pertence ao técnico que originou o cadastro e desapareceu — situação
    que dispara o fluxo de recuperação de contato do titular.
    """

    nome: str = Field(..., examples=["Raimundo"])
    cpf_titular: Optional[str] = Field(None, description="Para recuperação de contato órfão.")
    email: Optional[str] = None
    whatsapp: Optional[str] = None
    telegram_id: Optional[str] = None
    eh_orfao: bool = False


class PedidoNotificacao(BaseModel):
    """Entrada do endpoint de notificação."""

    pendencia: Pendencia
    contato: ContatoProdutor
    canais: list[Canal] = Field(default_factory=lambda: [Canal.EMAIL, Canal.WHATSAPP])
    mensagem_revisada: Optional[str] = Field(
        None,
        description="Se o analista editou o texto traduzido, vem aqui. "
        "Senão, o motor traduz na hora.",
    )


class ResultadoTraducao(BaseModel):
    """Saída do motor de tradução."""

    texto_simples: str
    base_legal_citada: str
    modo: str = Field(description="'llm' ou 'mock'")


class ResultadoEntrega(BaseModel):
    """Resultado da entrega em um canal."""

    canal: Canal
    sucesso: bool
    detalhe: str


class RespostaNotificacao(BaseModel):
    """Saída do endpoint de notificação."""

    car_id: str
    traducao: ResultadoTraducao
    entregas: list[ResultadoEntrega]
    status: StatusCiclo
    registrado_em: datetime
