from functools import wraps

from flask import (
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    make_response
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app import app, db, bcrypt
from app.models import Usuario, Livro, Emprestimo, Solicitacao

from app.forms import (
    LoginForm,
    UsuarioForm,
    LivroForm,
    EmprestimoForm,
    SolicitacaoForm
)

from app.controllers.controllerUser import ControllerUser
from app.controllers.controllerLivro import ControllerLivro
from app.controllers.controllerEmprestimo import ControllerEmprestimo
from app.controllers.controllerSolicitacao import ControllerSolicitacao


# ==========================
# DECORADORES DE PERFIL
# ==========================

def perfil_required(*perfis):
    """Restringe o acesso da rota aos perfis informados (ex.: 'ADMIN')."""

    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Por favor, faça login para acessar esta página.', 'warning')
                return redirect(url_for('login'))

            if current_user.perfil not in perfis:
                flash('Você não tem permissão para acessar esta página.', 'danger')
                return redirect(url_for('painel'))

            return f(*args, **kwargs)
        return wrapped
    return decorator


admin_required = perfil_required('ADMIN')
professor_required = perfil_required('PROFESSOR')


# ==========================
# HOME / AUTENTICAÇÃO
# ==========================

@app.route('/')
def index():
    return redirect(url_for('listar_livros'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('listar_livros'))

    form = LoginForm()

    if form.validate_on_submit():
        user = Usuario.query.filter_by(email=form.email.data).first()

        if user and bcrypt.check_password_hash(user.senha, form.senha.data):
            login_user(user)
            flash(f'Bem-vindo(a), {user.nome}!', 'success')
            return redirect(url_for('listar_livros'))

        flash('Email ou senha inválidos.', 'danger')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('login'))


@app.route('/painel')
@login_required
def painel():
    if current_user.perfil == 'ALUNO':
        return redirect(url_for('painel_aluno'))

    if current_user.perfil == 'PROFESSOR':
        return redirect(url_for('painel_professor'))

    if current_user.perfil == 'ADMIN':
        return redirect(url_for('listar_emprestimos'))

    return redirect(url_for('listar_livros'))


# ==========================
# USUÁRIOS (RF01 / RF02 / RF03) - somente ADMIN
# ==========================

@app.route('/usuarios')
@admin_required
def listar_usuarios():
    usuarios = ControllerUser.getAllUsers()
    return render_template('usuarios_lista.html', usuarios=usuarios)


@app.route('/usuarios/novo', methods=['GET', 'POST'])
@admin_required
def novo_usuario():
    form = UsuarioForm()

    if form.validate_on_submit():
        if ControllerUser.emailExiste(form.email.data):
            flash('Já existe um usuário cadastrado com este email.', 'danger')
        else:
            ControllerUser.criarUsuario(
                nome=form.nome.data,
                email=form.email.data,
                senha=form.senha.data,
                perfil=form.perfil.data
            )
            flash('Usuário cadastrado com sucesso.', 'success')
            return redirect(url_for('listar_usuarios'))

    return render_template('usuario_form.html', form=form)


@app.route('/usuarios/<int:id>/excluir', methods=['POST'])
@admin_required
def excluir_usuario(id):
    if id == current_user.id:
        flash('Você não pode excluir o próprio usuário.', 'warning')
        return redirect(url_for('listar_usuarios'))

    resultado = ControllerUser.excluirUsuario(id)

    if resultado is None:
        flash('Usuário não encontrado.', 'danger')
    elif resultado is False:
        flash('Não é possível excluir: o usuário possui empréstimos ativos.', 'danger')
    else:
        flash('Usuário excluído com sucesso.', 'success')

    return redirect(url_for('listar_usuarios'))


# ==========================
# LIVROS / ACERVO (RF04 / RF05 / RF10 / RF11)
# ==========================

@app.route('/livros')
def listar_livros():
    """RF10: acessível a qualquer visitante, mesmo sem login."""

    titulo = request.args.get('titulo', '')
    categoria = request.args.get('categoria', '')

    livros = ControllerLivro.filtrarLivros(titulo, categoria)
    categorias = ControllerLivro.getCategorias()

    return render_template(
        'livros_lista.html',
        livros=livros,
        categorias=categorias,
        titulo=titulo,
        categoria_selecionada=categoria
    )


@app.route('/livros/<int:id>')
def detalhes_livro(id):
    """RF11: ficha completa do livro."""

    livro = ControllerLivro.getBookById(id)

    if not livro:
        abort(404)

    return render_template('livro_detalhes.html', livro=livro)


@app.route('/livros/novo', methods=['GET', 'POST'])
@admin_required
def novo_livro():
    form = LivroForm()

    if form.validate_on_submit():
        if ControllerLivro.isbnExiste(form.isbn.data):
            flash('Já existe um livro cadastrado com este ISBN.', 'danger')
        else:
            ControllerLivro.criarLivro(
                isbn=form.isbn.data,
                titulo=form.titulo.data,
                autor=form.autor.data,
                categoria=form.categoria.data,
                editora=form.editora.data,
                ano=form.ano.data,
                quantidade_total=form.quantidade_total.data
            )
            flash('Livro cadastrado com sucesso.', 'success')
            return redirect(url_for('listar_livros'))

    return render_template('livro_form.html', form=form, livro=None)


@app.route('/livros/<int:id>/editar', methods=['GET', 'POST'])
@admin_required
def editar_livro(id):
    livro = ControllerLivro.getBookById(id)

    if not livro:
        abort(404)

    form = LivroForm(obj=livro) if request.method == 'GET' else LivroForm()

    if request.method == 'GET':
        form.isbn.data = livro.isbn
        form.titulo.data = livro.titulo
        form.autor.data = livro.autor
        form.categoria.data = livro.categoria
        form.editora.data = livro.editora
        form.ano.data = livro.ano
        form.quantidade_total.data = livro.quantidade_total

    if form.validate_on_submit():
        if ControllerLivro.isbnExiste(form.isbn.data, excluir_id=livro.id):
            flash('Já existe outro livro cadastrado com este ISBN.', 'danger')
        else:
            ControllerLivro.atualizarLivro(
                livro,
                isbn=form.isbn.data,
                titulo=form.titulo.data,
                autor=form.autor.data,
                categoria=form.categoria.data,
                editora=form.editora.data,
                ano=form.ano.data,
                quantidade_total=form.quantidade_total.data
            )
            flash('Livro atualizado com sucesso.', 'success')
            return redirect(url_for('listar_livros'))

    return render_template('livro_form.html', form=form, livro=livro)


@app.route('/livros/<int:id>/excluir', methods=['POST'])
@admin_required
def excluir_livro(id):
    resultado = ControllerLivro.deleteBook(id)

    if resultado is None:
        flash('Livro não encontrado.', 'danger')
    elif resultado is False:
        flash('Não é possível excluir: há empréstimos ativos deste livro.', 'danger')
    else:
        flash(f'Livro "{resultado}" excluído com sucesso.', 'success')

    return redirect(url_for('listar_livros'))


@app.route('/livros/pdf')
@admin_required
def exportar_livros_pdf():
    """Exporta o acervo completo em PDF."""

    from app.pdf_reports import gerar_pdf_acervo

    livros = ControllerLivro.getAllBooks()
    pdf_bytes = gerar_pdf_acervo(livros)

    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=acervo_bibliotech.pdf'

    return response


# ==========================
# EMPRÉSTIMOS (RF06 / RF07 / RF08 / RF09) - somente ADMIN (bibliotecário)
# ==========================

@app.route('/emprestimos')
@admin_required
def listar_emprestimos():
    emprestimos = ControllerEmprestimo.listarEmprestimosAtivos()
    return render_template('emprestimos_lista.html', emprestimos=emprestimos)


@app.route('/emprestimos/historico')
@admin_required
def historico_emprestimos():
    emprestimos = ControllerEmprestimo.listarHistorico()
    return render_template('emprestimos_historico.html', emprestimos=emprestimos)


@app.route('/emprestimos/novo', methods=['GET', 'POST'])
@admin_required
def novo_emprestimo():
    form = EmprestimoForm()

    form.usuario_id.choices = [
        (u.id, f'{u.nome} ({u.perfil.title()})')
        for u in Usuario.query.filter(Usuario.perfil.in_(['ALUNO', 'PROFESSOR'])).order_by(Usuario.nome).all()
    ]

    form.livro_id.choices = [
        (l.id, f'{l.titulo} — {l.quantidade_disponivel} disponível(is)')
        for l in Livro.query.filter(Livro.quantidade_disponivel > 0).order_by(Livro.titulo).all()
    ]

    if not form.usuario_id.choices:
        flash('Não há alunos ou professores cadastrados para realizar um empréstimo.', 'warning')

    if not form.livro_id.choices:
        flash('Não há livros com exemplares disponíveis no momento.', 'warning')

    if form.validate_on_submit():
        usuario = ControllerUser.getUserById(form.usuario_id.data)
        livro = ControllerLivro.getBookById(form.livro_id.data)

        emprestimo, erro = ControllerEmprestimo.registrarEmprestimo(usuario, livro)

        if erro:
            flash(erro, 'danger')
        else:
            flash(
                f'Empréstimo registrado: "{livro.titulo}" para {usuario.nome}. '
                f'Devolução prevista para {emprestimo.data_prevista.strftime("%d/%m/%Y")}.',
                'success'
            )
            return redirect(url_for('listar_emprestimos'))

    return render_template('emprestimo_form.html', form=form)


@app.route('/emprestimos/<int:id>/devolver', methods=['POST'])
@admin_required
def devolver_emprestimo(id):
    emprestimo = ControllerEmprestimo.getEmprestimoById(id)

    if not emprestimo:
        abort(404)

    if ControllerEmprestimo.registrarDevolucao(emprestimo):
        flash(f'Devolução de "{emprestimo.livro.titulo}" registrada com sucesso.', 'success')
    else:
        flash('Este empréstimo já havia sido devolvido.', 'warning')

    return redirect(url_for('listar_emprestimos'))


# ==========================
# PAINEL DO ALUNO (RF12)
# ==========================

@app.route('/painel/aluno')
@perfil_required('ALUNO')
def painel_aluno():
    emprestimos = ControllerEmprestimo.listarPorUsuario(current_user.id)
    return render_template('painel_aluno.html', emprestimos=emprestimos)


# ==========================
# PAINEL DO PROFESSOR (RF13)
# ==========================

@app.route('/painel/professor')
@professor_required
def painel_professor():
    emprestimos = ControllerEmprestimo.listarPorUsuario(current_user.id)
    solicitacoes = ControllerSolicitacao.listarPorProfessor(current_user.id)
    return render_template(
        'painel_professor.html',
        emprestimos=emprestimos,
        solicitacoes=solicitacoes
    )


@app.route('/solicitacoes/nova', methods=['GET', 'POST'])
@professor_required
def nova_solicitacao():
    form = SolicitacaoForm()

    if form.validate_on_submit():
        ControllerSolicitacao.salvarSolicitacao(form, current_user.id)
        flash('Solicitação de aquisição enviada ao bibliotecário.', 'success')
        return redirect(url_for('painel_professor'))

    return render_template('solicitacao_form.html', form=form)


# ==========================
# SOLICITAÇÕES DE AQUISIÇÃO - avaliação pelo ADMIN (RF13)
# ==========================

@app.route('/solicitacoes')
@admin_required
def listar_solicitacoes():
    solicitacoes = ControllerSolicitacao.listarSolicitacoes()
    return render_template('solicitacoes_lista.html', solicitacoes=solicitacoes)


@app.route('/solicitacoes/<int:id>/aprovar', methods=['POST'])
@admin_required
def aprovar_solicitacao(id):
    if ControllerSolicitacao.aprovarSolicitacao(id):
        flash('Solicitação aprovada.', 'success')
    else:
        flash('Solicitação não encontrada.', 'danger')

    return redirect(url_for('listar_solicitacoes'))


@app.route('/solicitacoes/<int:id>/rejeitar', methods=['POST'])
@admin_required
def rejeitar_solicitacao(id):
    if ControllerSolicitacao.rejeitarSolicitacao(id):
        flash('Solicitação rejeitada.', 'info')
    else:
        flash('Solicitação não encontrada.', 'danger')

    return redirect(url_for('listar_solicitacoes'))


# ==========================
# RELATÓRIO ESTATÍSTICO (RF14) - somente ADMIN
# ==========================

@app.route('/relatorio')
@admin_required
def relatorio():
    livros_por_categoria = ControllerLivro.contagemPorCategoria()
    emprestimos_ativos = ControllerEmprestimo.listarEmprestimosAtivos()
    usuarios_atrasados = ControllerEmprestimo.usuariosComAtraso()

    return render_template(
        'relatorio.html',
        livros_por_categoria=livros_por_categoria,
        total_emprestimos_ativos=len(emprestimos_ativos),
        usuarios_atrasados=usuarios_atrasados
    )
