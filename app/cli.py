"""Comandos de linha de comando do Flask (flask <comando>)."""

import click

from app import app, db, bcrypt
from app.models import Usuario


@app.cli.command('criar-admin')
@click.option('--nome', prompt='Nome do administrador', default='Administrador')
@click.option('--email', prompt='Email do administrador')
@click.option('--senha', prompt='Senha', hide_input=True, confirmation_prompt=True)
def criar_admin(nome, email, senha):
    """Cria o primeiro usuário Administrador do sistema (bootstrap).

    Uso:
        flask criar-admin
    """

    if Usuario.query.filter_by(email=email).first():
        click.echo(f'Já existe um usuário cadastrado com o email "{email}".')
        return

    admin = Usuario(
        nome=nome,
        email=email,
        senha=bcrypt.generate_password_hash(senha).decode('utf-8'),
        perfil='ADMIN'
    )

    db.session.add(admin)
    db.session.commit()

    click.echo(f'Administrador "{nome}" criado com sucesso!')
