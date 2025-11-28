from datetime import datetime
from flask_login import UserMixin
from .extensions import db, bcrypt, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    cargo = db.Column(db.String(50), nullable=False)
    setor = db.Column(db.String(50), nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    maquinas = db.relationship('Maquina', backref='responsavel', lazy=True)

    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')

    @password.setter
    def password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def verify_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"User('{self.nome}', '{self.email}')"

class Maquina(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    setor = db.Column(db.String(50), nullable=False) # Plantio, Colheita, Irrigação
    status = db.Column(db.String(20), nullable=False, default='ativo') # Ativo, Manutenção, Inativo
    data_aquisicao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)

    def __repr__(self):
        return f"Maquina('{self.nome}', '{self.codigo}')"