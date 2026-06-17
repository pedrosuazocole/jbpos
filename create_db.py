import os, sqlalchemy
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv("DATABASE_URL", "postgresql+pg8000://root:odoo18@localhost:5432/pos_db")

# Extract connection params to connect to 'postgres' default db
parts = db_url.replace("postgresql+pg8000://", "").split("@")
user_pass = parts[0]
host_port = parts[1].split("/")[0]
admin_url = f"postgresql+pg8000://{user_pass}@{host_port}/postgres"

engine = sqlalchemy.create_engine(admin_url, isolation_level="AUTOCOMMIT")
try:
    with engine.connect() as conn:
        conn.execute(sqlalchemy.text("CREATE DATABASE pos_db"))
        print("Database 'pos_db' created successfully.")
except Exception as e:
    print(f"Database may already exist: {e}")
