# F07 · Spec do painel do evento

- Carregar os dados somente na URL de gestão autorizada por F02 e filtrar pelo ID do evento. Ler os ingressos dos dois canais com seus status, o preço gravado por F03, o uso registrado por F05 e os efeitos persistidos do cancelamento de F06.
- Produzir as seis métricas a partir de uma leitura consistente do estado do evento.
  - **Confirmados** conta ingressos `confirmed`.
  - **Pendentes** conta ingressos `pending`.
  - **Check-ins** conta ingressos `confirmed` com check-in registrado.
  - **Vagas disponíveis** usa o cálculo de F03.
  - **Receita** soma os centavos gravados em ingressos `confirmed`.
  - **Estornados** conta ingressos `refunded`.
- Formatar a receita em reais na interface. Em evento cancelado, as vagas ficam em zero e a mudança de status dos ingressos elimina confirmados, pendentes, check-ins e receita das contagens correspondentes. Ao recarregar, o painel lê os valores atuais.
