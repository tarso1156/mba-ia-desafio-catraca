# F01 · Spec de contas e sessões

- O cadastro público recebe nome, e-mail e senha e sempre gera uma conta de participante. O serviço resolve o papel pelo usuário persistido, mesmo que uma requisição forneça um papel. Contas de organizador vêm da seed.
- O login verifica a credencial no servidor. Persistir o hash da senha com um mecanismo de armazenamento de senhas da stack, usando salt. Aplicar unicidade ao e-mail usado para identificar a conta no login.
- Usar uma sessão web revogável. Entregar somente um identificador opaco em cookie inacessível a scripts, com proteção de sessão compatível com o ambiente. Ao sair, invalidar a sessão e limpar o cookie.
- **Handoff para F02 e F03.** O servidor resolve, a partir da sessão, o ID da conta e o papel `participant` ou `organizer`, ou identifica a requisição como anônima. F02 usa papel e ID para restringir a gestão. F03 usa a conta de participante para vincular compras da vitrine e filtrar Meus ingressos. A chave de parceiro é tratada em F04.
