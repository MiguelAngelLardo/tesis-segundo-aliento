from datetime import date
from flask_sqlalchemy import SQLAlchemy
 
db = SQLAlchemy()  # Inicializo bbdd vacia
 
 
# PERSONAS (tabla padre real, TPT — Table Per Type)
class Persona(db.Model):
    __tablename__ = "personas"
 
    dni = db.Column(db.String(15), primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    usuario = db.Column(db.String(50), unique=True, nullable=False)
    contrasena = db.Column(db.String(50), nullable=False)
    estado = db.Column(db.Boolean, default=True, nullable=False)
 
    profesional = db.relationship("Profesional", backref="persona", uselist=False) #selist=False le dice explícitamente: "esta relación es 1 a 1 (o 1 a 0)
    paciente = db.relationship("Paciente", backref="persona", uselist=False)
 
 

# PROFESIONAL (tabla hija, PK = FK hacia Personas)
#   CONSTRAINT PK_Medicos PRIMARY KEY (Dni_P_M),
#   CONSTRAINT FK_Medicos_Personas FOREIGN KEY (Dni_P_M) REFERENCES Personas(Dni_P)

class Profesional(db.Model):
    __tablename__ = "profesionales"
 
    dni = db.Column(db.String(15), db.ForeignKey("personas.dni"), primary_key=True)
    matricula = db.Column(db.String(15), unique=True, nullable=False)
    es_admin = db.Column(db.Boolean, default=False, nullable=False)  # True = Administrador

    ejercicios = db.relationship("Ejercicio", backref="creador", lazy=True)  # 1 prof muchos ejercicios
 
 
# PACIENTE (tabla hija, PK = FK hacia Personas)
# Mismo patrón que Pacientes en tu SQL Server:
#
#   CONSTRAINT PK_Pacientes PRIMARY KEY (Dni_P_Pa),
#   CONSTRAINT FK_Pacientes_Personas FOREIGN KEY (Dni_P_Pa) REFERENCES Personas(Dni_P)
#
class Paciente(db.Model):
    __tablename__ = "pacientes"
 
    dni = db.Column(db.String(15), db.ForeignKey("personas.dni"), primary_key=True)
 
    registros = db.relationship("Registro", backref="paciente", lazy=True)  # 1 paciente muchos registros
    asignaciones = db.relationship("Asignacion", backref="paciente", lazy=True)  # 1 paciente muchas asignaciones
 
 
class Ejercicio(db.Model):
    __tablename__ = "ejercicios"
 
    id = db.Column(db.Integer, primary_key=True)
    profesional_dni = db.Column(db.String(15), db.ForeignKey("profesionales.dni"), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    repeticiones = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.Boolean, default=True, nullable=False)
 
    registros = db.relationship("Registro", backref="ejercicio", lazy=True)
    asignaciones = db.relationship("Asignacion", backref="ejercicio", lazy=True)  # 1 ejercicio muchas asignaciones
 
 
# ASIGNACION (prescripción: qué ejercicios tiene que hacer el paciente) =>  EL kine tiene ejercicios y con ellos se deducie que paciente asigno 
class Asignacion(db.Model):
    __tablename__ = "asignaciones"
 
    id = db.Column(db.Integer, primary_key=True)  # PK auto-incremental (permite re-asignar el mismo ejercicio al mismo paciente en otra fecha)
    paciente_dni = db.Column(db.String(15), db.ForeignKey("pacientes.dni"), nullable=False)
    ejercicio_id = db.Column(db.Integer, db.ForeignKey("ejercicios.id"), nullable=False)
    fecha_inicio = db.Column(db.Date, nullable=False)       # cuándo empieza el plan
    fecha_fin = db.Column(db.Date, nullable=False)           # cuándo termina el plan
    dias_semana = db.Column(db.String(30), nullable=False)   # "lun,mie,vie" — días que debe hacer el ejercicio
    estado = db.Column(db.Boolean, default=True, nullable=False)  # activa/inactiva
 
 
class Registro(db.Model):
    __tablename__ = "registros"
 
    id = db.Column(db.Integer, primary_key=True)
    paciente_dni = db.Column(db.String(15), db.ForeignKey("pacientes.dni"), nullable=False)
    ejercicio_id = db.Column(db.Integer, db.ForeignKey("ejercicios.id"), nullable=False)
    fecha_realizacion  = db.Column(db.Date, default=date.today)
    repeticiones_hechas = db.Column(db.Integer, nullable=False)
    observacion = db.Column(db.Text, nullable=True)
 


