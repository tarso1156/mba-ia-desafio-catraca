# PRD da Catraca

## Objetivo

Permitir que organizadores publiquem e operem eventos pequenos, que participantes comprem ingressos na vitrine e que parceiros vendam pela API. Os dois canais compartilham lotação, status dos ingressos, check-in, cancelamento e números do painel.

O [enunciado](enunciado/README.md) define as regras R01 a R13, o gateway simulado, o contrato público da API e o Fluxo do avaliador. Os IDs abaixo identificam as features e seus critérios de aceite.

As specs, os planos e os contratos estão no [índice das features](features/README.md).

## Features e handoffs

| ID | Feature | Provê | Consome |
| --- | --- | --- | --- |
| F01 | Contas e sessões | Cadastro e sessão do participante, sessão do organizador com conta da seed e identidade e papel do usuário autenticado. | — |
| F02 | Eventos, gestão e vitrine | Cadastro, edição, publicação, vitrine pública, consulta de eventos publicados e ativos, URL de gestão autorizada e estado do evento, incluindo preço e lotação. Provê a transição de publicado para cancelado para F06. | F01 fornece a identidade e o papel para autorizar a gestão. |
| F03 | Compras, ingressos e pagamento | Compra unitária compartilhada, validação do cartão, ocupação e disponibilidade, gateway simulado, status e preço da compra, consulta por ID ou código e área Meus ingressos. Provê a atualização dos ingressos ao cancelar um evento. | F01 fornece a identidade do participante. F02 fornece a publicação, o estado, a lotação e o preço do evento e aplica as permissões de gestão. |
| F04 | API de parceiros | Autenticação por chave e as três rotas do contrato fixo. | F02 fornece os eventos à venda. F03 fornece compras, disponibilidade e consulta de ingressos. |
| F05 | Check-in | Validação de código na gestão do evento, mensagens de check-in e registro de utilização do ingresso. | F02 fornece a gestão autorizada e o estado do evento. F03 fornece o ingresso por código e seu status. |
| F06 | Cancelamento | Ação de cancelar na gestão do evento e aplicação do cancelamento aos ingressos, com tratamento das respostas tardias do gateway. | F02 fornece a gestão autorizada e a transição do evento. F03 fornece a atualização dos ingressos e o processamento das respostas do gateway. |
| F07 | Painel do evento | Contagens, vagas disponíveis e receita na página de gestão. | F02 fornece a gestão autorizada. F03 fornece vagas, ingressos e valores das compras. F05 fornece o registro de check-in. F06 fornece o resultado do cancelamento. |

### Grafo de dependências

Cada seta vai da feature que provê para a que consome. O rótulo identifica o critério cross-feature que verifica a dependência.

```mermaid
flowchart LR
    F01["F01 Contas e sessões"] -->|X01| F02["F02 Eventos, gestão e vitrine"]
    F01 -->|X02| F03["F03 Compras, ingressos e pagamento"]
    F02 -->|X03| F03
    F02 -->|X04| F04["F04 API de parceiros"]
    F03 -->|X05| F04
    F02 -->|X06| F05["F05 Check-in"]
    F03 -->|X07| F05
    F02 -->|X08| F06["F06 Cancelamento"]
    F03 -->|X09| F06
    F02 -->|X10| F07["F07 Painel do evento"]
    F03 -->|X11| F07
    F05 -->|X12| F07
    F06 -->|X13| F07
```

### Waves

| Wave | Features | Integração |
| --- | --- | --- |
| 1 | F01 | Identidades e sessões. |
| 2 | F02 | Eventos, gestão autorizada e vitrine. |
| 3 | F03 | Compra, gateway e ingressos sobre os eventos publicados. |
| 4 | F04, F05, F06 | Implementação em paralelo, em branches separadas, com integração por PRs à `main`. As três features usam os handoffs já entregues por F02 e F03. |
| 5 | F07 | Painel com os dados das compras, dos check-ins e dos cancelamentos. |

