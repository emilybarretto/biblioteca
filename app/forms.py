from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    IntegerField,
    SelectField,
    TextAreaField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length,
    Email,
    NumberRange,
    Optional
)


# ==========================
# LOGIN
# ==========================

class LoginForm(FlaskForm):

    email = StringField(
        'Email',
        validators=[DataRequired(), Email()]
    )

    senha = PasswordField(
        'Senha',
        validators=[DataRequired()]
    )

    submit = SubmitField('Entrar')


# ==========================
# USUÁRIO (RF01 / RF03 - somente o Administrador cadastra)
# ==========================

class UsuarioForm(FlaskForm):

    nome = StringField(
        'Nome',
        validators=[DataRequired(), Length(max=50)]
    )

    email = StringField(
        'Email',
        validators=[DataRequired(), Email(), Length(max=50)]
    )

    senha = PasswordField(
        'Senha',
        validators=[DataRequired(), Length(min=6, message='A senha deve ter ao menos 6 caracteres.')]
    )

    perfil = SelectField(
        'Perfil',
        choices=[
            ('ALUNO', 'Aluno'),
            ('PROFESSOR', 'Professor'),
            ('ADMIN', 'Administrador')
        ]
    )

    submit = SubmitField('Salvar')


# ==========================
# LIVRO (RF04 / RF05)
# ==========================

class LivroForm(FlaskForm):

    isbn = StringField(
        'ISBN',
        validators=[DataRequired(), Length(max=20)]
    )

    titulo = StringField(
        'Título',
        validators=[DataRequired(), Length(max=100)]
    )

    autor = StringField(
        'Autor(es)',
        validators=[DataRequired(), Length(max=50)]
    )

    categoria = StringField(
        'Categoria/Gênero',
        validators=[DataRequired(), Length(max=50)]
    )

    editora = StringField(
        'Editora',
        validators=[DataRequired(), Length(max=50)]
    )

    ano = IntegerField(
        'Ano',
        validators=[Optional(), NumberRange(min=0, message='Ano inválido.')]
    )

    quantidade_total = IntegerField(
        'Quantidade de Exemplares',
        validators=[DataRequired(), NumberRange(min=0, message='A quantidade não pode ser negativa.')]
    )

    submit = SubmitField('Salvar')


# ==========================
# EMPRÉSTIMO (RF06 / RF07 / RF08 / RF09)
# ==========================

class EmprestimoForm(FlaskForm):

    usuario_id = SelectField(
        'Usuário (Aluno ou Professor)',
        coerce=int,
        validators=[DataRequired()]
    )

    livro_id = SelectField(
        'Livro',
        coerce=int,
        validators=[DataRequired()]
    )

    submit = SubmitField('Realizar Empréstimo')


# ==========================
# SOLICITAÇÃO DE AQUISIÇÃO (RF13)
# ==========================

class SolicitacaoForm(FlaskForm):

    titulo_livro = StringField(
        'Título do Livro',
        validators=[DataRequired(), Length(max=100)]
    )

    autor = StringField(
        'Autor',
        validators=[Optional(), Length(max=50)]
    )

    observacao = TextAreaField(
        'Observação',
        validators=[Optional()]
    )

    submit = SubmitField('Enviar Solicitação')
