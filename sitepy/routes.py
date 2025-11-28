from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from .forms import LoginForm, RegistrationForm, UpdateUserForm, MachineForm # Added UpdateUserForm, MachineForm
from .models import User, Maquina
from .extensions import db

main = Blueprint('main', __name__)

@main.route('/')
@main.route('/home')
def home():
    return render_template('home.html')

@main.route('/sobre')
def sobre():
    return render_template('sobre.html', title='Sobre')

@main.route('/contato')
def contato():
    return render_template('contato.html', title='Contato')

@main.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(nome=form.nome.data, email=form.email.data, cargo=form.cargo.data, setor=form.setor.data, password=form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'Conta criada para {form.nome.data}! Você já pode fazer login.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html', title='Cadastro', form=form)

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.verify_password(form.password.data):
            login_user(user)
            flash('Login bem-sucedido!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            flash('Login sem sucesso. Por favor, verifique o email e a senha.', 'danger')
    return render_template('login.html', title='Login', form=form)

@main.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('main.home'))

# Machine Management Routes
@main.route('/machines')
@login_required
def list_machines():
    machines = Maquina.query.all()
    return render_template('machines.html', title='Máquinas Agrícolas', machines=machines)

@main.route('/machine/new', methods=['GET', 'POST'])
@login_required
def new_machine():
    form = MachineForm()
    if form.validate_on_submit():
        machine = Maquina(
            nome=form.nome.data,
            codigo=form.codigo.data,
            setor=form.setor.data,
            status=form.status.data,
            responsavel=form.responsavel.data # Assuming responsavel.data returns a User object
        )
        db.session.add(machine)
        db.session.commit()
        flash('Máquina adicionada com sucesso!', 'success')
        return redirect(url_for('main.list_machines'))
    elif request.method == 'POST':
        # If validation fails, ensure form errors are displayed
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Erro no campo {getattr(form, field).label.text}: {error}", 'danger')
    return render_template('create_machine.html', title='Nova Máquina', form=form)

@main.route('/machine/<int:machine_id>/update', methods=['GET', 'POST'])
@login_required
def update_machine(machine_id):
    machine = Maquina.query.get_or_404(machine_id)
    form = MachineForm(obj=machine) # Populate form with existing machine data

    # Custom validation for 'codigo' on update:
    # If the user changes the code, ensure it's not taken by another machine.
    # If the code remains the same, no validation is needed.
    if form.validate_on_submit():
        if form.codigo.data != machine.codigo:
            existing_machine = Maquina.query.filter_by(codigo=form.codigo.data).first()
            if existing_machine and existing_machine.id != machine.id:
                form.codigo.errors.append('Já existe uma máquina com este código de identificação. Por favor, escolha outro.')
                return render_template('create_machine.html', title='Atualizar Máquina', form=form, machine=machine) # Re-render with error

        machine.nome = form.nome.data
        machine.codigo = form.codigo.data
        machine.setor = form.setor.data
        machine.status = form.status.data
        machine.responsavel = form.responsavel.data
        db.session.commit()
        flash('Máquina atualizada com sucesso!', 'success')
        return redirect(url_for('main.list_machines'))
    elif request.method == 'GET':
        # Populate QuerySelectField correctly for GET request
        if machine.responsavel:
            form.responsavel.data = machine.responsavel
    return render_template('create_machine.html', title='Atualizar Máquina', form=form, machine=machine)


@main.route('/machine/<int:machine_id>/delete', methods=['POST'])
@login_required
def delete_machine(machine_id):
    machine = Maquina.query.get_or_404(machine_id)
    db.session.delete(machine)
    db.session.commit()
    flash('Máquina excluída com sucesso!', 'success')
    return redirect(url_for('main.list_machines'))

# User Management Routes
@main.route('/account', methods=['GET', 'POST'])
@login_required
def account():
    form = UpdateUserForm(current_user.email) # Pass original email for validation
    if form.validate_on_submit():
        current_user.nome = form.nome.data
        current_user.email = form.email.data
        current_user.cargo = form.cargo.data
        current_user.setor = form.setor.data
        db.session.commit()
        flash('Seu perfil foi atualizado com sucesso!', 'success')
        return redirect(url_for('main.account'))
    elif request.method == 'GET':
        form.nome.data = current_user.nome
        form.email.data = current_user.email
        form.cargo.data = current_user.cargo
        form.setor.data = current_user.setor
    return render_template('account.html', title='Minha Conta', form=form)

@main.route('/users')
@login_required
def list_users():
    # Only allow 'Administrador' to view user list
    if current_user.cargo != 'Administrador':
        flash('Você não tem permissão para acessar esta página.', 'danger')
        return redirect(url_for('main.home'))
    users = User.query.order_by(User.nome).all()
    return render_template('users.html', title='Gerenciar Usuários', users=users)

@main.route('/user/<int:user_id>/update', methods=['GET', 'POST'])
@login_required
def update_user(user_id):
    # Only allow 'Administrador' to update other users
    if current_user.cargo != 'Administrador':
        flash('Você não tem permissão para acessar esta página.', 'danger')
        return redirect(url_for('main.home'))

    user = User.query.get_or_404(user_id)
    form = UpdateUserForm(user.email, obj=user) # Pass original email for validation and populate form
    if form.validate_on_submit():
        user.nome = form.nome.data
        user.email = form.email.data
        user.cargo = form.cargo.data
        user.setor = form.setor.data
        db.session.commit()
        flash(f'O perfil de {user.nome} foi atualizado com sucesso!', 'success')
        return redirect(url_for('main.list_users'))
    elif request.method == 'GET':
        form.nome.data = user.nome
        form.email.data = user.email
        form.cargo.data = user.cargo
        form.setor.data = user.setor
    return render_template('update_user.html', title=f'Atualizar Usuário: {user.nome}', form=form, user=user)

@main.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    # Only allow 'Administrador' to delete users
    if current_user.cargo != 'Administrador':
        flash('Você não tem permissão para realizar esta ação.', 'danger')
        return redirect(url_for('main.home'))
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Você não pode excluir sua própria conta!', 'danger')
        return redirect(url_for('main.list_users'))
    db.session.delete(user)
    db.session.commit()
    flash(f'O usuário {user.nome} foi excluído com sucesso!', 'success')
    return redirect(url_for('main.list_users'))
