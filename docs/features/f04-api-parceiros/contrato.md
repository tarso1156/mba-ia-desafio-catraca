# F04 · Contrato da API de parceiros

## Pré-requisitos

[Ambiente comum](../README.md#ambiente-comum-de-avaliação), terminal com `curl`, `seq`, `xargs`, `sort` e `uniq`, `$API`, `$KEY`, F02 e F03. Para a consulta após check-in e cancelamento, integrar F05 e F06. Para um ingresso da vitrine, obter seu ID pelo procedimento do ambiente comum.

## Itens verificáveis

| Item | Procedimento e resultado esperado | PRD |
| --- | --- | --- |
| F04-V01 | Chame as três rotas sem `X-Api-Key` e repita com chave inválida. Todas retornam `401` com `{"error":"unauthorized"}`. No POST, confirme o mesmo erro enviando também um corpo inválido. | F04-A01 |
| F04-V02 | Crie um rascunho e confirme que a listagem `200` não o contém. Publique e confira `id` string, `name`, `startsAt`, `priceCents` inteiro com o valor do evento e `availableSeats` inteiro com a lotação inicial. Faça uma compra com cartão de aprovação lenta. O POST retorna `202` antes do gateway, com `ticketId` string, `code` e `status: "pending"`. Cancele o evento e verifique que ele some da lista e que o POST válido retorna `404` com `event_not_available`. | F04-A02, X04 |
| F04-V03 | Com chave válida, teste corpo sem campo obrigatório, e-mail inválido e cartão inválido. Todos retornam `422` com `invalid_request`, inclusive num evento inexistente ou esgotado. Com corpo válido, teste evento inexistente, rascunho e cancelado, esperando `404` com `event_not_available`. Para evento publicado e esgotado, espere `409` com `sold_out`. | F04-A03 |
| F04-V04 | Consulte ingressos dos dois canais e confira `200`, `ticketId`, `code`, `eventId`, `status` e `checkedIn`. Use compras que ficam `pending`, `confirmed` e `declined`. Após check-in do confirmado, confira `checkedIn: true` e status `confirmed`; após cancelar evento com um pendente e um confirmado, confira `cancelled` e `refunded`. Um ID inexistente retorna `404` com `ticket_not_found`. | F04-A04 |
| F04-V05 | Em um evento de lotação 2, confirme uma compra pela vitrine e faça outra pela API com cartão final `0004`. A API retorna `202` pendente e a lista mostra zero vagas. Tentar outra compra retorna `409 sold_out`. Após a recusa, a consulta retorna `declined`, a lista volta a mostrar uma vaga e uma compra pela vitrine pode ocupá-la. Consulte também o ingresso inicial da vitrine e confira `confirmed`. | X05 |
| F04-V06 | Em cada um de dois eventos novos publicados de lotação 5, dispare a rajada abaixo com `$EVENT_ID` apontando para o evento da rodada. Cada saída deve mostrar exatamente 5 respostas `202` e 25 respostas `409`. | F04-A05 |

### Rajada de F04-V06

```sh
seq 30 | xargs -P 30 -I{} curl -s -o /dev/null -w '%{http_code}\n' \
  -X POST "$API/api/partner/events/$EVENT_ID/purchases" \
  -H "X-Api-Key: $KEY" -H 'Content-Type: application/json' \
  -d '{"buyerEmail":"carga{}@example.com","cardNumber":"4000000000000001"}' |
  sort | uniq -c
```
