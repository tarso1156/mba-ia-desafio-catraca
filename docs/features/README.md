# Documentação das features

As specs, os planos e os contratos usam os IDs do [PRD](../PRD.md) e o [enunciado](../enunciado/README.md).

| Feature | Spec | Plano | Contrato |
| --- | --- | --- | --- |
| F01 · Contas e sessões | [Spec](f01-contas/spec.md) | [Plano](f01-contas/plano.md) | [Contrato](f01-contas/contrato.md) |
| F02 · Eventos, gestão e vitrine | [Spec](f02-eventos/spec.md) | [Plano](f02-eventos/plano.md) | [Contrato](f02-eventos/contrato.md) |
| F03 · Compras, ingressos e pagamento | [Spec](f03-compras/spec.md) | [Plano](f03-compras/plano.md) | [Contrato](f03-compras/contrato.md) |
| F04 · API de parceiros | [Spec](f04-api-parceiros/spec.md) | [Plano](f04-api-parceiros/plano.md) | [Contrato](f04-api-parceiros/contrato.md) |
| F05 · Check-in | [Spec](f05-check-in/spec.md) | [Plano](f05-check-in/plano.md) | [Contrato](f05-check-in/contrato.md) |
| F06 · Cancelamento | [Spec](f06-cancelamento/spec.md) | [Plano](f06-cancelamento/plano.md) | [Contrato](f06-cancelamento/contrato.md) |
| F07 · Painel do evento | [Spec](f07-painel/spec.md) | [Plano](f07-painel/plano.md) | [Contrato](f07-painel/contrato.md) |

## Ambiente comum de avaliação

- Subir o produto pelo comando do README de entrega, com a seed e o gateway simulado no modo padrão. Usar as credenciais e os endereços documentados pela entrega.
- Usar eventos novos, nomes distinguíveis e datas futuras com pelo menos um dia de folga, exceto nos casos de validação de data. Separar sessões de usuários em janelas ou perfis diferentes quando o cenário alternar papéis.
- Para verificações da API, usar `curl`, o endereço `$API` e a chave `$KEY` do README de entrega. Para medir o gateway, usar o modo padrão e registrar o tempo relativo à aceitação da compra. Recarregar a tela ou consultar a API para observar transições.
- Nos casos que precisam de um ID de ingresso da vitrine, o teste de integração pode capturar o ID do ingresso que a compra criou ou localizá-lo pelo código persistido. A interface pública só precisa mostrar os campos definidos no brief.
- Executar cada item no commit em que todos os recursos citados estejam disponíveis. Os contratos indicam os itens que dependem de integração posterior. Registrar evidência e veredito por item conforme o enunciado.
