# CAR Vivo — Backend

API em FastAPI: o motor que lê pendências, traduz com IA ancorada na norma e
entrega ao produtor por múltiplos canais.

## Rodar

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # opcional: adicione ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

- Docs interativas: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Sem `ANTHROPIC_API_KEY`, roda em **modo mock** — traduções de exemplo, sem custo.

## Estrutura

| Caminho | Papel |
|---|---|
| `app/schemas/` | Contratos de dados (schema canônico da pendência) |
| `app/core/config.py` | Configuração via ambiente |
| `app/core/legal.py` | Corpus legal + prompt (grounding anti-alucinação) |
| `app/services/traducao.py` | Motor de tradução (Claude + fallback mock) |
| `app/services/canais.py` | Orquestrador multicanal (adapter pattern) |
| `app/services/pendencias.py` | Leitura de pendências (Conecta gov.br, simulado) |
| `app/routers/` | Endpoints REST |

## Testes

```bash
pytest
```
