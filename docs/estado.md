# Estado das features

O coordenador atualiza esta tabela na `main` quando uma feature muda de estado, ganha um PR ou recebe uma avaliação. O relatório registrado é sempre o mais recente. Uma feature passa a concluída depois da integração à `main` e da aprovação de todos os itens do contrato.

| Wave | Feature | Status | Branch | PR | Último relatório |
| --- | --- | --- | --- | --- | --- |
| 1 | [F01 · Contas e sessões](features/f01-contas/spec.md) | Integrada. Avaliação independente pendente | `feature/f01-contas` | [#1](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/1) | — |
| 2 | [F02 · Eventos](features/f02-eventos/spec.md) | Integrada. Avaliação independente pendente | `feature/f02-eventos` | [#2](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/2) | — |
| 3 | [F03 · Compras](features/f03-compras/spec.md) | Integrada. Avaliação independente pendente | `feature/f03-compras` | [#3](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/3) | — |
| 4 | [F04 · API de parceiros](features/f04-api-parceiros/spec.md) | Base no harness e compra compartilhada com F03. Contrato pendente de avaliação | — | — | — |
| 4 | [F05 · Check-in](features/f05-check-in/spec.md) | Integrada. Avaliação independente pendente | `feature/f05-check-in` | [#5](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/5) | — |
| 4 | [F06 · Cancelamento](features/f06-cancelamento/spec.md) | Integrada. Avaliação independente pendente | `feature/f06-cancelamento` | [#4](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/4) | — |
| 5 | [F07 · Painel](features/f07-painel/spec.md) | Integrada. Avaliação independente pendente | `feature/f07-painel` | [#6](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/6) | — |

Cada implementador consulta a [ordem das waves](PRD.md#waves) e trabalha na branch e na worktree da sua feature. Antes de executar duas features em paralelo, o coordenador atribui a edição dos arquivos compartilhados, como rotas, modelos e migrações. A integração ocorre um PR por vez, com os gates executados após cada merge.

Na wave 4, o agente de F05 editou a página de gestão e o agente de F06 editou as rotas e entregou o formulário de cancelamento em um arquivo próprio. O coordenador incluiu o formulário na gestão na branch de F06. O [README](../README.md#wave-4-em-paralelo) registra a sobreposição dos commits.
