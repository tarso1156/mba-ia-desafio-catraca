# Design system da Catraca

A Catraca usa tipografia forte para nomes de eventos, uma faixa lilás para a data e uma divisória perfurada nos ingressos. Na gestão, a mesma linguagem usa superfícies simples para deixar em evidência a ação atual, o resultado do check-in e os números do evento.

- [Referência visual em HTML](preview.html). Abra no navegador para conferir os componentes em conjunto.
- [Folha de estilos compartilhada](../../src/static/catraca/design-system.css). Use o mesmo arquivo nos templates do Django.
- [Enunciado](../enunciado/README.md) e [PRD](../PRD.md). São as referências para as regras e os textos do produto.

## Tokens

| Finalidade | Token | Valor |
| --- | --- | --- |
| Fundo | `--paper` | `#F7F5FC` |
| Superfície | `--surface` | `#FFFFFF` |
| Texto principal | `--ink` | `#211834` |
| Texto secundário | `--muted` | `#564C69` |
| Ação principal | `--brand` | `#4C2A91` |
| Faixa de data e fundo de destaque | `--brand-soft` | `#EDE4FF` |

Os títulos usam uma sans-serif condensada com fallback para a fonte do sistema. O corpo usa a sans-serif do sistema a partir de `1rem`. Códigos de ingresso usam monoespaçada para facilitar a leitura. A escala de espaçamento usa passos de 4, 8, 12, 16, 24 e 32 px. Os controles têm altura mínima de 44 px. A interface deve caber a partir de 320 px, com uma coluna em telas estreitas e grades que se reorganizam onde houver espaço.

## Componentes compartilhados

| Componente | Classes | Aplicação |
| --- | --- | --- |
| Estrutura de página | `.shell`, `.flow`, `.grid`, `.actions` | Cabeçalho, conteúdo e grupos de ações que quebram linha. |
| Evento | `.event-card`, `.event-date`, `.event-body` | Nome, data e hora, local, preço e ação de compra na vitrine. |
| Ingresso | `.ticket`, `.ticket-main`, `.ticket-stub`, `.ticket-code` | Nome do evento e status junto ao código selecionável em Meus ingressos. |
| Botão | `.button`, `.button--secondary`, `.button--danger` | Ação principal, ação de apoio e confirmação do cancelamento. |
| Campo | `.field`, `.input`, `.field-error` | Rótulo visível, controle e erro associado. |
| Status | `.badge` e variante `--pending`, `--confirmed`, `--declined`, `--cancelled` ou `--refunded` | Rótulo textual correspondente ao status do ingresso. |
| Retorno de ação | `.notice` e variante `--good` ou `--bad` | Resultado do check-in, erro de formulário e indisponibilidade. |
| Métricas | `.metrics`, `.metric` | Indicadores do painel usando termos definidos no brief. |

## Aplicação por tela

| Tela | Hierarquia e estados |
| --- | --- |
| Vitrine | Liste os eventos ativos. Cada card mostra nome, data, hora, local e preço. Use `Comprar ingresso` quando a compra estiver disponível e `Ingressos esgotados` quando a lotação for atingida. |
| Cadastro e login | Use uma coluna com rótulos permanentes e uma ação principal por formulário. Em erro, preserve os valores permitidos e associe cada mensagem ao campo correspondente. |
| Meus ingressos | Mostre evento, status e código em cada ingresso. Use os rótulos `pendente`, `confirmado`, `recusado`, `cancelado` e `estornado`. O check-in pode aparecer como informação complementar ao status confirmado. |
| Gestão do evento | Comece pelo nome e estado do evento. Agrupe edição e publicação, check-in e painel em seções com títulos. Reserve a variante de perigo para `Cancelar evento` e informe que a ação é irreversível antes da confirmação. |
| Check-in | Dê destaque ao campo do código e ao retorno ao lado dele. Preserve as mensagens `Ingresso inválido para este evento`, `Evento cancelado`, `Ingresso não confirmado`, `Ingresso já utilizado` e `Entrada liberada`, com a precedência do brief. |
| Painel | Use **Confirmados**, **Pendentes**, **Check-ins**, **Vagas disponíveis**, **Receita** e **Estornados**. Mantenha números e valores alinhados, com receita em reais. |

## Acessibilidade e manutenção

- Use links para navegação e botões para ações. A ordem no HTML deve acompanhar a visual. Preserve os contornos de foco e teste a navegação com Tab e Shift+Tab.
- Dê a cada campo um `label` associado por `for` e `id`. Atribua `aria-invalid="true"` e associe a mensagem com `aria-describedby` quando houver erro.
- Mantenha o texto de status visível, incluindo em telas pequenas. Cor é apoio. Nos retornos atualizados na própria página, use `role="status"` para resultados informativos e `role="alert"` para erros que exigem ação imediata.
- Use `<time>` para data e hora, `<dl>` para as métricas e `lang="pt-BR"` nas páginas. Mantenha o código do ingresso como texto copiável e sem transformação de caixa.
- Ao acrescentar um componente compartilhado, atualize a folha de estilos, esta referência e o exemplo visual na mesma alteração. A prévia HTML serve para consultar o design e os estados; a interface em Django usa dados reais e as regras do PRD.
