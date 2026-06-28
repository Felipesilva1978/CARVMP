"""
Testes do CAR Vivo.

Rodam em modo mock (sem chave de API), validando o fluxo de ponta a ponta:
leitura de pendências, tradução, e notificação multicanal — incluindo o
caso de contato órfão.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.schemas import Canal, ContatoProdutor, Pendencia, TipoPendencia
from app.services import canais, traducao

client = TestClient(app)


def _pendencia_exemplo() -> Pendencia:
    return Pendencia(
        car_id="RJ-3304-047",
        imovel_nome="Sítio Cachoeira",
        municipio="Bom Jardim/RJ",
        tipo=TipoPendencia.APP_CURSO_DAGUA,
        base_legal="Código Florestal (Lei 12.651/2012), art. 4º, I",
        descricao_tecnica="Faixa de APP declarada de 18 m, exigida 30 m.",
        valor_declarado="18 m",
        valor_exigido="30 m",
        prazo_dias=30,
    )


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_listar_pendencias():
    r = client.get("/api/pendencias")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_traducao_contextualiza_valores():
    """A tradução deve citar os valores do imóvel (18 m / 30 m)."""
    resultado = traducao.traduzir(_pendencia_exemplo())
    assert "30" in resultado.texto_simples
    assert "18" in resultado.texto_simples
    assert resultado.modo == "mock"  # sem chave de API nos testes


def test_notificar_entrega_multicanal():
    pedido = {
        "pendencia": _pendencia_exemplo().model_dump(mode="json"),
        "contato": {
            "nome": "Raimundo",
            "email": "raimundo@example.com",
            "whatsapp": "+55 22 99999-0047",
        },
        "canais": ["email", "whatsapp"],
    }
    r = client.post("/api/notificar", json=pedido)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "notificado"
    assert len(body["entregas"]) == 2
    assert all(e["sucesso"] for e in body["entregas"])


def test_recuperacao_contato_orfao():
    """Contato órfão com CPF deve ganhar um canal recuperado."""
    contato = ContatoProdutor(
        nome="Raimundo", cpf_titular="000.000.000-00", eh_orfao=True
    )
    recuperado = canais.recuperar_contato_orfao(contato)
    assert recuperado.whatsapp is not None
    assert recuperado.eh_orfao is False


def test_analista_revisado_nao_chama_ia():
    """Se o analista revisou o texto, ele é usado tal qual."""
    pedido = {
        "pendencia": _pendencia_exemplo().model_dump(mode="json"),
        "contato": {"nome": "Raimundo", "email": "raimundo@example.com"},
        "canais": ["email"],
        "mensagem_revisada": "Texto revisado pela analista Ana.",
    }
    r = client.post("/api/notificar", json=pedido)
    assert r.status_code == 200
    assert r.json()["traducao"]["modo"] == "revisado_pelo_analista"
