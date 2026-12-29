# F06 · Contrato de cancelamento

## Pré-requisitos

[Ambiente comum](../README.md#ambiente-comum-de-avaliação), F02 a F04, organizadores A e B, um participante e um evento publicado de A com lotação para quatro compras. Usar cartões final `0001` para confirmados e `0003` ou `0004` para pendentes lentos. Anotar os horários de aceitação das compras lentas e do cancelamento.

## Itens verificáveis

| Item | Procedimento e resultado esperado | PRD |
| --- | --- | --- |
| F06-V01 | Tente cancelar como B pela URL de gestão do evento de A e confira que a publicação continua ativa. Como A, cancele pela gestão. Verifique que o evento sai da vitrine e da listagem da API, que a vitrine não permite comprar e que um POST válido pela API retorna `404` com `event_not_available`. Confira que a edição e a republicação estão bloqueadas. | F06-A01, X08 |
| F06-V02 | Em outro evento, confirme uma compra pela vitrine e uma pela API. Faça então duas compras lentas, uma de cada canal, usando finais `0003` e `0004`. Cancele antes de ambas completarem 30 s. Em até 10 s da ação, consulte os quatro ingressos. Os confirmados ficam `refunded` e os pendentes ficam `cancelled`. Reconsulte após 45 s da última compra lenta e confira que os quatro status permanecem iguais. | F06-A02, X09 |
