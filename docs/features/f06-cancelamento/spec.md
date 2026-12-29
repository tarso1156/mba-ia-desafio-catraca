# F06 · Spec de cancelamento

- Expor a ação na página de gestão e validar pelo servidor o papel, a propriedade autorizada por F02 e o estado publicado. F02 efetua a transição para `cancelled`; republicação e edição ficam bloqueadas. Catálogo e compra consultam o estado que a operação gravou.
- Usar a mesma transação e trava por evento de F03 para marcar o evento cancelado e transformar os ingressos `confirmed` em `refunded` e `pending` em `cancelled`. Aplicar aos dois canais. Manter os outros status e o registro separado de check-in. A transação entrega a mudança de evento e de ingressos juntas, dentro do limite de 10 segundos sob o cenário de avaliação.
- O processamento de uma resposta do gateway também obtém a trava do evento e só atualiza um ingresso `pending` se o evento segue ativo. Depois que o cancelamento é concluído, uma resposta tardia ou repetida deixa o estado como está. Uma tentativa repetida de cancelar preserva o resultado do cancelamento original.
- **Handoffs.** F05 usa o estado cancelado publicado por F02. F07 observa zero vagas e os status resultantes. F04 usa os mesmos dados de catálogo, disponibilidade e ingressos, sem realizar uma transição própria.
