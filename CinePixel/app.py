from flask import Flask, render_template, url_for, request, redirect,session,flash,jsonify 
from datetime import datetime
from flask_mysqldb import MySQL
import config
from functools import wraps

app = Flask(__name__)

app.secret_key = "clave_super_secreta_cinepixel"

app.config["MYSQL_HOST"] = config.MYSQL_HOST
app.config["MYSQL_USER"] = config.MYSQL_USER
app.config["MYSQL_PASSWORD"] = config.MYSQL_PASSWORD
app.config["MYSQL_DB"] = config.MYSQL_DB
app.config["MYSQL_CURSORCLASS"] = config.MYSQL_CURSORCLASS
app.config["MYSQL_SSL_MODE"] = config.MYSQL_SSL_MODE

mysql = MySQL(app)
@app.route("/")
@app.route("/index")
def index():

    return render_template("index.html", titulo="PixelCinema")


def requiere_login(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "cliente_id" in session or "admin" in session:
            return f(*args, **kwargs)
        else:
            flash("Tenés que ingresar primero")
            return redirect(url_for("login"))
    return wrap

def requiere_admin(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "admin" in session:
            return f(*args, **kwargs)
        else:
            flash("Acceso solo para administradores")
            return redirect(url_for("login"))
    return wrap


@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":

        usuario = request.form["email"]
        contraseña = request.form["contraseña"]

        cur = mysql.connection.cursor()

        # ADMIN
        sql_admin = "SELECT * FROM administradores WHERE usuario=%s AND contraseña=%s"
        cur.execute(sql_admin,(usuario,contraseña))
        admin = cur.fetchone()

        if admin:
            session["admin"] = admin["usuario"]
            cur.close()
            return redirect("/cuenta_administrador")

        # CLIENTE
        sql_cliente = "SELECT * FROM clientes WHERE email=%s AND contraseña=%s"
        cur.execute(sql_cliente,(usuario,contraseña))
        cliente = cur.fetchone()

        cur.close()

        if cliente:
            session["cliente_id"] = cliente["id"]
            return redirect(f"/cuenta/{cliente['id']}")

        # SI FALLA TODO
        return render_template("login.html", error="Email o contraseña incorrectos")

    return render_template("login.html")



@app.route("/cartelera")
def cartelera():
    cur = mysql.connection.cursor()

    sql = "SELECT * FROM peliculas"
    cur.execute(sql)

    peliculas = cur.fetchall()

    cur.close()

    return render_template("cartelera.html", peliculas=peliculas)



@app.route("/ficha/<int:id>")
def ficha(id):

    cur = mysql.connection.cursor()

    # 1. Obtener los datos de la película
    sql_pelicula = "SELECT * FROM peliculas WHERE id = %s"
    cur.execute(sql_pelicula, (id,))
    pelicula = cur.fetchone()

    # 2. Obtener las funciones ordenadas por fecha y hora
    sql_funciones = "SELECT fecha, horario FROM funciones WHERE pelicula_id = %s ORDER BY fecha, horario"
    cur.execute(sql_funciones, (id,))
    funciones_raw = cur.fetchall()
    cur.close()

    # 3. Agrupar horarios por fecha y formatear el día en español
    funciones_agrupadas = {}
    
    # Diccionario para traducir días (opcional, pero queda mejor)
    dias_es = {
        "Monday": "LUNES", "Tuesday": "MARTES", "Wednesday": "MIÉRCOLES",
        "Thursday": "JUEVES", "Friday": "VIERNES", "Saturday": "SÁBADO", "Sunday": "DOMINGO"
    }
    meses_es = {
        1: "ENERO", 2: "FEBRERO", 3: "MARZO", 4: "ABRIL", 5: "MAYO", 6: "JUNIO",
        7: "JULIO", 8: "AGOSTO", 9: "SEPTIEMBRE", 10: "OCTUBRE", 11: "NOVIEMBRE", 12: "DICIEMBRE"
    }

    for f in funciones_raw:
        # Extraemos el objeto fecha
        fecha_obj = f['fecha']
        
        # Formateamos el nombre del día y la fecha: "DOMINGO 15 DE MARZO DE 2026"
        nombre_dia = dias_es[fecha_obj.strftime('%A')]
        nombre_mes = meses_es[fecha_obj.month]
        fecha_formateada = f"{nombre_dia} {fecha_obj.day} DE {nombre_mes} DE {fecha_obj.year}"
        
        if fecha_formateada not in funciones_agrupadas:
            funciones_agrupadas[fecha_formateada] = []
        
        # Guardamos el horario (formato HH:MM)
        funciones_agrupadas[fecha_formateada].append(str(f['horario'])[:5])

    return render_template("ficha.html", pelicula=pelicula, funciones=funciones_agrupadas)

@app.route("/crearcuenta", methods=["GET","POST"])
def crearcuenta():
    if request.method == "POST":

        email = request.form["email"]

        cur = mysql.connection.cursor()

        # verificar si ya existe
        cur.execute("SELECT * FROM clientes WHERE email=%s", (email,))
        existente = cur.fetchone()

        if existente:
            cur.close()
            return render_template("crearcuenta.html", error="El email ya está registrado")

        # si no existe, insertar
        contraseña = request.form["contraseña"]
        dni = request.form["dni"]
        telefono = request.form["telefono"]
        direccion = request.form["direccion"]
        ciudad = request.form["ciudad"]
        provincia = request.form["provincia"]
        codigo_postal = request.form["codigo_postal"]
        tarjeta = request.form["tarjeta"]

        sql = """
        INSERT INTO clientes 
        (email, contraseña, dni, telefono, direccion, ciudad, provincia, codigo_postal, tarjeta)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        cur.execute(sql,(email,contraseña,dni,telefono,direccion,ciudad,provincia,codigo_postal,tarjeta))

        mysql.connection.commit()
        cur.close()

        return redirect("/login")

    return render_template("crearcuenta.html")


@app.route("/cuenta/<int:id>")
@requiere_login
def cuenta(id):
    cur = mysql.connection.cursor()

    # Datos del cliente
    sql_cliente = "SELECT * FROM clientes WHERE id = %s"
    cur.execute(sql_cliente,(id,))
    cliente = cur.fetchone()

    # Última compra
    sql_compra = """
    SELECT peliculas.titulo, funciones.fecha, funciones.horario
    FROM boletos
    JOIN funciones ON boletos.funcion_id = funciones.id
    JOIN peliculas ON funciones.pelicula_id = peliculas.id
    WHERE boletos.cliente_id = %s
    ORDER BY boletos.fecha_compra DESC
    LIMIT 1
    """

    cur.execute(sql_compra,(id,))
    compra = cur.fetchone()

    cur.close()

    return render_template(
        "cuentacliente.html",
        cliente=cliente,
        compra=compra
    )
   
@app.route("/logout")
def logout():

    session.clear()  # elimina todos los datos de la sesión

    return redirect("/")


@app.route("/eliminar_pelicula/<int:id>")
@requiere_admin
def eliminar_pelicula(id):

    cur = mysql.connection.cursor()

    # eliminar funciones de esa pelicula
    sql_funciones = "DELETE FROM funciones WHERE pelicula_id = %s"
    cur.execute(sql_funciones,(id,))

    # eliminar la pelicula
    sql_pelicula = "DELETE FROM peliculas WHERE id = %s"
    cur.execute(sql_pelicula,(id,))

    mysql.connection.commit()
    cur.close()

    return redirect("/cuenta_administrador")

@app.route("/comprar/<int:pelicula_id>")
@requiere_login
def comprar(pelicula_id):
    cur = mysql.connection.cursor()

    # obtener pelicula
    sql_pelicula = "SELECT * FROM peliculas WHERE id=%s"
    cur.execute(sql_pelicula,(pelicula_id,))
    pelicula = cur.fetchone()

    # obtener funciones
    sql_funciones = "SELECT * FROM funciones WHERE pelicula_id=%s"
    cur.execute(sql_funciones,(pelicula_id,))
    funciones = cur.fetchall()

    cur.close()

    return render_template(
        "comprarboleto.html",
        pelicula=pelicula,
        funciones=funciones
    )


# Procesar la compra
@app.route("/comprar", methods=["POST"])
def finalizar_compra():

    if "cliente_id" not in session:

        session["datos_compra"] = request.form
        return redirect("/login")

    cliente_id = session["cliente_id"]

    funcion_id = request.form["funcion_id"]
    cantidad = request.form["cantidad"]

    cur = mysql.connection.cursor()

    sql = """
    INSERT INTO boletos (cliente_id, funcion_id, fecha_compra)
    VALUES (%s, %s, NOW())
    """

    for i in range(int(cantidad)):
        cur.execute(sql,(cliente_id,funcion_id))

    mysql.connection.commit()
    cur.close()

    return redirect(f"/cuenta/{cliente_id}")


@app.route("/cuenta_administrador")
@requiere_admin
def cuenta_administrador():

    cur = mysql.connection.cursor()

    sql = "SELECT * FROM peliculas"
    cur.execute(sql)

    peliculas = cur.fetchall()

    cur.close()

    return render_template(
        "cuenta_administrador.html",
        peliculas=peliculas
    )

@app.route("/agregar_pelicula", methods=["POST"])
@requiere_admin
def agregar_pelicula():
    titulo = request.form["titulo"]
    descripcion = request.form["descripcion"]
    formato = request.form["formato"]
    idioma = request.form["idioma"]
    genero = request.form["genero"]
    duracion = request.form["duracion"]

    poster = request.files["poster"]
    nombre_imagen = poster.filename
    poster.save("static/img/" + nombre_imagen)

    cur = mysql.connection.cursor()

    sql = """
    INSERT INTO peliculas
    (titulo, descripcion, poster, formato, idioma, genero, duracion)
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    """

    cur.execute(sql,(titulo,descripcion,nombre_imagen,formato,idioma,genero,duracion))

    mysql.connection.commit()
    cur.close()

    return redirect("/cuenta_administrador")

   

@app.route("/agregar_funcion", methods=["POST"])
@requiere_admin
def agregar_funcion():

    pelicula_id = request.form["pelicula_id"]
    fecha = request.form["fecha"]
    horario = request.form["horario"]

    cur = mysql.connection.cursor()

    sql_check = """
    SELECT * FROM funciones
    WHERE pelicula_id = %s AND fecha = %s AND horario = %s
    """
    cur.execute(sql_check, (pelicula_id, fecha, horario))
    existe = cur.fetchone()

    if existe:
        cur.close()
        return jsonify({"success": False, "error": "Ya existe una función en ese día y horario"})

    sql = """
    INSERT INTO funciones (pelicula_id, fecha, horario)
    VALUES (%s,%s,%s)
    """
    cur.execute(sql, (pelicula_id, fecha, horario))

    mysql.connection.commit()
    cur.close()

    return jsonify({"success": True})

@app.route("/editar_pelicula", methods=["POST"])
@requiere_admin
def editar_pelicula():

    id = request.form["pelicula_id"]
    titulo = request.form["titulo"]
    descripcion = request.form["descripcion"]
    genero = request.form["genero"]
    duracion = request.form["duracion"]
    formato = request.form["formato"]
    idioma = request.form["idioma"]

    fecha = request.form.get("fecha")
    horario = request.form.get("horario")

    cur = mysql.connection.cursor()

    # actualizar pelicula
    sql = """
    UPDATE peliculas
    SET titulo=%s, descripcion=%s, genero=%s, duracion=%s, formato=%s, idioma=%s
    WHERE id=%s
    """
    cur.execute(sql,(titulo,descripcion,genero,duracion,formato,idioma,id))

    # agregar función SOLO si hay datos
    if fecha and horario:
        sql_funcion = """
        INSERT INTO funciones (pelicula_id, fecha, horario)
        VALUES (%s,%s,%s)
        """
        cur.execute(sql_funcion,(id,fecha,horario))

    mysql.connection.commit()
    cur.close()

    return redirect("/cuenta_administrador")


if __name__ == "__main__":
    app.run(debug=True)

