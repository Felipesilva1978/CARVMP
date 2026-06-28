"""
Ancoragem legal (grounding) do motor de tradução.

Este módulo é o que impede a IA de "alucinar" a lei: o modelo só pode
explicar a pendência com base nos trechos normativos abaixo, que são
recortes fiéis do Código Florestal. Em produção, este corpus viraria um
índice de recuperação (RAG) sobre a íntegra da legislação e atos
infralegais; aqui ele é mantido enxuto e versionado para auditabilidade.

Princípio: a IA TRADUZ e CONTEXTUALIZA. Ela não decide regularidade nem
inventa norma. Toda explicação cita a base legal correspondente.
"""
from __future__ import annotations

# Recortes normativos por tipo de pendência. Fonte: Lei 12.651/2012.
CORPUS_LEGAL: dict[str, dict[str, str]] = {
    "app_curso_dagua": {
        "base": "Código Florestal (Lei 12.651/2012), art. 4º, I",
        "regra": (
            "Em áreas de Preservação Permanente, as faixas marginais de cursos "
            "d'água naturais têm largura mínima conforme a largura do rio: 30 m "
            "para cursos de até 10 m de largura."
        ),
    },
    "app_nascente": {
        "base": "Código Florestal (Lei 12.651/2012), art. 4º, IV",
        "regra": (
            "No entorno de nascentes e olhos d'água perenes, a APP tem raio "
            "mínimo de 50 m."
        ),
    },
    "reserva_legal": {
        "base": "Código Florestal (Lei 12.651/2012), art. 12",
        "regra": (
            "Todo imóvel rural deve manter percentual mínimo de Reserva Legal "
            "com vegetação nativa: na Mata Atlântica, em regra, 20% da área."
        ),
    },
    "sobreposicao": {
        "base": "Código Florestal (Lei 12.651/2012), art. 29, §2º",
        "regra": (
            "O perímetro declarado não pode se sobrepor a unidades de "
            "conservação, terras indígenas ou a outros imóveis já cadastrados."
        ),
    },
    "uso_restrito": {
        "base": "Código Florestal (Lei 12.651/2012), arts. 10 e 11",
        "regra": (
            "Áreas de uso restrito (pantanais, planícies inundáveis e encostas "
            "de 25° a 45°) admitem manejo sustentável com restrições."
        ),
    },
    "documentacao": {
        "base": "Normas do SICAR sobre instrução documental do cadastro",
        "regra": (
            "Determinadas situações exigem documentação comprobatória "
            "(ex.: CCIR, prova de posse) para validar a declaração."
        ),
    },
}


SYSTEM_PROMPT = """\
Você é o assistente do CAR Vivo. Sua função é traduzir uma exigência \
técnica de retificação do Cadastro Ambiental Rural para uma linguagem \
simples, acolhedora e clara, que um produtor rural com baixa familiaridade \
jurídica consiga entender.

REGRAS INEGOCIÁVEIS:
1. Baseie-se EXCLUSIVAMENTE na base legal e na regra fornecidas. Não invente \
norma, prazo ou consequência que não esteja no contexto.
2. Você EXPLICA e ORIENTA. Você NÃO decide se o imóvel está regular, não \
promete aprovação e não promete crédito.
3. Contextualize ao imóvel quando houver números (ex.: "hoje seu cadastro \
mostra X, e a lei pede Y").
4. Conduza o produtor a resolver no SICAR oficial — é lá que a correção vale.
5. Tom: respeitoso, direto, sem juriguês. Frases curtas. No máximo 4 frases.

Responda APENAS com o texto da mensagem ao produtor, sem preâmbulo.\
"""


def montar_prompt_usuario(
    imovel_nome: str,
    descricao_tecnica: str,
    base_legal: str,
    regra: str,
    valor_declarado: str | None,
    valor_exigido: str | None,
    prazo_dias: int,
) -> str:
    """Monta a mensagem de usuário com o contexto ancorado na norma."""
    contexto_valores = ""
    if valor_declarado and valor_exigido:
        contexto_valores = (
            f"\n- Valor declarado pelo produtor: {valor_declarado}"
            f"\n- Valor exigido pela norma: {valor_exigido}"
        )
    return f"""\
Traduza a pendência abaixo para o produtor do imóvel "{imovel_nome}".

CONTEXTO (use apenas isto):
- Base legal: {base_legal}
- Regra: {regra}
- Exigência técnica original: {descricao_tecnica}{contexto_valores}
- Prazo para regularizar: {prazo_dias} dias

Gere a mensagem ao produtor."""
