from models import init_db, SessionLocal, Producto, Categoria

def seed_data():
    init_db()
    db = SessionLocal()
    
    # Check if there are categories
    if db.query(Categoria).count() == 0:
        categorias_demo = [
            Categoria(nombre="Bebidas", departamento="Licores y Bebidas"),
            Categoria(nombre="Snacks", departamento="Abarrotes"),
            Categoria(nombre="Lácteos", departamento="Refrigerados")
        ]
        db.add_all(categorias_demo)
        db.commit()

    # Check if there are branches (Sucursales)
    from models import Sucursal
    if db.query(Sucursal).count() == 0:
        db.add(Sucursal(nombre="SUCURSAL MATRIZ"))
        db.commit()

    # Check if there are suppliers
    from models import Proveedor
    if db.query(Proveedor).count() == 0:
        proveedores_demo = [
            Proveedor(nombre="Cervecería Hondureña", rtn="05019001234567", contacto="Juan Pérez", telefono="2555-0000", email="ventas@cerveceria.hn", direccion="San Pedro Sula", tipo_pago="Contado", dias_credito=0),
            Proveedor(nombre="Distribuidora Dicosa", rtn="08019007654321", contacto="Ana Gómez", telefono="2233-1111", email="contacto@dicosa.com", direccion="Tegucigalpa", tipo_pago="Crédito", dias_credito=15),
            Proveedor(nombre="Lacthosa (Sula)", rtn="05019009988776", contacto="Carlos Ruiz", telefono="2556-2222", email="pedidos@lacthosa.com", direccion="San Pedro Sula", tipo_pago="Crédito", dias_credito=30)
        ]
        db.add_all(proveedores_demo)
        db.commit()

    # Create default Admin user
    from models import Usuario
    from werkzeug.security import generate_password_hash
    if db.query(Usuario).count() == 0:
        admin_user = Usuario(
            username="admin",
            password_hash=generate_password_hash("admin123"),
            nombre_completo="Administrador",
            rol="Administrador"
        )
        db.add(admin_user)
        db.commit()

    # Check if there are products
    if db.query(Producto).count() == 0:
        productos_demo = [
            Producto(codigo="12345", descripcion="Coca Cola 3 Litros", categoria="Bebidas", precio_compra=35.0, precio=45.0, stock=50, stock_minimo=10, imagen_url="https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=300", tipo_producto="Almacenable", impuesto="15% ISV", unidad_medida="Unidad"),
            Producto(codigo="67890", descripcion="Papas Lays", categoria="Snacks", precio_compra=15.0, precio=25.0, stock=30, stock_minimo=5, imagen_url="https://images.unsplash.com/photo-1566478989037-e924e526a8d6?w=300", tipo_producto="Almacenable", impuesto="15% ISV", unidad_medida="Unidad"),
            Producto(codigo="11121", descripcion="Leche Sula", categoria="Lácteos", precio_compra=20.0, precio=28.0, stock=3, stock_minimo=10, imagen_url="", tipo_producto="Almacenable", impuesto="Exento", unidad_medida="Unidad")
        ]
        db.add_all(productos_demo)
        db.commit()
        print("Demo data seeded successfully.")
    else:
        print("Database already contains data.")
    
    db.close()

if __name__ == "__main__":
    seed_data()
