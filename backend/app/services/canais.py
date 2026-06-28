"""
Orquestrador multicanal (adapter pattern).

Cada canal de entrega é um *adapter* que implementa a mesma interface.
Adicionar um canal novo (ex.: gov.br) é só escrever um adapter e registrá-lo
— nada mais no sistema muda. Essa é a base do "canal-agnóstico" e do
princípio de Bem Público Digital: qualquer estado pluga o seu canal.

Os adapters aqui são SIMULADOS (não enviam de verdade), porque o envio real
depende de credenciais externas (WhatsApp Business API exige aprovação Meta;
e-mail exige SMTP; etc.). A interface, porém, é a definitiva — em produção,
basta preencher o corpo de cada `enviar`.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from ..schemas import Canal, ContatoProdutor, ResultadoEntrega


class CanalAdapter(ABC):
    """Interface comum a todos os canais de entrega."""

    canal: Canal

    @abstractmethod
    def disponivel_para(self, contato: ContatoProdutor) -> bool:
        """O contato tem o dado necessário para este canal?"""

    @abstractmethod
    def enviar(self, contato: ContatoProdutor, texto: str, link: str) -> ResultadoEntrega:
        """Entrega a mensagem. Em produção, integra com o provedor real."""


class EmailAdapter(CanalAdapter):
    """Canal e-mail — o piso garantido (é o que o SICAR já usa)."""

    canal = Canal.EMAIL

    def disponivel_para(self, contato: ContatoProdutor) -> bool:
        return bool(contato.email)

    def enviar(self, contato: ContatoProdutor, texto: str, link: str) -> ResultadoEntrega:
        # TODO produção: integrar com SMTP / serviço transacional.
        return ResultadoEntrega(
            canal=self.canal,
            sucesso=True,
            detalhe=f"[simulado] e-mail para {contato.email}",
        )


class WhatsAppAdapter(CanalAdapter):
    """Canal WhatsApp — maior penetração; exige WhatsApp Business API."""

    canal = Canal.WHATSAPP

    def disponivel_para(self, contato: ContatoProdutor) -> bool:
        return bool(contato.whatsapp)

    def enviar(self, contato: ContatoProdutor, texto: str, link: str) -> ResultadoEntrega:
        # TODO produção: integrar com WhatsApp Business API (template aprovado).
        return ResultadoEntrega(
            canal=self.canal,
            sucesso=True,
            detalhe=f"[simulado] WhatsApp para {contato.whatsapp}",
        )


class TelegramAdapter(CanalAdapter):
    """Canal Telegram — gratuito, sem aprovação; bom fallback."""

    canal = Canal.TELEGRAM

    def disponivel_para(self, contato: ContatoProdutor) -> bool:
        return bool(contato.telegram_id)

    def enviar(self, contato: ContatoProdutor, texto: str, link: str) -> ResultadoEntrega:
        # TODO produção: integrar com a Bot API do Telegram.
        return ResultadoEntrega(
            canal=self.canal,
            sucesso=True,
            detalhe=f"[simulado] Telegram para {contato.telegram_id}",
        )


# Registro de adapters disponíveis.
_ADAPTERS: dict[Canal, CanalAdapter] = {
    Canal.EMAIL: EmailAdapter(),
    Canal.WHATSAPP: WhatsAppAdapter(),
    Canal.TELEGRAM: TelegramAdapter(),
}


def recuperar_contato_orfao(contato: ContatoProdutor) -> ContatoProdutor:
    """
    Fluxo de recuperação de contato órfão.

    Quando o contato cadastrado é do técnico que sumiu, tentamos reabrir um
    canal direto com o titular cruzando o CPF do proprietário com a base do
    titular. Aqui é simulado; em produção consultaria a base oficial com
    opt-in do produtor.
    """
    if not contato.eh_orfao:
        return contato
    # Simulação: "recupera" um WhatsApp do titular a partir do CPF.
    if contato.cpf_titular and not contato.whatsapp:
        contato = contato.model_copy(
            update={"whatsapp": "+55 22 9XXXX-XXXX", "eh_orfao": False}
        )
    return contato


def entregar(
    contato: ContatoProdutor,
    canais: list[Canal],
    texto: str,
    link_app: str,
) -> list[ResultadoEntrega]:
    """
    Entrega a notificação pelos canais pedidos, em cascata.

    Resolve contato órfão antes de tentar entregar. Pula canais sem dado de
    contato, registrando o motivo.
    """
    contato = recuperar_contato_orfao(contato)
    resultados: list[ResultadoEntrega] = []
    for canal in canais:
        adapter = _ADAPTERS.get(canal)
        if adapter is None:
            resultados.append(
                ResultadoEntrega(canal=canal, sucesso=False, detalhe="canal não suportado")
            )
            continue
        if not adapter.disponivel_para(contato):
            resultados.append(
                ResultadoEntrega(
                    canal=canal, sucesso=False, detalhe="sem dado de contato para este canal"
                )
            )
            continue
        resultados.append(adapter.enviar(contato, texto, link_app))
    return resultados
