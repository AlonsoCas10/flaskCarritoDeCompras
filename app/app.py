from flask import Flask, render_template, redirect, url_for, session, flash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash

from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'  # Ya lo tienes

csrf = CSRFProtect(app)  # Esta línea activa la protección CSRF


app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'  # Cambia en producción


# Simulación de base de datos (NO usar en producción)
USUARIOS = {}

# Diccionario global con los productos disponibles
PRODUCTOS = {
    '1': {
        'nombre': 'La Bestia Burguer Clásica',
        'precio': 30,
        'descripcion': 'Disfruta de nuestra suculenta Hamburguesa Clásica, elaborada con una jugosa carne de res a la parrilla, acompañada de frescos ingredientes que realzan su sabor. Servida en un pan artesanal ligeramente tostado, esta hamburguesa es una explosión de texturas y sabores que te encantará. Viene acompañada de una porción generosa de papas rústicas crujientes, sazonadas a la perfección, y un toque de sal marina para complementar tu experiencia.',
        'ingredientes': ['Carne de res a la parrilla',
            'Pan artesanal tostado',
            'Lechuga fresca',
            'Rodajas de tomate',
            'Aros de cebolla morada',
            'Pepinos encurtidos (pickles)',
            'Salsa mayonesa',
            'Hilos crujientes (posiblemente de cebolla o brotes)',
            'Papas rústicas con sal marina'],
        'acompañamiento': 'Aconpañado con nuestra tradicional gaseosa inca cola(1 litro))',
        'imagen': 'https://resizer.glanacion.com/resizer/v2/gentileza-RGDDRKNE2ZHJNB2M2DK5JKL5EI.jpg?auth=d7d321d78fbdd6400132aaa2839faea749c0c09ffda36ee52718f2642ee2117d&width=1280&height=854&quality=70&smart=true'
    },
    '2': {
        'nombre': 'El Deleite Pepperoni Supremo',
        'precio': 50,
        'descripcion': 'Disfruta de nuestra Pizza Clásica Pepperoni con Extra Queso, donde cada bocado es una explosión de sabor. Elaborada con una base de masa fresca y crujiente, cubierta con nuestra tradicional salsa de tomate, una generosa capa doble de mozzarella derretida y abundantes rodajas de pepperoni picante que se hornean a la perfección. La imagen muestra el irresistible "queso elástico" que te hará la boca agua. Ideal para compartir y el deleite de todos los amantes de la pizza.',
        'ingredientes': ['Carne de res a la parrilla',
                    'Pan artesanal tostado',
                    'Lechuga fresca',
                    'Rodajas de tomate',
                    'Aros de cebolla morada',
                    'Pepinos encurtidos (pickles)',
                    'Salsa mayonesa',
                    'Hilos crujientes (posiblemente de cebolla o brotes)'
                ],
        'acompañamiento': 'Aconpañado con nuestra tradicional gaseosa inca cola(1 litro)',
        'imagen': 'https://peruretail.sfo3.cdn.digitaloceanspaces.com/wp-content/uploads/pizza-3.jpg'

    },
    '3': {
        'nombre': 'La Fiesta del Taco: Pollo al Pastor',
        'precio': 35,
        'descripcion': 'Sumérgete en el auténtico sabor de México con nuestros Tacos de Pollo al Pastor. Cada taco presenta una tierna tortilla de maíz, rellena de jugosos trozos de pollo marinado y cocinado al estilo pastor, complementado con una cremosa salsa de aguacate (guacamole) y un fresco pico de gallo casero con tomate y cilantro. Servidos con gajos de limón para un toque cítrico que realza cada bocado.',
        'ingredientes': ['Tortilla de maíz', 'Pollo al pastor', 'Guacamote','Cebolla', 'Cilantro','Limon'],
        'acompañamiento': 'Aconpañado con nuestra tradicional gaseosa inca cola(1 litro)',
        'imagen': 'https://avanti.com.uy/cdn/shop/articles/20220426220610-tacos_1024x.png?v=1651010920'
    },
    '4': {
        'nombre': 'Explosion verde',
        'precio': 25,
        'descripcion': 'Ensalada fresca con pollo a la parrilla, crutones y aderezo César.',
        'ingredientes': ['Lechuga romana', 'Pollo a la parrilla', 'Rabano', 'Tomate cherry', 'Pimiento', 'Aderezo César'],
        'acompañamiento': 'Aconpañado con nuestra tradicional chicha morada(1 litro)',
        'imagen': 'https://comedera.com/wp-content/uploads/sites/9/2015/10/ensalada-de-pollo.jpg?w=4096'
    },
    '5': {
        'nombre': 'La joya del mar',
        'precio': 70,
        'descripcion': 'Embárcate en un viaje culinario con nuestro Festival Nikkei, una selección artesanal de las más frescas y exquisitas piezas de sushi. Esta tabla variada te ofrece la delicadeza de nigiris de salmón y atún, la cremosidad de nuestros rolls con aguacate y sésamo, la profundidad de sabor de los rolls de anguila con salsa teriyaki, y la sorpresa de otros makis especiales con frescos toppings. Cada bocado es una oda a la fusión japonesa-peruana, servido con wasabi, jengibre encurtido y palillos. Perfecto para compartir y disfrutar de la alta calidad del mar.',
        'ingredientes': ['Arroz para sushi', 'Pescado fresco(salmon,atun,anguila)', 'Alga nori', 'Aguacate', 'wasabi', 'Salsa de anguila', 'Salsa de soya','Pepino'],
        'acompañamiento': 'Aconpañado con nuestro fantastico sake(1 litro)',
        'imagen': 'https://www.kikkoman.es/fileadmin/user_upload/kikkoman.eu/Food-News/EU_make-your-own-sushi/sushi-kakkoii.jpeg'
    },
    '6': {
        'nombre': 'Pasta a la Castillo',
        'precio': 40,
        'descripcion': 'Déjate conquistar por nuestra Pasta a la Castillo, un plato con el sabor de la tradición y el toque especial de la casa. Tiernos penne cocidos al dente, abrazados por una rica y vibrante salsa pomodoro casera, elaborada con tomates frescos, hierbas aromáticas y un toque secreto que la hace inolvidable. Coronado con queso parmesano rallado y un fresco ramito de albahaca, cada bocado te transportará a los sabores más auténticos y reconfortantes de Italia. ¡La perfección en cada tenedor',
        'ingredientes': ['Pasta fettuccine', 'Salsa Alfredo', 'Queso parmesano', 'Albahaca fresca','Crema'],
        'acompañamiento': 'Aconpañado con nuestra tradicional gaseosa inca cola(1 litro)',
        'imagen': 'https://s.lightorangebean.com/media/20240914160809/Spicy-Penne-Pasta_-done.png'
    },
    '7': {
        'nombre': 'El secreto del chef: Pollo jugoso',
        'precio': 30,
        'descripcion': 'Este platillo es una oda a la simplicidad y el sabor. Presenta dos jugosas pechugas de pollo, perfectamente selladas y doradas, que prometen una textura tierna y un interior lleno de sabor. Las pechugas están elegantemente acompañadas de una rodaja de limón fresco y hojas de romero, sugiriendo un toque cítrico y aromático. A un lado, se aprecian tomates cherry frescos y vibrantes, añadiendo un contraste de color y una explosión de sabor. Todo esto se asienta sobre una cama de lechuga crujiente, que aporta frescura y ligereza al plato. El aderezo, visible en un pequeño cuenco, parece ser una vinagreta ligera con hierbas y especias, complementando a la perfección los sabores naturales del pollo y las verduras. Es un plato saludable, reconfortante y lleno de la sabiduría culinaria del chef.',
        'ingredientes': ['Pechuga de pollo', 'Aceite de oliva', 'Romero', 'Lechuga','Tomates chery','Naranje','Limón'],
        'acompañamiento': 'Aconpañado con nuestra tradicional gaseosa inca cola(1 litro)',
        'imagen': 'https://img.freepik.com/fotos-premium/pechuga-pollo-parrilla-ensalada-verduras-plato_1112-6640.jpg'
    },
    '8': {
        'nombre': 'Sopa energetica del inca',
        'precio': 20,
        'descripcion': 'La "Sopa Andina Primavera" es un vibrante y reconfortante caldo casero, una explosión de color y sabor que celebra la riqueza de la huerta peruana. Cada cucharada ofrece una armoniosa mezcla de verduras frescas, cortadas en trozos generosos: papas blancas y amarillas que aportan una textura suave, zanahorias dulces en rodajas, vainitas tiernas, pimiento rojo vibrante y tomates frescos, todo cocido a la perfección en un caldo ligero y aromático. El toque final de cebolla china picada añade una frescura herbácea y un ligero picor. Es un plato nutritivo, ideal para calentar el alma en cualquier momento, y una opción saludable para disfrutar de los sabores naturales de nuestra tierra.',
        'ingredientes': ['Aceite vegetal','Papas','Zanahorias','Vainitas','Choclo','Tomate', 'Crema', 'Albahaca', 'Cebolla', 'Ajo'],
        'acompañamiento': 'Aconpañado con nuestra tradicional chicha morada(1 litro)',
        'imagen': 'https://comedera.com/wp-content/uploads/sites/9/2013/05/sopa-de-verduras-1.jpg'
    },
    '9': {
        'nombre': 'Estofado de la abuela',
        'precio': 40,
        'descripcion': 'Este plato es un clásico reconfortante que evoca los sabores caseros y robustos de la cocina criolla. Consiste en un generoso filete de res, cocido a fuego lento hasta alcanzar una ternura excepcional, bañado en una salsa oscura y espesa, rica en sabor. La carne se acompaña de una variedad de vegetales guisados, que por lo que se ve en la imagen incluye vainitas (judías verdes) y quizás trozos de papa o camote, que absorben maravillosamente los jugos de la cocción. A un lado, se sirve un montículo de arroz blanco graneado, posiblemente con toques de pimiento rojo o zanahoria, perfecto para absorber la deliciosa salsa. El toque final lo aporta unas rodajas de palta (aguacate) fresca, que añade una cremosidad y frescura que equilibra la intensidad del guiso. Es un plato principal contundente, lleno de sabor y muy nutritivo.',
        'ingredientes': ['Filete de res', 'Sal','Arroz','Oregano','Vino','Pimienta'],
        'acompañamiento': 'Aconpañado con nuestra tradicional gaseosa inca cola(1 litro)',
        'imagen': 'https://i.ytimg.com/vi/FcM0U_dm44A/hq720.jpg?sqp=-oaymwEhCK4FEIIDSFryq4qpAxMIARUAAAAAGAElAADIQj0AgKJD&rs=AOn4CLD1E-6td7QKk90EvVaTTvYPfYZYNA'
    },
    '10': {
        'nombre': 'Oro Blanco con Dama Chocolate ',
        'precio': 15,
        'descripcion': 'El Oro Blanco con Dama Chocolate es un postre clásico que evoca la dulzura y el placer puro. Consiste en generosas bolas de cremoso helado de vainilla, de un color suave y apetitoso, que prometen una textura delicada y un sabor profundo. Este helado es generosamente bañado con un sirope de chocolate oscuro y brillante, que se desliza y se asienta entre las bolas, creando un contraste visual y de sabor irresistible. Para completar esta experiencia, dos crujientes barquillas de galleta, con sus distintivas rayas, se alzan majestuosamente, añadiendo un toque de textura y un ligero sabor a galleta que complementa a la perfección la suavidad del helado y la intensidad del chocolate. Es un postre sencillo pero decadente, ideal para satisfacer cualquier antojo dulce.',
        'ingredientes': ['Leche', 'Azúcar', 'Vainilla', 'Crema','Barquilla','Cocoa en polvo sin azucar'],
        'acompañamiento': 'Aconpañado con nuestra tradicional te negro de hierbas(1 litro)',
        'imagen': 'https://img.freepik.com/fotos-premium/bolas-helado-vainilla-obleas_58830-1372.jpg'
    }
}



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
    print(f"Usuario en sesión: {session['username']}")
    return render_template('protegido.html', username=session['username'])


