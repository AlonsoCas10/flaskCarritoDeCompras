from flask import Flask, render_template, redirect, url_for, session
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'  # Cambia en producción

# Simulación de base de datos (NO usar en producción)
USUARIOS = {}

# Formulario de inicio de sesión
class LoginForm(FlaskForm):
    username = StringField('Nombre de usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember = BooleanField('Recuérdame')
    submit = SubmitField('Iniciar sesión')

# Formulario de registro
class RegisterForm(FlaskForm):
    username = StringField('Nombre de usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired(), EqualTo('confirm', message='Las contraseñas deben coincidir')])
    confirm = PasswordField('Confirmar contraseña')
    submit = SubmitField('Registrarse')

@app.route('/')
def index():
    return render_template('index.html', titulo='Inicio')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        if username in USUARIOS:
            error = 'El nombre de usuario ya está registrado'
            return render_template('register.html', form=form, error=error)
        
        hashed_password = generate_password_hash(password)
        USUARIOS[username] = hashed_password
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        hashed_password = USUARIOS.get(username)
        if hashed_password and check_password_hash(hashed_password, password):
            session['username'] = username  # Simula login
            return redirect(url_for('protegido'))
        else:
            error = 'Nombre de usuario o contraseña incorrectos'
            return render_template('login.html', form=form, error=error)
    
    return render_template('login.html', form=form)

@app.route('/protegido')
def protegido():
    if 'username' not in session:
        return redirect(url_for('login'))
    return f"<h1>¡Bienvenido {session['username']}! Esta es una página protegida.</h1>"

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/usuarios')
def usuarios():
    return render_template('usuarios.html', usuarios=USUARIOS.keys())


if __name__ == '__main__':
    app.run(debug=True, port=5000)

