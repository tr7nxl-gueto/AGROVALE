from flask import Flask
import os
from .extensions import db, bcrypt, login_manager
from .routes import main
from .models import User # Precisa ser importado para o init-db funcionar

def create_app():
    """Cria e configura uma instância do aplicativo Flask."""
    app = Flask(__name__, instance_relative_config=True)

    # Garante que a pasta da instância exista
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass
    
    # Carrega a configuração
    app.config['SECRET_KEY'] = 'uma-chave-secreta-muito-segura-troque-isso'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{app.instance_path}/site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializa as extensões
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    # Configurações do Flask-Login
    login_manager.login_view = 'main.login'
    login_manager.login_message_category = 'info'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'

    # Registra o Blueprint
    app.register_blueprint(main)

    # Comando para inicializar o banco de dados
    @app.cli.command("init-db")
    def init_db_command():
        """Limpa os dados existentes e cria novas tabelas."""
        with app.app_context():
            db.create_all()
            print("Banco de dados inicializado.")

    return app