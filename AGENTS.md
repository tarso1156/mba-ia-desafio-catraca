# Catraca

## Ambiente

- Subir e esperar a aplicação ficar disponível com `./scripts/up`.
- Derrubar os serviços mantendo o volume local com `./scripts/down`.
- Rodar os gates com `./scripts/gates`. O comando valida a configuração, confere as migrações e executa os testes com PostgreSQL.
- Reexecutar a seed com `docker compose exec -T web python manage.py seed` após subir o ambiente.

## Regras do projeto

- Use as regras R01 a R13, as mensagens e o contrato público da API do [enunciado](docs/enunciado/README.md). Confira os handoffs, a wave e os critérios da feature no [PRD](docs/PRD.md).
- Concentre os fontes da aplicação em `src/`. Use Python e Django com PostgreSQL e mantenha o runtime no Docker Compose. Preserve o gateway simulado como modo padrão e nunca inclua chaves reais de pagamento.
- Nas operações que alteram ocupação, lotação, preço ou estado de venda, siga a trava por evento definida na [spec de compras](docs/features/f03-compras/spec.md). Valide o organizador no servidor antes de ler ou modificar dados de gestão.
- Nos templates, reutilize os tokens e componentes do [design system](docs/design-system/README.md). Preserve os rótulos, as mensagens do brief e o acesso por teclado.
- Use os contratos para avaliação independente da implementação. Atualize o [README da raiz](README.md#manutenção-deste-readme) na mesma alteração que mudar o ambiente, os artefatos ou o estado da entrega.

## Artefatos

- [Enunciado](docs/enunciado/README.md)
- [PRD](docs/PRD.md)
- [Specs, planos e contratos](docs/features/README.md)
- [Design system](docs/design-system/README.md)
- [Estado das features](docs/estado.md)
- [Estado da entrega e mapa dos artefatos](README.md#estado-do-projeto)
