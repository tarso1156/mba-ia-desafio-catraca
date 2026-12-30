# Catraca

A Catraca é um projeto de venda de ingressos para eventos pequenos. O MVP inclui uma vitrine para participantes, uma API de parceiros e uma área de gestão onde o organizador publica e cancela eventos, realiza check-in e acompanha o painel. Os dois canais de venda compartilham a lotação e o estado dos ingressos.

## Estado do projeto

| Requisito | Estado |
| --- | --- |
| 1. PRD que conecta as features | Documentado e validado. O PRD define 7 features, 13 dependências com critérios cross-feature e 5 waves. Todas as regras de R01 a R13 aparecem nos critérios de aceite. |
| 2. Spec, plano e contrato por feature | Documentado e validado. Os 21 documentos incluem 26 itens verificáveis que cobrem os 21 critérios por feature e os 13 critérios cross-feature do PRD. |
| 3. Harness mínimo | Implementado e verificado em clone limpo de um snapshot local na `main`. Inclui scripts de subir, derrubar e gates, seed reexecutável, gateway simulado e `AGENTS.md`. |
| 4. Entrega em waves | Implementada e verificada. F01 ([PR #1](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/1)), F02 ([PR #2](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/2)) e F03 ([PR #3](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/3)) foram integradas em ordem. F05 e F06 foram implementadas em paralelo e integradas à `main`. O painel F07 ([PR #6](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/6)) fechou a última wave. |
| 5. Avaliação independente | Concluída. Sete [relatórios](docs/features/README.md) registram a aprovação dos 26 itens dos contratos no commit `a41fd41`. |
| 6. Arquivo de estado | [Tabela de acompanhamento](docs/estado.md) atualizada com as sete features concluídas e seus relatórios mais recentes. |

Na verificação do harness, os seis testes passaram no PostgreSQL, incluindo duas rodadas de 30 compras simultâneas para cinco vagas. A compra HTTP retornou `202` pendente e foi confirmada pelo processo do gateway em 2–5 segundos. A seed foi reexecutada sobre a base já carregada, e o ambiente preservou as contas e o ingresso após derrubar e subir novamente. A derrubada encerrou os containers e a porta da aplicação.

## Mapa dos artefatos

- [Enunciado original](docs/enunciado/README.md) com o brief, as regras, os critérios de aceite e o Fluxo do avaliador.
- [PRD](docs/PRD.md) com as features, os handoffs, o grafo de dependências, as waves e os critérios de aceite.
- [Índice das features](docs/features/README.md) com as specs, os planos, os contratos, os relatórios e o ambiente comum de avaliação.
- [Design system](docs/design-system/README.md) com os tokens, os componentes, os padrões de tela e a referência visual do frontend.
- [AGENTS.md](AGENTS.md) com os comandos, as regras do projeto e os artefatos.
- [Estado das features](docs/estado.md) com status, branches, PRs e relatórios de avaliação.
- [PRs da wave paralela](#wave-4-em-paralelo) com as listas públicas de commits.

### Wave 4 em paralelo

Dois agentes implementaram check-in e cancelamento em branches e worktrees separadas. Os dois PRs foram integrados à `main`. Os horários em UTC de autoria e de commit coincidem.

| Feature | PR | Lista de commits | Primeiro commit | Último commit |
| --- | --- | --- | --- | --- |
| F05 · Check-in | [#5](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/5) | [Commits de F05](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/5/commits) | `1893362` · 29/12/2026 02:16:59 | `f2553df` · 29/12/2026 02:19:09 |
| F06 · Cancelamento | [#4](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/4) | [Commits de F06](https://github.com/tarso1156/mba-ia-desafio-catraca/pull/4/commits) | `2513fd2` · 29/12/2026 02:16:28 | `f872b92` · 29/12/2026 02:18:06 |

O primeiro commit de F05 antecede o último de F06, e o primeiro de F06 antecede o último de F05.

Após os dois merges, os 27 testes passaram no PostgreSQL. No fluxo HTTP com o gateway do Compose, o check-in manteve o status do ingresso confirmado, bloqueou o uso repetido e informou o cancelamento do evento. Após cancelar, os dois ingressos confirmados ficaram `refunded` e os dois pendentes ficaram `cancelled`, um de cada canal por status. Os quatro estados permaneceram após o processamento das respostas tardias do gateway.

Na integração da última wave, os 31 testes passaram no PostgreSQL. O fluxo HTTP confirmou R$ 350,00 de receita para três ingressos comprados a preços diferentes. O check-in repetido manteve a contagem em um. Depois do cancelamento e da resposta tardia do gateway, o painel manteve três estornos e os demais indicadores em zero.

### Verificação integrada

Os passos 1 a 17 do [Fluxo do avaliador](docs/enunciado/README.md#fluxo-do-avaliador) foram executados em 29/12/2026 em um clone do repositório público no commit `a41fd41`. O ambiente usou a porta local 18105, PostgreSQL e os tempos padrão do gateway simulado. A opção documentada `CATRACA_BUILD_NETWORK=host` foi usada no build.

| Passos | Evidência observada |
| --- | --- |
| 1–4 | A seed estava disponível após a subida. O evento em rascunho ficou fora dos catálogos, a data passada foi rejeitada e a publicação apresentou 2 vagas e preço de 10000 centavos na API. |
| 5–8 | A compra da vitrine passou de pendente para confirmada em 3,22 s. A compra lenta via API retornou `202` e ocupou a última vaga. A recusa liberou uma vaga e a compra seguinte confirmou em 3,11 s. |
| 9–11 | A redução de lotação foi rejeitada. O painel mostrou três confirmados e R$ 350,00 de receita. O check-in contou uma única entrada, e as sessões sem acesso à gestão não receberam dados do evento. |
| 12–14 | O evento cancelado saiu dos catálogos e novas compras retornaram `404 event_not_available`. O ingresso confirmado foi estornado e o pendente permaneceu cancelado após 45 s. O painel mostrou um estorno e os demais indicadores zerados. |
| 15–16 | Cada rajada de 30 compras retornou cinco respostas `202` e 25 respostas `409`. Os painéis mostraram cinco confirmados e zero vagas em 3,15 s e 3,14 s. A API rejeitou chaves inválidas ou ausentes nas três rotas e retornou os erros esperados para cartão inválido e ingresso inexistente. |
| 17 | Os 31 testes dos gates passaram. A derrubada encerrou os containers e a porta do projeto isolado. O reinício preservou o login das três contas da seed. |

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| [`src/manage.py`](src/manage.py) | Ponto de entrada dos comandos do Django. |
| [`src/catraca/`](src/catraca/) | Configuração e rotas do projeto Django. |
| [`src/tickets/`](src/tickets/) | Aplicação Django com modelos, serviços, templates, migrações e testes. |
| [`src/static/`](src/static/) | Arquivos estáticos da aplicação, incluindo o CSS do design system. |
| [`scripts/`](scripts/) | Comandos do ambiente local. |
| [`docs/`](docs/) | Documentação do projeto. |
| [`docs/enunciado/`](docs/enunciado/) | Enunciado original. |

A imagem Docker copia `src/` para `/app/src` e executa o Django a partir desse diretório. Use os comandos do Compose na raiz do repositório.

## Como rodar

Use Docker com o plugin Docker Compose. Python e PostgreSQL são executados em containers. Os scripts funcionam a partir da raiz do repositório.

| Comando | Resultado |
| --- | --- |
| `./scripts/up` | Constrói a imagem, sobe o PostgreSQL, aplica as migrações, carrega a seed e espera a aplicação ficar disponível. |
| `./scripts/down` | Encerra os serviços e mantém os dados locais no volume do PostgreSQL. |
| `./scripts/gates` | Sobe o ambiente, valida a configuração e as migrações e roda os testes automatizados em um banco de teste PostgreSQL. |
| `docker compose exec -T web python manage.py seed` | Reexecuta a seed sobre a base em uso, preservando as contas e o evento já criados. |

`./scripts/up` e `./scripts/gates` usam a rede do host por padrão durante o build da imagem. Para escolher a rede padrão do Docker para o build, rode `CATRACA_BUILD_NETWORK=default ./scripts/up` ou `CATRACA_BUILD_NETWORK=default ./scripts/gates`. Os serviços continuam na rede do Compose.

### Exercitar uma venda simulada

A seed inclui **Jazz no Porão**, um evento publicado que permite testar o gateway pela API sem preparar o catálogo. O comando abaixo retorna `202` com `ticketId`, `code` e `status: "pending"`. Use o `ticketId` retornado na consulta seguinte. Com o cartão de teste final `0001`, o ingresso muda para `confirmed` quando o gateway processa a tarefa.

```sh
API=http://127.0.0.1:8000
KEY=catraca-partner-local
EVENT_ID=b698c9b3-2da1-4b16-b9fb-dafa08799f87

curl -i -X POST "$API/api/partner/events/$EVENT_ID/purchases" \
  -H "X-Api-Key: $KEY" -H 'Content-Type: application/json' \
  -d '{"buyerEmail":"comprador@example.com","cardNumber":"4000000000000001"}'

# Substitua pelo ticketId retornado e consulte após a resposta do gateway.
curl -i -H "X-Api-Key: $KEY" "$API/api/partner/tickets/ID_DO_INGRESSO"
```

A vitrine lista os eventos publicados. Entre com a conta de participante para comprar e consultar seus ingressos em `/meus-ingressos/`. Entre com uma conta de organizador para criar, editar e publicar eventos em `/gestao/`. Na gestão de um evento, o dono pode registrar check-in pelo código do ingresso e cancelar o evento publicado. O painel da mesma página mostra Confirmados, Pendentes, Check-ins, Vagas disponíveis, Receita e Estornados.

## Endereços

- **Interface (`$WEB`)** `http://127.0.0.1:8000/`
- **Base da API (`$API`)** `http://127.0.0.1:8000` com rotas em `/api/partner/`.

Altere a porta local com `CATRACA_PORT`, se necessário.

## Credenciais

| Conta | E-mail | Senha local inicial |
| --- | --- | --- |
| Organizador A | `organizador-a@catraca.test` | `catraca-local-2026` |
| Organizador B | `organizador-b@catraca.test` | `catraca-local-2026` |
| Participante | `participante@catraca.test` | `catraca-local-2026` |

A chave de parceiro local (`$KEY`) é `catraca-partner-local`. Defina `CATRACA_PARTNER_KEY` para usar outra chave local. `CATRACA_SEED_PASSWORD` altera a senha inicial de contas que ainda serão criadas. O gateway vem simulado e usa somente os cartões de teste do brief.

## Decisões técnicas

- **Stack.** Escolhemos Python com Django para aproveitar a autenticação, os formulários e as migrações do framework. Os templates do Django atendem à vitrine e à gestão em HTML e CSS. A API também roda no Django, o que permite compartilhar as regras de compra entre os dois canais. O PostgreSQL oferece as transações e as travas por linha usadas para respeitar a lotação sob concorrência. O Docker Compose permite ao avaliador subir o banco, aplicar as migrações, carregar a seed e executar a aplicação e o processo do gateway com o mesmo comando, sem instalar Python ou PostgreSQL na máquina.
- **Lotação sob concorrência.** A compra usa uma transação com trava por evento antes do cálculo de vagas e da criação do ingresso. A mesma proteção coordena alterações de lotação e preço, respostas do gateway, check-in e cancelamento. O [contrato da API](docs/features/f04-api-parceiros/contrato.md) verifica duas rajadas de 30 compras simultâneas em eventos novos de lotação 5.
- **Gateway assíncrono.** A compra grava o ingresso pendente e a tarefa do simulador na mesma transação. O processamento aplica o resultado posteriormente, usando os tempos do enunciado. O [contrato de cancelamento](docs/features/f06-cancelamento/contrato.md) verifica que uma resposta tardia preserva os status resultantes do cancelamento.
- **Painel do evento.** Uma consulta lê a lotação, o estado do evento e as métricas dos dois canais. A receita usa o preço gravado em cada ingresso confirmado. As vagas usam o mesmo cálculo da compra, inclusive após o cancelamento.
- **Avaliação independente.** Três subagentes iniciaram sessões de contexto vazio e receberam somente o escopo de avaliação. Cada um executou seus contratos em uma worktree destacada no mesmo commit e com ambiente e banco próprios no Compose. Os relatórios registram data, commit, ferramenta, modelo, veredito e evidência por item. Após o primeiro commit de um relatório, uma reavaliação deve gerar outro arquivo e atualizar o link no [arquivo de estado](docs/estado.md).

## Manutenção deste README

Atualize este README na mesma alteração que mudar o estado de um requisito, adicionar ou mover artefatos, decidir a stack, alterar comandos, endereços ou credenciais locais, publicar relatórios ou integrar PRs de uma wave. Registre como validado apenas o que já tiver sido verificado.
