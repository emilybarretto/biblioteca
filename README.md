# BiblioTech — Sistema de Gestão de Biblioteca

Sistema web em Flask para gestão de acervo, empréstimos e usuários de uma
biblioteca universitária (Alunos, Professores e Bibliotecário/Administrador).

## Como rodar o projeto

```bash
# 1. Crie e ative um ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure o banco de dados MySQL
#    Crie um banco chamado "biblioteca_senai" (ou ajuste as variáveis abaixo).
#    Por padrão o app usa root sem senha em localhost:3306 (ver app/__init__.py).
#    Você também pode sobrescrever via variáveis de ambiente, ex.:
#    set DATABASE_URL=mysql+pymysql://usuario:senha@localhost:3306/biblioteca_senai

# 4. Aplique as migrações
flask db upgrade

# 5. Crie o primeiro usuário Administrador (obrigatório - RF01)
flask criar-admin

# 6. Rode a aplicação
python main.py
```

Acesse **http://127.0.0.1:5000**.

## Funcionalidades implementadas (RF01–RF14)

| RF | Funcionalidade | Onde |
|----|-----------------|------|
| RF01 | Cadastro de usuários (só Admin) | `/usuarios/novo` |
| RF02 | Autenticação (login) | `/login` |
| RF03 | Senhas com hash (bcrypt) | `ControllerUser.criarUsuario` |
| RF04 | Cadastro/edição/exclusão de livros | `/livros/novo`, `/livros/<id>/editar` |
| RF05 | Validação (ISBN duplicado, quantidades ≥ 0) | `ControllerLivro`, `forms.py` |
| RF06 | Registro de empréstimo | `/emprestimos/novo` |
| RF07 | Prazo automático por perfil (7/15 dias) | `ControllerEmprestimo.calcularPrazo` |
| RF08 | Limite de empréstimos por perfil (3/5) | `ControllerEmprestimo.verificarLimite` |
| RF09 | Movimentação de estoque | `registrarEmprestimo` / `registrarDevolucao` |
| RF10 | Consulta pública ao acervo (com filtros) | `/livros` |
| RF11 | Ficha completa do livro | `/livros/<id>` |
| RF12 | Painel do Aluno | `/painel/aluno` |
| RF13 | Painel do Professor + solicitação de aquisição | `/painel/professor`, `/solicitacoes/nova` |
| RF14 | Relatório estatístico | `/relatorio` |

### Extras
- **Exportação do acervo em PDF** (`/livros/pdf`, botão "Exportar PDF" na tela de acervo) usando `reportlab`.
- Aprovação/rejeição de solicitações de aquisição pelo bibliotecário (`/solicitacoes`).
- Histórico completo de empréstimos (`/emprestimos/historico`).
- Empréstimos atrasados são destacados automaticamente (comparando a data prevista com a data atual).

## Perfis de acesso

- **Administrador (Bibliotecário):** cadastra usuários e livros, registra empréstimos/devoluções, avalia solicitações e acessa o relatório.
- **Professor:** vê seus empréstimos e envia solicitações de aquisição de livros.
- **Aluno:** vê seus empréstimos e datas de devolução.
- **Visitante (não logado):** pode apenas consultar o acervo (`/livros`).

## Estrutura do projeto

```
app/
  controllers/     # Regras de negócio (RF04-RF14)
  templates/        # Telas (Jinja2 + Bootstrap 5)
  forms.py          # Formulários com validação (Flask-WTF)
  models.py         # Modelos SQLAlchemy (Usuario, Livro, Emprestimo, Solicitacao)
  pdf_reports.py    # Geração do PDF do acervo (reportlab)
  routes.py         # Rotas da aplicação
  cli.py            # Comando `flask criar-admin`
migrations/         # Migrações Alembic (Flask-Migrate)
main.py             # Ponto de entrada da aplicação
```

> **Nota:** a pasta `biblioTech/` (ambiente virtual antigo) não deve ser
> versionada — já está listada no `.gitignore`. Recomenda-se removê-la do
> repositório (`git rm -r --cached biblioTech`) e recriar o ambiente
> localmente com `python -m venv venv`.