## Critérios de aceite por feature

### F01 · Contas e sessões

- **F01-A01.** Um visitante vê a vitrine sem login. Pode criar conta de participante com nome, e-mail e senha, entrar com essa conta e sair.
- **F01-A02.** Os dois organizadores da seed conseguem entrar como organizadores. O produto não oferece autocadastro de organizador. A sessão de participante não dá acesso à área de organizador (R13).

### F02 · Eventos, gestão e vitrine

- **F02-A01.** O organizador cria e edita um evento com nome, data e hora de início, local, lotação inteira de pelo menos 1 e preço em reais maior que zero. Na criação e na edição, o início deve estar no futuro. Campos obrigatórios ausentes e valores que violem essas regras são rejeitados (R01).
- **F02-A02.** O evento nasce em rascunho, fica fora da vitrine enquanto estiver em rascunho e aparece ao ser publicado. O evento cancelado sai da vitrine e fica indisponível para edição e republicação (R02, R11).
- **F02-A03.** Cada evento tem uma URL própria de gestão. Nela o organizador responsável pode editar, publicar, cancelar, fazer check-in e ver o painel nas condições aplicáveis a cada ação (R04).
- **F02-A04.** Um organizador só lista e opera seus próprios eventos. Abrir diretamente a URL de gestão de outro organizador não expõe dados nem permite ações. Visitantes e participantes não acessam a área de organizador (R13).

### F03 · Compras, ingressos e pagamento

- **F03-A01.** Uma compra aceita de evento publicado e ativo cria um único ingresso pendente, com código único, e ocupa uma vaga antes da resposta do gateway. Um cartão diferente de 16 dígitos é rejeitado antes de criar ingresso. Rascunhos e eventos cancelados não aceitam compra (R02, R05, R06, R09).
- **F03-A02.** No modo padrão, o gateway aprova os finais `0001` e `0003` e recusa `0002`, `0004` e qualquer outro final. A resposta leva de 30 a 40 segundos para `0003` e `0004` e de 2 a 5 segundos para os demais. Aprovado passa a confirmado. Recusado passa a recusado e libera a vaga (R05, R08).
- **F03-A03.** Vagas ocupadas correspondem aos ingressos pendentes mais os confirmados. As disponíveis correspondem à lotação menos as ocupadas e ficam em zero no evento cancelado. Ao esgotar, a vitrine exibe `Ingressos esgotados` no lugar da compra ou ao responder à tentativa. Compras simultâneas nunca excedem a lotação (R05, R07).
- **F03-A04.** Em Meus ingressos, o participante vê evento, status e código dos ingressos que comprou. Ingressos de outros participantes e compras da API não aparecem nessa conta. Os rótulos exibidos seguem o enunciado (R09).
- **F03-A05.** Quando o preço muda entre duas compras, a primeira conserva o valor vigente na sua compra e a segunda usa o preço novo (R03).

### F04 · API de parceiros

- **F04-A01.** `GET /api/partner/events`, `POST /api/partner/events/{eventId}/purchases` e `GET /api/partner/tickets/{ticketId}` exigem `X-Api-Key`. Em cada rota, a ausência do cabeçalho ou uma chave inválida retorna `401` com `{"error":"unauthorized"}` (contrato da API).
- **F04-A02.** A listagem responde `200` com `id`, `name`, `startsAt`, `priceCents` e `availableSeats` dos eventos publicados e ativos. A compra válida responde `202` com `ticketId`, `code` e `status: pending`, sem esperar o gateway. IDs são strings (R02, R05, R06, R09).
- **F04-A03.** Com chave válida, a compra verifica primeiro o corpo, depois o evento e por fim a vaga. Corpo inválido retorna `422` com `invalid_request`, evento inexistente, em rascunho ou cancelado retorna `404` com `event_not_available`, e compra sem vaga retorna `409` com `sold_out`. Uma tentativa que falha em mais de uma validação recebe o erro da primeira que falhou (R02, R07, R11 e contrato da API).
- **F04-A04.** A consulta encontra ingressos dos dois canais e responde `200` com `ticketId`, `code`, `eventId`, `status` e `checkedIn`. O status usa `pending`, `confirmed`, `declined`, `cancelled` ou `refunded`, conforme o estado. Um ingresso inexistente retorna `404` com `ticket_not_found` (R08, R09, R10, R11 e contrato da API).
- **F04-A05.** Em duas rodadas independentes, cada uma com um evento novo de lotação 5, 30 compras simultâneas pela API com chave, corpo e cartão válidos resultam em exatamente 5 respostas `202` e 25 respostas `409` (R07).

