# F07 · Contrato do painel do evento

## Pré-requisitos

[Ambiente comum](../README.md#ambiente-comum-de-avaliação), F02 a F06 integradas, navegador, API de parceiros e contas A, B e participante. Usar os cartões `0001` e `0003` para controlar as compras confirmadas e pendentes e recarregar o painel após cada mudança.

## Itens verificáveis

| Item | Procedimento e resultado esperado | PRD |
| --- | --- | --- |
| F07-V01 | Na URL de gestão, o dono A vê Confirmados, Pendentes, Check-ins, Vagas disponíveis, Receita e Estornados. B, o participante e um visitante que abram a mesma URL não veem os valores nem outros dados do evento. | F07-A01, X10 |
| F07-V02 | Em evento de lotação 3, confirme uma compra da vitrine e uma da API por R$ 100,00 cada. Mude o preço para R$ 150,00 e compre o terceiro com final `0003`. Enquanto pendente, espere Confirmados 2, Pendentes 1, Check-ins 0, Vagas disponíveis 0, Receita R$ 200,00 e Estornados 0. Após confirmar, espere 3, 0, 0, 0, R$ 350,00 e 0, na mesma ordem. | F07-A01, X11 |
| F07-V03 | Registre o check-in de um ingresso confirmado. Ao recarregar, Check-ins aumenta em 1, com Confirmados e Receita iguais. Repita a tentativa com o mesmo código e confira que as contagens continuam iguais. | F07-A01, X12 |
| F07-V04 | Em outro evento, confirme e use um ingresso e crie outro com final `0003`. Cancele enquanto o segundo ainda está pendente. Em até 10 s, espere Confirmados 0, Pendentes 0, Check-ins 0, Vagas disponíveis 0, Receita R$ 0,00 e Estornados 1. Recarregue novamente passados 45 s da compra pendente e confirme os mesmos valores. | F07-A01, X13 |
