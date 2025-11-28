from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from wtforms_sqlalchemy.fields import QuerySelectField
from .models import User, Maquina # Import User for validation and Maquina for MachineForm

class RegistrationForm(FlaskForm):
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    cargo = StringField('Cargo', validators=[DataRequired(), Length(min=2, max=50)])
    setor = StringField('Setor', validators=[DataRequired(), Length(min=2, max=50)])
    password = PasswordField('Senha', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmar Senha', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Cadastrar')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Login')

class UpdateUserForm(FlaskForm):
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    cargo = StringField('Cargo', validators=[DataRequired(), Length(min=2, max=50)])
    setor = StringField('Setor', validators=[DataRequired(), Length(min=2, max=50)])
    submit = SubmitField('Atualizar Perfil')

    def __init__(self, original_email, *args, **kwargs):
        super(UpdateUserForm, self).__init__(*args, **kwargs)
        self.original_email = original_email

    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Este email já está cadastrado. Por favor, escolha outro.')

class MachineForm(FlaskForm):
    nome = StringField('Nome da Máquina', validators=[DataRequired(), Length(min=2, max=100)])
    codigo = StringField('Código de Identificação', validators=[DataRequired(), Length(min=2, max=50)])
    setor = SelectField('Setor', choices=[('Plantio', 'Plantio'), ('Colheita', 'Colheita'), ('Irrigação', 'Irrigação')], validators=[DataRequired()])
    status = SelectField('Status', choices=[('Ativo', 'Ativo'), ('Manutenção', 'Manutenção'), ('Inativo', 'Inativo')], validators=[DataRequired()])
    responsavel = QuerySelectField('Usuário Responsável', query_factory=lambda: User.query.order_by(User.nome).all(), get_label='nome', allow_blank=True, blank_text='-- Selecione --')
    submit = SubmitField('Salvar Máquina')

    def validate_codigo(self, codigo):
        # This validation will be used when creating a new machine
        # When updating, we need to pass the current machine object to check
        machine = Maquina.query.filter_by(codigo=codigo.data).first()
        if machine:
            raise ValidationError('Já existe uma máquina com este código de identificação. Por favor, escolha outro.')

