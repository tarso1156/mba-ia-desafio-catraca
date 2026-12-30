# Estado das features

O coordenador atualiza esta tabela na `main` quando uma feature muda de estado, ganha um PR ou recebe uma avaliação. O relatório registrado é sempre o mais recente. Uma feature passa a concluída depois da integração à `main` e da aprovação de todos os itens do contrato.

| Wave | Feature | Status | Branch | PR | Último relatório |
| --- | --- | --- | --- | --- | --- |
| 1 | [F01 · Contas e sessões](features/f01-contas/spec.md) | Concluída | `feature/f01-contas` | [#1](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/1) | [Aprovada em 29/12/2026](features/f01-contas/avaliacoes/2026-12-29-a41fd41.md) |
| 2 | [F02 · Eventos](features/f02-eventos/spec.md) | Concluída | `feature/f02-eventos` | [#2](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/2) | [Aprovada em 29/12/2026](features/f02-eventos/avaliacoes/2026-12-29-a41fd41.md) |
| 3 | [F03 · Compras](features/f03-compras/spec.md) | Concluída | `feature/f03-compras` | [#3](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/3) | [Aprovada em 29/12/2026](features/f03-compras/avaliacoes/2026-12-29-a41fd41.md) |
| 4 | [F04 · API de parceiros](features/f04-api-parceiros/spec.md) | Concluída | — | — | [Aprovada em 29/12/2026](features/f04-api-parceiros/avaliacoes/2026-12-29-a41fd41.md) |
| 4 | [F05 · Check-in](features/f05-check-in/spec.md) | Concluída | `feature/f05-check-in` | [#5](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/5) | [Aprovada em 29/12/2026](features/f05-check-in/avaliacoes/2026-12-29-a41fd41.md) |
| 4 | [F06 · Cancelamento](features/f06-cancelamento/spec.md) | Concluída | `feature/f06-cancelamento` | [#4](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/4) | [Aprovada em 29/12/2026](features/f06-cancelamento/avaliacoes/2026-12-29-a41fd41.md) |
| 5 | [F07 · Painel](features/f07-painel/spec.md) | Concluída | `feature/f07-painel` | [#6](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/6) | [Aprovada em 29/12/2026](features/f07-painel/avaliacoes/2026-12-29-a41fd41.md) |

Cada implementador consulta a [ordem das waves](PRD.md#waves) e trabalha na branch e na worktree da sua feature. Antes de executar duas features em paralelo, o coordenador atribui a edição dos arquivos compartilhados, como rotas, modelos e migrações. A integração ocorre um PR por vez, com os gates executados após cada merge.

Na wave 4, o agente de F05 editou a página de gestão e o agente de F06 editou as rotas e entregou o formulário de cancelamento em um arquivo próprio. O coordenador incluiu o formulário na gestão na branch de F06. O [README](../README.md#wave-4-em-paralelo) registra a sobreposição dos commits.
