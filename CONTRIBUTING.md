# Como contribuir

O CAR Vivo é um Bem Público Digital. Contribuições são bem-vindas.

## Princípios inegociáveis
- **A IA aponta, o humano decide.** Nenhuma decisão de regularidade é automatizada.
- **A retificação só vale no SICAR.** O CAR Vivo nunca escreve no banco do CAR.
- **Dado aberto, sem dependência de plataforma fechada** (sem Google Earth Engine, ArcGIS etc.).
- **LGPD por padrão.** Dado pessoal mínimo, com opt-in.

## Fluxo
1. Abra uma issue descrevendo a mudança.
2. Faça um fork e crie um branch (`feat/...` ou `fix/...`).
3. Garanta que os testes passam (`pytest`).
4. Abra um Pull Request descrevendo o que mudou e por quê.

## Como adicionar um novo canal
Os canais são *adapters*. Veja `backend/app/services/canais.py` — implemente a interface `CanalAdapter` e registre no orquestrador. Nada mais precisa mudar.