@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))


@app.route('/usuarios')
def usuarios():
    return render_template('usuarios.html', usuarios=USUARIOS.keys())

@app.route('/descripcion')
def descripcion():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('descripcion.html')



@app.route('/agregar_al_carrito/<producto_id>')
def agregar_al_carrito(producto_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    if producto_id in PRODUCTOS:
        carrito = session.get('carrito', [])
        carrito.append(producto_id)  # Guardamos solo el id
        session['carrito'] = carrito
        flash(f'{PRODUCTOS[producto_id]["nombre"]} añadido al carrito', 'success')
    else:
        flash('Producto no encontrado', 'danger')

    return redirect(url_for('ver_carrito'))


@app.route('/ver_carrito')
def ver_carrito():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    carrito_ids = session.get('carrito', [])
    carrito = [PRODUCTOS[id] for id in carrito_ids if id in PRODUCTOS]
    total = sum(item['precio'] for item in carrito)
    return render_template('carrito.html', carrito=carrito, total=total)

@app.route('/productos')
def productos():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('productos.html', productos=PRODUCTOS)

@app.route('/producto/<producto_id>')
def detalle_producto(producto_id):
    producto = PRODUCTOS.get(producto_id)
    if producto:
        return render_template('detalle_producto.html', producto=producto, producto_id=producto_id)
    else:
        return "Producto no encontrado", 404

@app.route('/generar_pago', methods=['POST'])
def generar_pago():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    carrito = session.get('carrito', [])
    if not carrito:
        flash('Tu carrito está vacío, no se puede generar el pago.', 'warning')
        return redirect(url_for('ver_carrito'))
    
    total = sum(item['precio'] for item in carrito)
    
    # Aquí iría la lógica real de pago o integración con pasarela de pago.
    # Por ahora, solo simulamos con un mensaje.
    
    # Limpiamos el carrito tras el pago
    session['carrito'] = []
    
    flash(f'Pago generado exitosamente. Total a pagar: S/ {total}', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)


