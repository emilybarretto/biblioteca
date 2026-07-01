import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from typing import Final

# Valores padrão (uso local com MySQL). Podem ser sobrescritos por variáveis
# de ambiente, o que facilita testes automatizados e deploy em outros ambientes
# sem alterar o código-fonte.
DB_CONNECTION: Final[str] = os.environ.get('DB_CONNECTION', 'mysql+pymysql')
DB_USER:       Final[str] = os.environ.get('DB_USER', 'root')
DB_PASSWORD:   Final[str] = os.environ.get('DB_PASSWORD', '')
DB_HOST:       Final[str] = os.environ.get('DB_HOST', 'localhost')
DB_PORT:       Final[str] = os.environ.get('DB_PORT', '3306')
DB_NAME:       Final[str] = os.environ.get('DB_NAME', 'biblioteca_senai')

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    f"{DB_CONNECTION}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'biblioteca-senai-secret-key')

db = SQLAlchemy(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)

login_manager.login_view = 'index'
login_manager.login_message = 'Por favor, faça login para acessar esta página.'
login_manager.login_message_category = 'warning'

bcrypt = Bcrypt(app)

from app.routes import *
from app import cli
