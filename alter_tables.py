from sqlalchemy import text
from models import engine, Base

def upgrade():
    # Creamos las tablas nuevas primero
    print("Creando nuevas tablas...")
    Base.metadata.create_all(bind=engine)
    
    with engine.connect() as conn:
        print("Alterando tabla ventas...")
        try:
            conn.execute(text("ALTER TABLE ventas ADD COLUMN turno_id INTEGER REFERENCES turnos(id);"))
            print("Columna turno_id añadida a ventas.")
        except Exception as e:
            print(f"La columna turno_id ya existe en ventas o hubo un error: {e}")

        print("Alterando tabla movimientos_caja...")
        try:
            conn.execute(text("ALTER TABLE movimientos_caja ADD COLUMN turno_id INTEGER REFERENCES turnos(id);"))
            print("Columna turno_id añadida a movimientos_caja.")
        except Exception as e:
            print(f"La columna turno_id ya existe en movimientos_caja o hubo un error: {e}")
            
        conn.commit()
    print("Migración completada.")

if __name__ == "__main__":
    upgrade()