### F05 · Check-in

- **F05-A01.** Pela gestão, o organizador informa um código. Com o campo disponível, a aplicação usa a primeira condição verdadeira da lista abaixo. Em evento cancelado, `Evento cancelado` também pode aparecer no lugar do campo (R04, R10).

  1. Código inexistente ou de outro evento → `Ingresso inválido para este evento`.
  2. Evento cancelado → `Evento cancelado`.
  3. Ingresso sem confirmação → `Ingresso não confirmado`.
  4. Ingresso já utilizado → `Ingresso já utilizado`.
  5. Em qualquer outro caso → `Entrada liberada`.

- **F05-A02.** Uma entrada liberada registra o check-in separadamente do status confirmado. Repetir o código retorna `Ingresso já utilizado` (R10, R12).

### F06 · Cancelamento

- **F06-A01.** O organizador responsável cancela um evento publicado pela gestão. O cancelamento é irreversível. O evento sai da vitrine e da listagem da API, não vende mais e não pode ser editado nem republicado (R04, R11, R13).
- **F06-A02.** Em até 10 segundos após o cancelamento, os ingressos confirmados passam a estornados e os pendentes passam a cancelados, em ambos os canais. Respostas do gateway recebidas depois do cancelamento não alteram o status desses ingressos (R11).

### F07 · Painel do evento

- **F07-A01.** A gestão mostra **Confirmados** (todos os ingressos confirmados), **Pendentes** (ingressos pendentes), **Check-ins** (confirmados que passaram pelo check-in), **Vagas disponíveis** (conforme R05), **Receita** (soma dos valores pagos nos ingressos confirmados, ao preço de cada compra) e **Estornados** (ingressos estornados). Os números incluem os dois canais de venda (R04, R05, R12).

## Critérios de aceite cross-feature

