from models import Base, engine, SessionLocal, Producto
from init_db import seed_data

print("Dropping tables...")
Base.metadata.drop_all(bind=engine)
print("Seeding new data...")
seed_data()
print("Done.")
