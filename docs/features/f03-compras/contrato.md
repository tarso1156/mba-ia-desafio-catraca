# F03 · Contrato de compras, ingressos e pagamento

## Pré-requisitos

[Ambiente comum](../README.md#ambiente-comum-de-avaliação), F01 e F02, dois participantes e eventos de teste com vagas. Usar a edição de evento pela gestão. Quando um item pede conferir o valor original de uma compra, o teste de integração lê o preço gravado no ingresso que a operação criou.

## Itens verificáveis

| Item | Procedimento e resultado esperado | PRD |
| --- | --- | --- |
| F03-V01 | Em evento publicado, tente comprar com cartão de tamanho inválido e com 16 caracteres que incluam letra. Confira que não há ingresso. Com cartão válido, cada compra aceita cria um único ingresso, inicialmente pendente, já ocupando uma vaga. Compare os códigos de duas compras aceitas e verifique que são distintos. Exercite também uma tentativa de compra de rascunho e de evento cancelado no teste de integração da operação e confirme que não criam ingresso. | F03-A01 |
| F03-V02 | No modo padrão, compre com finais `0001`, `0002`, `0003`, `0004` e um final diferente, em evento com vagas suficientes. Registre o tempo de cada decisão do simulador. Confira aprovação para `0001` e `0003`, recusa para os demais, janela de 30–40 s para `0003` e `0004` e de 2–5 s para os demais. A recusa libera a vaga, enquanto a aprovação mantém a vaga ocupada. | F03-A02 |
| F03-V03 | Num evento de lotação 2, confirme uma compra e mantenha outra pendente com recusa lenta. Confira zero vagas e `Ingressos esgotados` na vitrine. Após a recusa, confira uma vaga disponível. No teste de integração, inicie em paralelo compras acima da lotação em evento novo e confira que o total de ingressos pendentes e confirmados nunca passa do limite. Confirme que o cálculo para evento cancelado retorna zero. | F03-A03 |
| F03-V04 | Como participante A, compre pela vitrine, confira evento, código e status com os rótulos do brief, saia e entre como outro participante. O ingresso de A não aparece na segunda conta, e sem sessão a compra pela vitrine exige autenticação. Exercite também a operação da compra de parceiro com o mesmo e-mail da conta e confirme que ela não aparece em Meus ingressos. | F03-A04, X02 |
| F03-V05 | Comece pelo rascunho e confirme que uma tentativa de compra não cria ingresso. Publique com lotação 2 e preço de R$ 100,00. Confirme uma compra e mantenha a segunda pendente com aprovação lenta. Tente reduzir para 1 antes de completar 30 s da segunda compra, depois aumente para 3 e altere o preço para R$ 150,00. A redução falha, a vaga aberta aceita compra e os ingressos guardam, respectivamente, R$ 100,00, R$ 100,00 e R$ 150,00. | F03-A05, X03 |
