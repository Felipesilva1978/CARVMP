<div align="center">

# 🧭 CAR Vivo

### O CAR era um radar. Agora é uma bússola.

**O elo de comunicação que traz o produtor rural de volta à fila do CAR — no momento certo — e o conduz até concluir a retificação no SICAR.**

![status](https://img.shields.io/badge/status-prot%C3%B3tipo-F5A623)
![licença](https://img.shields.io/badge/licen%C3%A7a-MIT-1F9E57)
![haCARthon](https://img.shields.io/badge/haCARthon-2026%20%C2%B7%20Desafio%201-1351B4)
![python](https://img.shields.io/badge/python-3.11+-3776AB)
![open source](https://img.shields.io/badge/Bem%20P%C3%BAblico%20Digital-aberto-1F9E57)

</div>

---

## O que é

**CAR Vivo** é uma camada aberta de **comunicação ativa** sobre o Cadastro Ambiental Rural (CAR). Ele resolve o gargalo da **última milha** da regularização: quando o órgão ambiental pede uma retificação e o produtor não responde — porque não sabe que foi notificado, não entende a exigência técnica, ou o contato cadastrado é de um técnico que sumiu.

O CAR Vivo lê a pendência, **traduz o "juriguês"** em linguagem clara com inteligência artificial, **entrega** pelo canal que o produtor já usa (WhatsApp, e-mail, Telegram) e o **conduz de volta ao SICAR** para concluir a correção — onde ela tem validade legal.

> Submissão ao **haCARthon 2026 · Desafio 1 — Simplificar o CAR para o usuário**
> (MGI · FBDS · ENAP · Impact Hub · Governo da Noruega)

---

## O problema, em um número

A validação do CAR **não** está travada por falta de análise — a análise dinamizada já processa **20 a 30 mil cadastros por dia**. Está travada na resposta do produtor: a análise manual cai para **~6 por dia** quando o cadastro não é atendido. O CAR Vivo ataca exatamente esse ponto: a conversão de **notificação → retificação concluída**.

---

## Como funciona

```
┌─────────────┐   ┌──────────────┐   ┌───────────────┐   ┌──────────────┐   ┌──────────────┐
│  Pendência  │──▶│  Tradução    │──▶│ Orquestrador  │──▶│ App do       │──▶│ Retificação  │
│  (API SICAR │   │  por IA      │   │ multicanal    │   │ produtor     │   │ concluída    │
│  Conecta)   │   │  LLM + RAG   │   │ e-mail/Whats  │   │ (PWA, sem    │   │ no SICAR     │
│             │   │  no Cód.Flor.│   │ Telegram      │   │  instalar)   │   │ oficial      │
└─────────────┘   └──────────────┘   └───────────────┘   └──────────────┘   └──────────────┘
        │                                                                            │
        └──────────────── registra o ciclo: notificado → aberto → concluído ────────┘
```

**Princípios:** a IA aponta, o humano decide · 100% dado aberto · open source · a retificação só vale no SICAR (o CAR Vivo nunca escreve no banco do CAR).

---

## Estrutura do repositório

```
car-vivo/
├── backend/              # API Python (FastAPI) — o motor da solução
│   ├── app/
│   │   ├── core/         # config, prompts, ancoragem legal (RAG)
│   │   ├── services/     # tradução IA, canais, leitura de pendências
│   │   ├── routers/      # endpoints REST
│   │   └── schemas/      # contratos de dados (Pydantic)
│   └── tests/            # testes
├── frontend/
│   └── prototipos/       # protótipos HTML navegáveis (Mesa + MVP)
├── docs/                 # ideação, arquitetura, pitch, próximos passos
└── data/exemplos/        # pendências e norma legal fictícias p/ demo
```

---

## Começando

### Protótipos (sem instalação)
Abra qualquer arquivo de [`frontend/prototipos/`](frontend/prototipos/) no navegador. São HTML puro, sem dependências.

### Backend (motor de tradução)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # adicione sua ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```
Acesse a documentação interativa em `http://localhost:8000/docs`.

> Sem uma chave de API, o backend roda em **modo de demonstração** (mock), retornando traduções de exemplo — útil para testar o fluxo sem custo.

---

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/ARQUITETURA.md](docs/ARQUITETURA.md) | Componentes, fluxo de dados e decisões técnicas |
| [docs/IDEACAO.md](docs/IDEACAO.md) | Ideação completa (problema, solução, viabilidade) |
| [docs/PROXIMOS_PASSOS.md](docs/PROXIMOS_PASSOS.md) | Roadmap para virar solução real |
| [docs/DESAFIO_1.md](docs/DESAFIO_1.md) | Aderência ponto a ponto ao Desafio 1 |

---

## Bem Público Digital

CAR Vivo nasce aberto e interoperável: o schema de pendências e os conectores de canal são **adapters plugáveis** que qualquer estado pode reusar — um OEMA pluga seu canal, outro adapta o corpus legal à sua norma estadual. Código auditável; dados pessoais sob LGPD (opt-in, mínimo necessário); nenhuma escrita no banco do CAR.

## Licença

[MIT](LICENSE) — uso livre, com atribuição.

## Autor

**Felipe Silva** — engenheiro e produtor de café, Bom Jardim/RJ.
Concebido por quem vive a persona do Desafio 1: um produtor com CAR travado por cadastro órfão.
