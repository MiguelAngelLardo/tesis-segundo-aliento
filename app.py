import os #para evitar texto plano como pass en la cokie
from datetime import date
from flask import Flask, render_template, redirect, request, session, url_for
from models import db, Persona, Profesional, Paciente, Ejercicio, Asignacion, Registro  # db: instancia de SQLAlchemy creada en models.py (que a su vez usa la librería flask_sqlalchemy)


app = Flask(__name__) # creo instancia de clase flask - Si corrés el archivo directamente (python app.py), Python le asigna __name__ = "__main__" a ese archivo.
# ↑ ACÁ ADENTRO, invisible para vos, ya corrió:
#   self.config = self.make_config(...)
#   Resultado: app.config ya existe, es un dict con DEBUG, SECRET_KEY, etc.


#self.config = self.make_config(instance_relative_config)
#mi_dict = {}          # esto crea un dict común
#mi_dict["clave"] = "valor"

#config = {}
#config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///rehab.db"
#config["DEBUG"] = True

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "clave_desarrollo_local_utn_2026") #  OBLIGATORIA cuando usás session en Flask. Cifra y firma digitalmente la cookie de sesión del navegador
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///rehab.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ↑ Esto SÍ lo escribís vos. Le agregás UNA clave más
#   al diccionario que Flask ya había armado en el paso anterior.

db.init_app(app) # "conectate a esta app de Flask, leé su config (donde está SQLALCHEMY_DATABASE_URI), y quedate listo para operar."


with app.app_context():
    db.create_all()

@app.context_processor
def variables_globales(): #para que una mujer no vea kinesioloGO usamos "kine"
    return {
        "etiquetas_rol": {
            "admin":       "Admin",
            "kinesiologo": "Kine",
            "paciente":    "Paciente"
        }
    }

@app.route("/")
def raiz():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario    = request.form.get("usuario",    "").strip() #<input type="text" id="usuario" name="usuario" class="group__input" ...>
        contrasena = request.form.get("contrasena", "").strip()
        persona = Persona.query.filter_by(usuario=usuario,contrasena=contrasena).first() #SELECT * FROM personas WHERE usuario = 'juan.perez' AND contrasena = '123456' LIMIT 1;
        if persona is not None: #ualquier Objeto que existe evalúa a True (Truthy). Si no esta devuelve none/null
            if not persona.estado: return render_template("login.html", error="Tu usuario se encuentra inactivo. Contactá al administrador.")

            session["usuario_id"] = persona.dni #por convension flask pide session encriptado para evitar runtime
            session["nombre"]     = persona.nombre

            if persona.profesional is not None: 
                if persona.profesional.es_admin: session["rol"] = "admin"
                else: session["rol"] = "kinesiologo"
            elif persona.paciente is not None:  
                session["rol"] = "paciente"
            return redirect(url_for("panel_inicio"))            
        else:
            return render_template("login.html", error="Usuario o contraseña incorrectos.")
    return render_template("login.html")



@app.route("/panel_inicio") #para evitar http://127.0.0.1:5000/panel_inicio directo sin poner usuario y pass 
def panel_inicio(): #aca viene cuando pasa por redirect(url_for("panel_inicio"))
    if "usuario_id" not in session: return redirect(url_for("login")) # Si puso la URL a mano sin loguearse → ¡Lo rebota!
    return render_template("panel_inicio.html", rol=session.get("rol"), nombre=session.get("nombre"))


#  RUTAS SECTORIZADAS POR ROL 
@app.route("/profesionales")# 1. ADMIN => ABML PROFESIONALES
def profesionales(): # captira peticion desde panel_inicio => revisa si esta en sesion y si es admin => consulta query y ejecuta con render_template
    if "usuario_id" not in session: return redirect(url_for("login"))
    if session.get("rol") != "admin": return redirect(url_for("panel_inicio"))
    
    lista_profesionales = Profesional.query.all()
    return render_template("profesionales.html", profesionales=lista_profesionales, rol=session.get("rol"))

@app.route("/pacientes")# 2. ADMIN => ABML PACIENTES COMPLETO | Kinesiólogo => asignar rutina a todos o ver registros de los de el solo
def pacientes():
    if "usuario_id" not in session: return redirect(url_for("login"))
    
    rol = session.get("rol")
    if rol not in ["admin", "kinesiologo"]: return redirect(url_for("panel_inicio"))
    
    prof_dni = session.get("usuario_id")
    if rol == "admin": # ve todos los pacientes activos inactivos + ver registros en los de el y en los de todos
        lista_pacientes = Paciente.query.all() 
        mis_pacientes_dnis = {p.dni for p in lista_pacientes} 
    else: # ve solo activos y el boton registros en los de el
        lista_pacientes = Paciente.query.join(Persona).filter(Persona.estado == True).all()
        mis_pacientes_dnis = {a.paciente_dni for a in Asignacion.query.join(Ejercicio).filter(Ejercicio.profesional_dni == prof_dni, Asignacion.estado == True).all()}
    return render_template("pacientes.html", pacientes=lista_pacientes, mis_pacientes_dnis=mis_pacientes_dnis, rol=rol)

@app.route("/ejercicios") # 3. EJERCICIOS (Admin = Ve todos | Kine = Ve solo los suyos)
def ejercicios():
    if "usuario_id" not in session: return redirect(url_for("login"))
    rol = session.get("rol")
    if rol not in ["admin", "kinesiologo"]: return redirect(url_for("panel_inicio"))
    prof_dni = session.get("usuario_id")
    if rol == "admin": lista_ejercicios = Ejercicio.query.order_by(Ejercicio.id.desc()).all()
    else: lista_ejercicios = Ejercicio.query.filter_by(profesional_dni=prof_dni).order_by(Ejercicio.id.desc()).all()
    return render_template("ejercicios.html", ejercicios=lista_ejercicios, rol=rol)
    
@app.route("/asignaciones")# 4. RUTINA Y VOZ  (Exclusivo Paciente)
def asignaciones():
    if "usuario_id" not in session: return redirect(url_for("login"))
    if session.get("rol") != "paciente": return redirect(url_for("panel_inicio"))
    paciente_dni = session.get("usuario_id")
    asignaciones_paciente = Asignacion.query.filter_by(paciente_dni=paciente_dni, estado=True).all()
    return render_template("asignaciones.html", asignaciones=asignaciones_paciente)
    
@app.route("/registros") #paciente hace click en header o panel_inicio
@app.route("/registros/<paciente_dni>") #kine solo o kine+admin hace click en la tabla de pacientes para ver su avance => /registros/12345678
def registros(paciente_dni=None):
    if "usuario_id" not in session: return redirect(url_for("login"))
    rol = session.get("rol")
    
    if rol == "paciente": dni_buscar = session.get("usuario_id") # obtengo dni del pacient logueado    
    elif rol in ["kinesiologo", "admin"] and paciente_dni is not None: dni_buscar = paciente_dni #trae el dni proque el kine hizo click en la tabla 
    else: return redirect(url_for("pacientes"))
    
    paciente_obj = Paciente.query.get(dni_buscar)
    lista_registros = Registro.query.filter_by(paciente_dni=dni_buscar).order_by(Registro.fecha_realizacion.desc()).all()
    return render_template("registros.html", paciente=paciente_obj, registros=lista_registros, rol=rol)

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)

#pendientes
#1-el request args viaja pro url => ver si es correcto o hay mejor manera por ejemplo ocultandolo
    