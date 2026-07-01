from app.models import Usuario
from app import db, bcrypt
from flask_login import current_user


class ControllerUser:

    @staticmethod
    def isLoged():
        return current_user.is_authenticated

    @staticmethod
    def checkAdminPermission():

        if not current_user.is_authenticated:
            return False

        return current_user.perfil == 'ADMIN'

    @staticmethod
    def checkProfessorPermission():

        if not current_user.is_authenticated:
            return False

        return current_user.perfil == 'PROFESSOR'

    @staticmethod
    def checkAlunoPermission():

        if not current_user.is_authenticated:
            return False

        return current_user.perfil == 'ALUNO'

    @staticmethod
    def getUserById(id):
        return Usuario.query.get(id)

    @staticmethod
    def getAllUsers():
        return Usuario.query.order_by(Usuario.nome).all()

    @staticmethod
    def emailExiste(email, excluir_id=None):
        """RF05 (validação de dados) aplicada também ao cadastro de usuários."""

        query = Usuario.query.filter(
            Usuario.email == email
        )

        if excluir_id:
            query = query.filter(Usuario.id != excluir_id)

        return query.first() is not None

    @staticmethod
    def criarUsuario(nome, email, senha, perfil):
        """RF01 + RF03: apenas o admin cria usuários; senha sempre com hash."""

        usuario = Usuario(
            nome=nome,
            email=email,
            senha=bcrypt.generate_password_hash(senha).decode('utf-8'),
            perfil=perfil
        )

        db.session.add(usuario)
        db.session.commit()

        return usuario

    @staticmethod
    def excluirUsuario(id):

        usuario = Usuario.query.get(id)

        if not usuario:
            return None

        if usuario.emprestimos_ativos:
            return False

        db.session.delete(usuario)
        db.session.commit()

        return True
