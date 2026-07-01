from app.models import Solicitacao
from app import db


class ControllerSolicitacao:

    @staticmethod
    def listarSolicitacoes():
        return Solicitacao.query.order_by(Solicitacao.data_solicitacao.desc()).all()

    @staticmethod
    def listarPendentes():
        return Solicitacao.query.filter_by(status='PENDENTE').order_by(
            Solicitacao.data_solicitacao.desc()
        ).all()

    @staticmethod
    def listarPorProfessor(professor_id):
        return Solicitacao.query.filter_by(
            professor_id=professor_id
        ).order_by(Solicitacao.data_solicitacao.desc()).all()

    @staticmethod
    def getById(id):
        return Solicitacao.query.get(id)

    @staticmethod
    def salvarSolicitacao(form, professor_id):
        """RF13: professor sugere a aquisição de um novo livro."""

        solicitacao = Solicitacao(
            titulo_livro=form.titulo_livro.data,
            autor=form.autor.data,
            observacao=form.observacao.data,
            professor_id=professor_id
        )

        db.session.add(solicitacao)
        db.session.commit()

        return solicitacao

    @staticmethod
    def aprovarSolicitacao(id):

        solicitacao = Solicitacao.query.get(id)

        if not solicitacao:
            return None

        solicitacao.status = 'APROVADA'

        db.session.commit()

        return solicitacao

    @staticmethod
    def rejeitarSolicitacao(id):

        solicitacao = Solicitacao.query.get(id)

        if not solicitacao:
            return None

        solicitacao.status = 'REJEITADA'

        db.session.commit()

        return solicitacao
