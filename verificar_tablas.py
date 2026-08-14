from app import app
from models import db
from sqlalchemy import inspect
 
# app_context: le decimos a Flask "actuá como si esta app estuviera activa"
# lo necesitamos porque estamos fuera de una request HTTP real
with app.app_context():
    # inspect() nos deja "espiar" la base de datos: qué tablas tiene, qué columnas, etc.
    inspector = inspect(db.engine)
 
    tablas = inspector.get_table_names()
    print(f"Tablas encontradas: {tablas}")
    print("-" * 50)
 
    for tabla in tablas:
        columnas = inspector.get_columns(tabla)
        print(f"\nTabla: {tabla}")
        for col in columnas:
            print(f"  - {col['name']} ({col['type']})")
 