# F05 · Contrato de check-in

## Pré-requisitos

[Ambiente comum](../README.md#ambiente-comum-de-avaliação), F02 e F03, organizadores A e B, um participante e dois eventos. Preparar ingressos confirmados da vitrine e da API, um pendente ou recusado e um código de outro evento. Usar F04 para observar `checkedIn` e F06 para os casos do evento cancelado.

## Itens verificáveis

| Item | Procedimento e resultado esperado | PRD |
| --- | --- | --- |
| F05-V01 | Na gestão, testar código inexistente e de outro evento, esperando `Ingresso inválido para este evento`. Testar um ingresso pendente ou recusado do próprio evento, esperando `Ingresso não confirmado`. Testar um confirmado pela primeira vez e depois repetir, esperando `Entrada liberada` e `Ingresso já utilizado`. Após cancelar, conferir `Evento cancelado` para um código do evento, inclusive se já usado, e `Ingresso inválido para este evento` para código inexistente ou de outro evento. | F05-A01 |
| F05-V02 | Fazer check-in de um confirmado da vitrine e de outro da API. Consultar os dois IDs pela API e conferir que `status` segue `confirmed` e `checkedIn` fica `true`. Repetir a entrada para cada código e conferir `Ingresso já utilizado`. Com ingressos ainda não confirmados ou de outro evento, conferir respectivamente `Ingresso não confirmado` e `Ingresso inválido para este evento`, sem registrar uso. | F05-A02, X07 |
| F05-V03 | Abrir a gestão como A, dono do evento, e liberar a entrada. Abrir o mesmo endereço como B e confirmar que a ação está restrita e que B não registra check-in. Após A cancelar o evento, testar um código válido desse evento e conferir `Evento cancelado`. | X06 |
