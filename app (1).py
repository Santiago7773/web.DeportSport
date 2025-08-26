from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import os
from werkzeug.utils import secure_filename #NECESARIO PARA GUARDAR ARCHIVOS (IMG) DE MANERA SEGURA




app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')  # LE DA UN USO A LA CARPETA UPLOADS 
app.secret_key = 'your_secret_key'  #CLAVE SEGURA PARA EL USUARIO

# ----------------------------- CONEXIÓN A BASE DE DATOS -----------------------------

try:
    db = mysql.connector.connect(
        host="localhost",
        user="JOSEPH",  #tu usuario
        password="otravez,yo1002",  #tu contraseña
        database="user_auth"  
    )
    cursor = db.cursor()
except mysql.connector.Error as err:
    print(f"Error de conexión: {err}")
    exit()

# ----------------------------- RUTA INICIO -----------------------------

@app.route('/')
def index():
    cursor.execute("SELECT * FROM datos")
    datos = cursor.fetchall()
    return render_template('index.html', datos=datos)

# ----------------------------- REGISTRO -----------------------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        email = request.form['email']
        password = request.form['password']
        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO datos (nombre, apellido, email, password) VALUES (%s, %s, %s, %s)", 
                    (nombre, apellido, email, hashed_password))
        db.commit()
        return redirect(url_for('login'))
    return render_template('register.html')







# ----------------------------- REGISTRO ADMINISTRADOR -----------------------------

@app.route('/register_a', methods=['GET', 'POST'])
def register_a():
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        email = request.form['email']
        password = request.form['password']
        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO datos (nombre, apellido, email, password) VALUES (%s, %s, %s, %s)", 
                    (nombre, apellido, email, hashed_password))
        db.commit()
        return redirect(url_for('login'))
    return render_template('register_a.html')







# ----------------------------- METODO DE PAGO -----------------------------


@app.route('/pago') 
def pago():
    return render_template('pago.html')








# ----------------------------- LOGIN -----------------------------

@app.route('/login', methods=['GET','POST'])
def login():
    #Te redirige a la pagina que querias entrar directamente en vez de devolverse a inicio
    next_page = request.args.get('next')


    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        next_page = request.form.get('next') or request.args.get('next') #Importante para redirigirse directamente a la pagina


        cursor.execute("SELECT * FROM datos WHERE email = %s", (email,))
        user = cursor.fetchone()
        if user and check_password_hash(user[4], password):
            session['email'] = email
            return redirect(next_page or url_for('index'))
        else:
            return "Credenciales incorrectas. Inténtalo de nuevo."
    return render_template('login.html', next=next_page)

# ----------------------------- LOGOUT -----------------------------

@app.route('/logout')
def logout():
    session.pop('email', None)
    return redirect(url_for('index'))

# ----------------------------- USERS -----------------------------

@app.route('/users')
def users():
    if 'email' in session:
        cursor.execute("SELECT * FROM datos")
        datos = cursor.fetchall()
        return render_template('users.html', datos=datos)
    else:
        return redirect(url_for('login', next=request.path))


# ----------------------------- ACTUALIZAR USUARIO -----------------------------

@app.route('/update_user/<int:user_id>', methods=['GET', 'POST'])
def update_user(user_id):
    if 'email' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        if password:
            hashed_password = generate_password_hash(password)
            cursor.execute("UPDATE datos SET email=%s, password=%s WHERE id=%s", (email, hashed_password, user_id))
        else:
            cursor.execute("UPDATE datos SET email=%s WHERE id=%s", (email, user_id))
        db.commit()
        return redirect(url_for('users'))
    else:
        cursor.execute("SELECT * FROM datos WHERE id=%s", (user_id,))
        user = cursor.fetchone()
        if user:
            return render_template('update_user.html', user=user)
        else:
            return "Usuario no encontrado", 404

# ----------------------------- ELIMINAR USUARIO -----------------------------

@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    if 'email' in session:
        cursor.execute("DELETE FROM datos WHERE id=%s", (user_id,))
        db.commit()
        return redirect(url_for('users'))
    else:
        return redirect(url_for('login'))



# ----------------------------- LLEVAR A METODO DE PAGO -----------------------------






















# ----------------------------- LLEVAR A CARRITO DE COMPRAS -----------------------------














# ----------------------------- PROTECCIÓN -----------------------------

@app.route('/protect')
def protect():
    if 'email' in session:
        return render_template('protect.html')
    else:
        return redirect(url_for('login', next=request.path))
    






# ----------------------------- MENSAJES -----------------------------

@app.route('/mensajes')
def mensajes():
    if 'email' in session:
        cursor.execute("SELECT * FROM Mensajes")
        mensajes = cursor.fetchall()
        return render_template('mensajes.html', mensajes=mensajes)
    else:
        return redirect(url_for('login', next=request.path))




#---------------------------- ENVIAR MENSAJES ---------------------------------------------------------------------------------



