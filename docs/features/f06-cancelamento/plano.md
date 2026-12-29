# F06 · Plano de cancelamento

1. Conectar a ação na gestão à autorização e à transição de F02.
2. Executar a transição do evento e a atualização dos ingressos de F03 na mesma transação, com a trava e a ordem de escrita compartilhadas.
3. Confirmar que compra e gateway respeitam o novo estado e que tentativas repetidas preservam os status finais.
4. Verificar o limite de 10 segundos e a corrida com respostas tardias. Após integrar F04 e F05, repetir as observações de saída da API, fechamento de compra e recusa de check-in.
