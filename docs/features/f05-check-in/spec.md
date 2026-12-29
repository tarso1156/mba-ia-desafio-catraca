# F05 · Spec de check-in

- Expor a ação na URL de gestão de F02. Validar a permissão do organizador no servidor antes de consultar o código. F03 fornece o ingresso identificado pelo código e o vínculo com o evento.
- Para manter o comportamento determinístico, manter o campo disponível na gestão do evento cancelado. Aplicar a ordem de R10: código inexistente ou de outro evento, evento cancelado, ingresso não confirmado, ingresso já utilizado e entrada liberada. Exibir exatamente a mensagem da primeira condição aplicável.
- Usar a transação e a ordem de travas definidas por F03. Dentro dela, conferir o estado atual do evento e do ingresso antes de marcar o check-in. Gravar a utilização somente uma vez, preservando o status de pagamento. Duas tentativas concorrentes para o mesmo código permitem uma única entrada.
- **Handoff.** A consulta de F03 apresenta a utilização no `checkedIn` que F04 publica. F07 lê a mesma informação e só conta check-ins dos ingressos atualmente confirmados.