@app.route('/enviar_mensaje', methods=['POST'])
def enviar_mensaje():
    # Verificar si el usuario está logueado
    if 'email' not in session:
        return redirect(url_for('login'))  # Si no está logueado, redirigir al login

    # Obtener el correo del usuario desde la sesión
    correo = session['email']
    asunto = request.form['asunto']
    descripcion = request.form['descripcion']

    # Verificar si el usuario ya ha enviado un mensaje
    cursor.execute("SELECT * FROM Mensajes WHERE email = %s", (correo,))
    mensaje_existente = cursor.fetchone()

    if mensaje_existente:
        # Si ya hay un mensaje de ese correo, no permitir enviar otro
        return "Ya has enviado un mensaje previamente. No puedes enviar más."

    # Si no existe un mensaje, insertar el nuevo mensaje
    cursor.execute("""
        INSERT INTO Mensajes (email, asunto, descripcion)
        VALUES (%s, %s, %s)
    """, (correo, asunto, descripcion))
    db.commit()

    # Redirigir a la página de inicio con un mensaje de éxito
    return redirect(url_for('index', success_message="Tu mensaje ha sido enviado exitosamente."))


# ----------------------------- SEGURIDAD -----------------------------


@app.route('/security')
def security():
    if 'email' in session:
        return render_template('security.html')
    else:
        return redirect(url_for('login', next=request.path))

# ----------------------------- SENA -----------------------------

@app.route('/sena') 
def sena():
    if 'email' in session:
        return render_template('sena.html')
    else:
        return redirect(url_for('login', next=request.path))
    





#-----------------------------  APARTADO PARA CLIENTES, NO NECESITA CONTRASEÑA PARA VER ---------------------------------------------------



# ----------------------------- AGREGAR PRODUCTOS -----------------------------

@app.route('/agregar_productos', methods=['GET', 'POST'])
def agregar_productos():
    if request.method == 'POST':
        referencia = request.form.get('referencia')
        nombre_producto = request.form.get('nombre_producto')
        descripcion = request.form.get('descripcion')
        precio = request.form.get('precio')
        imagen = request.files.get('imagen')

        nombre_imagen = None
        if imagen and imagen.filename != '':
            nombre_imagen = secure_filename(imagen.filename)
            imagen.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_imagen))

        cursor = db.cursor()
        consulta = """
            INSERT INTO productos (referencia, nombre_producto, imagen, descripcion, precio)
            VALUES (%s, %s, %s, %s, %s)
        """
        valores = (referencia, nombre_producto, nombre_imagen, descripcion, precio)
        cursor.execute(consulta, valores)
        db.commit()
        cursor.close()

        return redirect(url_for('productos'))  # Ajusta esta ruta según tu aplicación

    # Si es GET, renderiza el formulario
    return render_template('agregar_producto.html')



# ----------------------------- AGREGAR PRODUCTOS EDITAR -----------------------------

@app.route('/editar_producto/<int:producto_id>', methods=['GET', 'POST'])
def editar_producto(producto_id):
    if request.method == 'POST':
        referencia = request.form['referencia']
        nombre_producto = request.form['nombre_producto']
        descripcion = request.form['descripcion']
        precio = request.form['precio']
        nueva_imagen = request.files.get('imagen')

        # Obtener imagen actual si no se sube una nueva
        cursor.execute("SELECT imagen FROM productos WHERE id = %s", (producto_id,))
        imagen_actual = cursor.fetchone()[0]

        if nueva_imagen and nueva_imagen.filename != '':
            nombre_imagen = secure_filename(nueva_imagen.filename)
            nueva_imagen.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_imagen))
        else:
            nombre_imagen = imagen_actual

        # Actualizar producto con precio e imagen
        query = """
            UPDATE productos
            SET referencia = %s,
                nombre_producto = %s,
                imagen = %s,
                descripcion = %s,
                precio = %s
            WHERE id = %s
        """
        valores = (referencia, nombre_producto, nombre_imagen, descripcion, precio, producto_id)
        cursor.execute(query, valores)  
        db.commit()
        return redirect(url_for('productos'))

    # GET: mostrar formulario con datos actuales
    cursor.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
    producto = cursor.fetchone()
    return render_template('editar_producto.html', producto=producto)






# ----------------------------- AGREGAR PRODUCTOS ELIMIAR -----------------------------



@app.route('/delete_producto/<int:producto_id>')
def delete_producto(producto_id):
    cursor.execute("DELETE FROM productos WHERE id = %s", (producto_id,))
    db.commit()
    return redirect(url_for('productos'))






# ----------------------------- PRODUCTOS -----------------------------

@app.route('/productos')
def productos():
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()   
    return render_template('productos.html', productos=productos)




# ----------------------------- FORMULARIO -----------------------------

@app.route('/formulario')
def formulario():
    return render_template('formulario.html')






# ----------------------------- INICIAR APP -----------------------------

if __name__ == '__main__':
    app.run(debug=True)
