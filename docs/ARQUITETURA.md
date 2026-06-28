# Arquitetura — CAR Vivo

Documento técnico da solução. Descreve os componentes, o fluxo de dados e as
decisões de projeto, com ênfase no que torna o CAR Vivo defensável diante de
uma banca técnica.

## Visão geral

CAR Vivo é uma **plataforma de duas pontas** acoplável ao ecossistema do CAR:

- **Lado do analista** — um painel web no órgão ambiental, de onde a comunicação é disparada com um clique.
- **Lado do produtor** — uma página web leve (PWA), aberta pelo link recebido, **sem instalação**.

O backend é o elo entre as duas pontas e o SICAR.

## Fluxo de dados

```
  SICAR / Conecta gov.br          CAR Vivo (backend)              Produtor
 ┌──────────────────────┐    ┌───────────────────────────┐   ┌────────────────┐
 │  pendência de         │    │ 1. leitura (pendencias.py)│   │                │
 │  retificação          ├───▶│ 2. tradução (traducao.py) │   │  WhatsApp /     │
 │  (API documentada)    │    │    IA + grounding legal   │   │  e-mail /       │
 └──────────────────────┘    │ 3. orquestração (canais.py)├──▶│  Telegram       │
                              │    adapter multicanal      │   │       │        │
                              │ 4. registra o ciclo        │   │       ▼        │
                              └───────────────────────────┘   │  PWA: pendência │
                                          ▲                    │  traduzida +    │
                                          │                    │  passo a passo  │
                                          │                    └───────┬────────┘
                                          │   conclui no SICAR oficial │
                                          └────────────────────────────┘
```

## Componentes

### 1. Schema canônico de pendência (`app/schemas`)
A peça de interoperabilidade. Toda pendência — de qualquer estado, de qualquer
sistema — é mapeada para uma estrutura única (`Pendencia`). Quem adota o CAR
Vivo só precisa mapear suas pendências para esse schema; todo o resto funciona.

### 2. Motor de tradução com grounding (`app/services/traducao.py` + `app/core/legal.py`)
Traduz a exigência técnica para linguagem simples usando a API do Claude. O
texto é **ancorado em recortes da norma oficial** (corpus em `legal.py`), e o
*system prompt* impõe guardrails: a IA explica e orienta, **não decide
regularidade, não promete crédito, não inventa norma**. Sem chave de API, opera
em modo mock (traduções de exemplo determinísticas).

> Decisão: **a IA aponta, o humano decide.** Quando o analista revisa o texto,
> o campo `mensagem_revisada` é usado tal qual e a IA não é chamada de novo.

### 3. Orquestrador multicanal (`app/services/canais.py`)
Cada canal é um *adapter* com a mesma interface (`CanalAdapter`). Adicionar um
canal é escrever um adapter e registrá-lo — nada mais muda. É a base do
"canal-agnóstico" exigido pela MGI (não depender de uma plataforma única).

Inclui o **fluxo de recuperação de contato órfão**: quando o contato é do
técnico que sumiu, tenta reabrir um canal com o titular pelo CPF.

### 4. Leitura de pendências (`app/services/pendencias.py`)
Em produção, consulta as **APIs documentadas do SICAR no Conecta gov.br**
(restritas a órgãos). No protótipo, lê de `data/exemplos/pendencias.json` —
alinhado à orientação de que o protótipo não exige integração real.

## Decisões e fronteiras

| Decisão | Razão |
|---|---|
| Produtor em **PWA, sem instalar** | Produtor rural não baixa app, troca de aparelho, esquece senha. |
| **Nunca escreve no banco do CAR** | A retificação só vale no SICAR. O CAR Vivo lê e conduz; não efetiva. |
| **IA ancorada em norma** | Evita alucinação; toda explicação cita a base legal. |
| **100% dado aberto** | Sem Google Earth Engine / ArcGIS; sem dependência de licença. |
| **Adapter pattern nos canais** | Interoperável e plugável por qualquer estado (Bem Público Digital). |
| **LGPD por padrão** | Opt-in, dado mínimo, sem expor terceiros. |

## Stack

- **Python 3.11+ / FastAPI** — API e documentação automática (OpenAPI).
- **Pydantic** — contratos de dados validados.
- **Anthropic (Claude)** — motor de tradução.
- **Front** — HTML/PWA sem build; gov.br Design System como referência visual.

## Roadmap técnico

Detalhado em [PROXIMOS_PASSOS.md](PROXIMOS_PASSOS.md). Em resumo: integração real
com as APIs do Conecta gov.br, orquestrador multicanal com provedores reais
(WhatsApp Business API, SMTP, Bot API do Telegram), e painel de métricas de
conversão (notificado → aberto → concluído).