| ID | Handoff | Verificação |
| --- | --- | --- |
| X01 | F01 → F02 | Como organizador A, crie um evento e abra sua URL de gestão. Como B, como participante e sem sessão, tente abrir a mesma URL e operar o evento. A consegue gerir o evento. B não o vê na lista e as três tentativas sem permissão ficam sem acesso a dados ou ações (R04, R13). |
| X02 | F01 → F03 | Autenticado como participante A, compre pela vitrine e veja evento, status e código em Meus ingressos. Saia, entre com outro participante e confira que o ingresso de A não aparece. A compra pela vitrine exige sessão de participante (R06, R09). |
| X03 | F02 → F03 | Tente comprar um rascunho e confira que a tentativa não cria ingresso. Publique o evento com lotação 2, confirme um ingresso e compre outro com cartão de resposta lenta. Enquanto o segundo estiver pendente, tente reduzir a lotação para 1 e verifique a rejeição. Aumente a lotação para 3 e altere o preço. A vaga aberta aceita uma nova compra pelo preço novo e as compras anteriores conservam seus valores (R02, R03, R05, R06). |
| X04 | F02 → F04 | Crie um rascunho e consulte a listagem da API. O evento fica ausente até a publicação, quando passa a aparecer com os dados do evento e o preço em centavos. Depois do cancelamento, sai da listagem e o `POST` com corpo válido retorna `404` com `event_not_available` (R02, R11). |
| X05 | F03 → F04 | Em um evento de lotação 2, confirme um ingresso pela vitrine e compre pela API com cartão de recusa lenta. O `POST` retorna `202` pendente, a listagem indica zero vagas e nova compra retorna `409` com `sold_out`. Após a recusa, a consulta indica `declined`, a listagem volta a indicar uma vaga e uma compra pela vitrine pode ocupá-la. A consulta da API também retorna o ingresso confirmado da vitrine (R05, R06, R07, R08, R09). |
| X06 | F02 → F05 | Abra a URL de gestão de um evento com o organizador responsável e realize o check-in nela. Outro organizador que abra a mesma URL não consegue fazer check-in. Após cancelar o evento, a página exibe `Evento cancelado` no lugar do campo ou ao testar um código válido do próprio evento (R04, R10, R13). |
| X07 | F03 → F05 | No check-in, use um código pendente ou recusado do evento, um código de outro evento e códigos confirmados da vitrine e da API. Os dois primeiros casos retornam, respectivamente, `Ingresso não confirmado` e `Ingresso inválido para este evento`. Cada código confirmado libera a entrada uma única vez. A consulta da API mantém `confirmed` e mostra `checkedIn: true` após a entrada (R09, R10 e contrato da API). |
| X08 | F02 → F06 | Na gestão de um evento publicado, tente cancelar como outro organizador e confirme que a publicação continua ativa. Cancele como dono e confira na vitrine e na gestão que o evento saiu de venda e que editar e republicar são bloqueados (R04, R11, R13). |
| X09 | F03 → F06 | Cancele um evento que tenha ingressos confirmados e compras ainda pendentes, incluindo vendas dos dois canais. Em até 10 segundos, consulte os ingressos e verifique `refunded` para os confirmados e `cancelled` para os pendentes. Após a resposta tardia do gateway, consulte novamente e confirme os mesmos status (R11). |
| X10 | F02 → F07 | Na URL de gestão, o responsável vê os seis indicadores do evento. Outro organizador, um participante e um visitante não veem nenhum desses dados ao abrir o mesmo endereço (R04, R12, R13). |
| X11 | F03 → F07 | Em um evento de lotação 3, confirme um ingresso da vitrine e um da API a R$ 100,00 cada. Após mudar o preço para R$ 150,00, compre o terceiro com cartão de aprovação lenta e confira, enquanto pendente, Confirmados 2, Pendentes 1, Vagas disponíveis 0 e Receita R$ 200,00. Após confirmar, o painel mostra Confirmados 3, Pendentes 0, Vagas disponíveis 0 e Receita R$ 350,00 (R03, R05, R12). |
| X12 | F05 → F07 | Faça o check-in de um ingresso confirmado. O painel incrementa Check-ins em um e mantém Confirmados e Receita. Uma nova tentativa com o mesmo código mantém as contagens (R10, R12). |
| X13 | F06 → F07 | Cancele um evento com um ingresso confirmado, já utilizado, e outro pendente. Após a atualização dos ingressos em até 10 segundos, o painel mostra Confirmados 0, Pendentes 0, Check-ins 0, Vagas disponíveis 0, Receita R$ 0,00 e Estornados 1. Os números se mantêm depois da resposta tardia do gateway (R05, R11, R12). |

## Fora de escopo

- Deploy e qualquer ambiente além do local.
- Gateway de pagamento real, e-mail e notificações.
- App mobile e avaliação da qualidade visual.
- Cadastro de organizador pelo produto.
- Mais de um ingresso por compra, mapa de assentos, cancelamento ou transferência de ingresso pelo participante.
- Atualização em tempo real. Recarregar a página basta para ver o status atualizado.
- Tratamento específico de fuso horário. O fluxo usa datas com pelo menos um dia de folga.
