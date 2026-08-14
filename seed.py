from datetime import date, timedelta
from app import app
from models import db, Persona, Profesional, Paciente, Ejercicio, Asignacion, Registro


#kine+admin miguel.sanchez temporal123
#kine solo valeria.gomez temporal123
#paciente con 1 kine carlos.ruiz temporal456
#paciente con 2 kines juan.perez temporal456

def poblar_base_datos():
    with app.app_context(): #app.app_context es para aplicar los cambios a la base de datos en un contexto seguro y manual sin http. El with es un destructor para que aparezca __exit__ y se libere Flask del stack
        print("Reiniciando base de datos...")
        db.drop_all()
        db.create_all()
        print("Tablas creadas exitosamente.\n")

        # 1. PERSONAS (3 Profesionales, 3 Pacientes)
        personas = [
            # Admins y Kinesiólogos
            Persona(dni="30000000", nombre="Miguel Sánchez", usuario="miguel.sanchez", contrasena="temporal123", estado=True),
            Persona(dni="30111222", nombre="Laura Méndez", usuario="laura.mendez", contrasena="temporal123", estado=True),
            Persona(dni="30222333", nombre="Valeria Gómez", usuario="valeria.gomez", contrasena="temporal123", estado=True),
            Persona(dni="30444555", nombre="Lucas Morales", usuario="lucas.morales", contrasena="temporal123", estado=True),
            # Pacientes
            Persona(dni="40333444", nombre="Carlos Ruiz", usuario="carlos.ruiz", contrasena="temporal456", estado=True),
            Persona(dni="40555666", nombre="María Fernández", usuario="maria.fernandez", contrasena="temporal456", estado=True),
            Persona(dni="40777888", nombre="Juan Pérez", usuario="juan.perez", contrasena="temporal456", estado=True),
            Persona(dni="40999000", nombre="Lucía Torres", usuario="lucia.torres", contrasena="temporal456", estado=False),
            Persona(dni="40111999", nombre="Esteban Quito", usuario="esteban.quito", contrasena="temporal456", estado=False),
        ]
        db.session.add_all(personas)
        db.session.commit()
        print(f"[OK] Personas insertadas: {len(personas)}")

        # 2. PROFESIONALES Y PACIENTES -> TPT (Table Per Type)
        profesionales = [
            Profesional(dni="30000000", matricula="ADM-001", es_admin=True),   # Admin puro (Miguel)
            Profesional(dni="30111222", matricula="KIN-001", es_admin=True),   # Kinesióloga + Admin (Laura)
            Profesional(dni="30222333", matricula="KIN-002", es_admin=False),  # Kinesióloga sola (Valeria)
            Profesional(dni="30444555", matricula="KIN-003", es_admin=False)   # Kinesiólogo solo (Lucas)
        ]
        pacientes = [ Paciente(dni="40333444"), Paciente(dni="40555666"), Paciente(dni="40777888"), Paciente(dni="40999000"), Paciente(dni="40111999")]
        db.session.add_all(profesionales + pacientes)
        db.session.commit()
        print(f"[OK] Profesionales insertados: {len(profesionales)}")
        print(f"[OK] Pacientes insertados: {len(pacientes)}")

        # 3. EJERCICIOS (Creados por los kinesiólogos) -> 2 para cada uno
        ejercicios = [
            # Creados por Laura (30111222)
            Ejercicio(profesional_dni="30111222", nombre="Movilidad de tobillo", descripcion="Sentado, rotar el tobillo derecho 10 veces en cada dirección.", repeticiones=10),
            Ejercicio(profesional_dni="30111222", nombre="Respiración diafragmática", descripcion="Inhalar profundo expandiendo abdomen, sostener 3s y exhalar.", repeticiones=5),
            # Creados por Valeria (30222333)
            Ejercicio(profesional_dni="30222333", nombre="Elevación de pierna recta", descripcion="Tumbado boca arriba, elevar pierna a 45 grados y mantener 5 segundos.", repeticiones=8),
            Ejercicio(profesional_dni="30222333", nombre="Flexión de codo asistida", descripcion="Con ayuda de banda elástica, flexionar codo lentamente.", repeticiones=12),
            # Ejercicios dados de baja Laura y Valeria
            Ejercicio(profesional_dni="30111222", nombre="Sentadilla isométrica en pared", descripcion="Apoyar espalda contra pared a 90 grados y sostener posición 15 segundos.", repeticiones=4, estado=False),
            Ejercicio(profesional_dni="30222333", nombre="Caminata en cinta asistida", descripcion="Marcha lenta de 5 minutos con supervisión y control de oxigenometría.", repeticiones=1, estado=False),
        ]
        db.session.add_all(ejercicios)
        db.session.commit()
        print(f"[OK] Ejercicios insertados: {len(ejercicios)}")

        # 4. ASIGNACIONES (Prescripción de kinesiólogos a pacientes) ->  Días ISO 8601: 1=Lun, 2=Mar, 3=Mié, 4=Jue, 5=Vie
        import calendar
        hoy = date.today() #(hoy = date(2026, 8, 2)):
        ultimo_dia_mes = calendar.monthrange(hoy.year, hoy.month)[1] # calendar.monthrange(2026, 8) => devuelve tupla con (5. 31) donde posicion [0] es sabado por el 5 y [1] es el dia 31
        fin_mes = date(hoy.year, hoy.month, ultimo_dia_mes)  # 31 de Agosto de 2026

        asignaciones = [
            # 1. Laura (30111222) le asigna 2 ejercicios a Carlos (tobillo y respiración)
            Asignacion(paciente_dni="40333444", ejercicio_id=ejercicios[0].id, fecha_inicio=hoy, fecha_fin=fin_mes, dias_semana="1,3,5", estado=True),
            Asignacion(paciente_dni="40333444", ejercicio_id=ejercicios[1].id, fecha_inicio=hoy, fecha_fin=fin_mes, dias_semana="1,2,3,4,5", estado=True),
            
            # 2. Valeria (30222333) le asigna 2 ejercicios a María (pierna y codo)
            Asignacion(paciente_dni="40555666", ejercicio_id=ejercicios[2].id, fecha_inicio=hoy, fecha_fin=fin_mes, dias_semana="2,4", estado=True),
            Asignacion(paciente_dni="40555666", ejercicio_id=ejercicios[3].id, fecha_inicio=hoy, fecha_fin=fin_mes, dias_semana="1,3,5", estado=True),
            
            # 3. Laura le da 1 a Juan (respiración) y Valeria le da 1 a Juan (codo)
            Asignacion(paciente_dni="40777888", ejercicio_id=ejercicios[1].id, fecha_inicio=hoy, fecha_fin=fin_mes, dias_semana="1,2,3,4,5", estado=True),
            Asignacion(paciente_dni="40777888", ejercicio_id=ejercicios[3].id, fecha_inicio=hoy, fecha_fin=fin_mes, dias_semana="1,3,5", estado=True),
        ]
        db.session.add_all(asignaciones)
        db.session.commit()
        print(f"[OK] Asignaciones insertadas: {len(asignaciones)}")

        # 5. REGISTROS (Historial de ejercicios realizados por los pacientes)
        registros = [
            # Carlos Ruiz (hizo tobillo y respiración de Laura)
            Registro(paciente_dni="40333444", ejercicio_id=ejercicios[0].id, fecha_realizacion=hoy - timedelta(days=2), repeticiones_hechas=10, observacion="Completado sin dolor"),
            Registro(paciente_dni="40333444", ejercicio_id=ejercicios[1].id, fecha_realizacion=hoy - timedelta(days=1), repeticiones_hechas=5, observacion="Sensación de cansancio leve"),
            # María Fernández (hizo pierna de Valeria)
            Registro(paciente_dni="40555666", ejercicio_id=ejercicios[2].id, fecha_realizacion=hoy - timedelta(days=1), repeticiones_hechas=8, observacion="Bien, sin molestias"),
            Registro(paciente_dni="40555666", ejercicio_id=ejercicios[3].id, fecha_realizacion=hoy - timedelta(days=4), repeticiones_hechas=20, observacion="Bien, me fui de mambo"),

            # Juan Pérez (hizo respiración de Laura)
            Registro(paciente_dni="40777888", ejercicio_id=ejercicios[1].id, fecha_realizacion=hoy, repeticiones_hechas=5, observacion="Ejercicios respiratorios hechos por la mañana"),
        ]
        db.session.add_all(registros)
        db.session.commit()
        print(f"[OK] Registros insertados: {len(registros)}")

        print("\n BASE DE DATOS CARGADA CON EXITO")

if __name__ == "__main__":
    poblar_base_datos()
