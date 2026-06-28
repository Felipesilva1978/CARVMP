# Aderência ao Desafio 1

**Desafio 1 — Simplificar o CAR para o usuário.** O enunciado cita
explicitamente, entre as soluções desejadas, *"bots e sistemas automatizados
de comunicação com os proprietários"*. O CAR Vivo é exatamente isso.

## Como cada ponto do desafio é atendido

| O que o Desafio 1 pede | Como o CAR Vivo responde |
|---|---|
| Suporte ao preenchimento/retificação | Conduz o produtor passo a passo até concluir a retificação no SICAR. |
| **Bots/sistemas de comunicação com proprietários** | É o núcleo: orquestrador multicanal que avisa, explica e reengaja. |
| Design passo a passo, tutoriais | A página do produtor mostra o que corrigir e os 3 passos para resolver. |
| Linguagem acessível | Motor de tradução converte o "juriguês" em linguagem simples, ancorado na norma. |
| Benefícios individuais | O produtor regulariza, evita recomeçar o cadastro e desbloqueia crédito. |
| Benefícios coletivos | Cada retificação atendida destrava um cadastro na fila e melhora a base do CAR. |

## Alinhamento com as premissas das lives (MGI)

- **Gargalo confirmado:** a própria coordenação nomeou *"as retificações que não são atendidas porque o produtor não sabe que existem"* como um dos principais gargalos. É o nosso alvo.
- **IA generativa permitida** para traduzir legislação, *desde que ancorada em norma oficial* — é o que o grounding em `core/legal.py` garante.
- **Multicanal, não só WhatsApp** — atendido pelo adapter pattern (e-mail garantido; WhatsApp/Telegram/gov.br plugáveis).
- **Retificação só vale no SICAR** — respeitado: o CAR Vivo conduz até a porta oficial e nunca escreve no banco do CAR.
- **Foco regional permitido** — a instância de referência é o Rio de Janeiro, sobre as regras do Código Florestal federal.

## A persona vivida

O caso do **cadastro órfão** — contato cadastrado pertence ao técnico que fez o
CAR e desapareceu — não é hipótese: é a situação real do autor. O fluxo de
recuperação de contato (em `services/canais.py`) responde diretamente a esse
modo de falha, que soluções de "apenas notificar" ignoram.
