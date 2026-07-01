from app.models import (
    Usuario,
    Livro,
    Emprestimo,
    PRAZOS_DEVOLUCAO,
    LIMITE_EMPRESTIMOS
)

from app import db

from datetime import (
    date,
    timedelta
)


class ControllerEmprestimo:

    @staticmethod
    def calcularPrazo(usuario):
        """RF07: prazo de devolução automático de acordo com o perfil."""

        dias = PRAZOS_DEVOLUCAO.get(usuario.perfil, 7)
        return date.today() + timedelta(days=dias)

    @staticmethod
    def verificarLimite(usuario):
        """RF08: bloqueia novo empréstimo se o limite do perfil foi atingido."""

        emprestimos = Emprestimo.query.filter(
            Emprestimo.usuario_id == usuario.id,
            Emprestimo.status.in_(['ATIVO', 'ATRASADO'])
        ).count()

        limite = LIMITE_EMPRESTIMOS.get(usuario.perfil)

        if limite is None:
            return True

        return emprestimos < limite

    @staticmethod
    def limiteDoPerfil(usuario):
        return LIMITE_EMPRESTIMOS.get(usuario.perfil, 0)

    @staticmethod
    def verificarDisponibilidade(livro):
        """RF09: valida se há exemplares disponíveis."""

        return livro.quantidade_disponivel > 0

    @staticmethod
    def registrarEmprestimo(usuario, livro):
        """
        RF06/07/08/09: cria o empréstimo, calcula o prazo automaticamente,
        valida limite por perfil e movimenta o estoque.
        Retorna (emprestimo, None) em caso de sucesso ou (None, mensagem) em caso de erro.
        """

        if usuario.perfil == 'ADMIN':
            return None, 'Administradores não realizam empréstimos.'

        if not ControllerEmprestimo.verificarLimite(usuario):
            limite = ControllerEmprestimo.limiteDoPerfil(usuario)
            return None, f'{usuario.nome} já atingiu o limite de {limite} livro(s) emprestado(s).'

        if not ControllerEmprestimo.verificarDisponibilidade(livro):
            return None, f'Não há exemplares disponíveis de "{livro.titulo}".'

        emprestimo = Emprestimo(
            data_emprestimo=date.today(),
            data_prevista=ControllerEmprestimo.calcularPrazo(usuario),
            status='ATIVO',
            usuario_id=usuario.id,
            livro_id=livro.id
        )

        livro.quantidade_disponivel -= 1

        db.session.add(emprestimo)
        db.session.commit()

        return emprestimo, None

    @staticmethod
    def registrarDevolucao(emprestimo):
        """RF09: ao devolver, o exemplar volta para o estoque."""

        if emprestimo.status == 'DEVOLVIDO':
            return False

        emprestimo.status = 'DEVOLVIDO'
        emprestimo.data_devolucao = date.today()

        emprestimo.livro.quantidade_disponivel += 1

        db.session.commit()

        return True

    @staticmethod
    def atualizarAtrasados():
        """Marca como ATRASADO os empréstimos ativos cuja data prevista passou."""

        pendentes = Emprestimo.query.filter_by(status='ATIVO').all()

        alterados = False

        for emprestimo in pendentes:
            if date.today() > emprestimo.data_prevista:
                emprestimo.status = 'ATRASADO'
                alterados = True

        if alterados:
            db.session.commit()

    @staticmethod
    def listarEmprestimosAtivos():

        ControllerEmprestimo.atualizarAtrasados()

        return Emprestimo.query.filter(
            Emprestimo.status.in_(['ATIVO', 'ATRASADO'])
        ).order_by(Emprestimo.data_prevista).all()

    @staticmethod
    def listarHistorico():
        return Emprestimo.query.order_by(Emprestimo.data_emprestimo.desc()).all()

    @staticmethod
    def listarPorUsuario(usuario_id):
        ControllerEmprestimo.atualizarAtrasados()

        return Emprestimo.query.filter_by(
            usuario_id=usuario_id
        ).order_by(Emprestimo.data_emprestimo.desc()).all()

    @staticmethod
    def getEmprestimoById(id):
        return Emprestimo.query.get(id)

    @staticmethod
    def usuariosComAtraso():
        """RF14: lista rápida de usuários com livros em atraso."""

        ControllerEmprestimo.atualizarAtrasados()

        return Emprestimo.query.filter_by(status='ATRASADO').order_by(
            Emprestimo.data_prevista
        ).all()
