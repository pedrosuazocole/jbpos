import os
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Date
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# We will use PostgreSQL. Defaulting to a local instance if not provided.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+pg8000://postgres:postgres@localhost:5432/pos_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Categoria(Base):
    __tablename__ = "categorias"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False)
    departamento = Column(String(100))

class Proveedor(Base):
    __tablename__ = "proveedores"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    rtn = Column(String(50))
    contacto = Column(String(100))
    telefono = Column(String(50))
    email = Column(String(100))
    direccion = Column(String(255))
    tipo_pago = Column(String(50), default="Contado")
    dias_credito = Column(Integer, default=0)

class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, index=True, nullable=False)
    descripcion = Column(String(200), nullable=False)
    precio = Column(Float, nullable=False) # Precio Venta base
    precio_compra = Column(Float, nullable=False, default=0.0)
    precio_mayorista = Column(Float, nullable=True)
    precio_distribuidor = Column(Float, nullable=True)
    precio_especial = Column(Float, nullable=True)
    costo_importacion = Column(Float, default=0.0)
    stock = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=5)
    producto_padre_id = Column(Integer, nullable=True)
    categoria = Column(String(100), nullable=True)
    imagen_url = Column(String(500), nullable=True)
    tipo_producto = Column(String(50), default="Almacenable")
    impuesto = Column(String(50), default="15% ISV")
    unidad_medida = Column(String(50), default="Unidad")

class Turno(Base):
    __tablename__ = "turnos"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha_apertura = Column(DateTime, default=datetime.utcnow)
    fecha_cierre = Column(DateTime, nullable=True)
    fondo_inicial = Column(Float, default=0.0)
    estado = Column(String(50), default="Abierto") # Abierto, Cerrado
    efectivo_declarado = Column(Float, nullable=True)
    tarjeta_declarado = Column(Float, nullable=True)
    otros_declarado = Column(Float, nullable=True)
    
    usuario = relationship("Usuario")

class Venta(Base):
    __tablename__ = "ventas"

    id = Column(Integer, primary_key=True, index=True)
    turno_id = Column(Integer, ForeignKey("turnos.id"), nullable=True)
    numero = Column(String(20), unique=True, index=True, nullable=True)
    fecha = Column(DateTime, default=datetime.utcnow)
    total = Column(Float, nullable=False)
    cliente_nombre = Column(String(200), default="Cliente de Mostrador")
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    estado = Column(String(50), default="Cotización")  # Cotización, Facturado, Cancelado, Devuelto
    tipo = Column(String(50), default="Cotización")  # Cotización, Factura
    vendedor = Column(String(100), default="")
    notas = Column(String(5000), default="")
    fecha_vencimiento = Column(DateTime, nullable=True)

    detalles = relationship("DetalleVenta", back_populates="venta")
    pagos = relationship("PagoVenta", back_populates="venta", cascade="all, delete-orphan")
    cliente = relationship("Cliente")

class DetalleVenta(Base):
    __tablename__ = "detalles_venta"

    id = Column(Integer, primary_key=True, index=True)
    venta_id = Column(Integer, ForeignKey("ventas.id"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)
    descuento = Column(Float, default=0.0)
    subtotal = Column(Float, nullable=False)

    venta = relationship("Venta", back_populates="detalles")
    producto = relationship("Producto")

class PagoVenta(Base):
    __tablename__ = "pagos_venta"
    id = Column(Integer, primary_key=True, index=True)
    venta_id = Column(Integer, ForeignKey("ventas.id"))
    metodo_pago = Column(String(50)) # Efectivo, Tarjeta, etc.
    monto = Column(Float, nullable=False)
    referencia = Column(String(100))

    venta = relationship("Venta", back_populates="pagos")

class Sucursal(Base):
    __tablename__ = "sucursales"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)

class Recepcion(Base):
    __tablename__ = "recepciones"
    id = Column(Integer, primary_key=True, index=True)
    fecha = Column(DateTime, default=datetime.utcnow)
    num_factura = Column(String(100))
    tipo_movimiento = Column(String(50), default="Entrada")
    sucursal_id = Column(Integer, ForeignKey("sucursales.id"))
    proveedor_id = Column(Integer, ForeignKey("proveedores.id"))
    comentarios = Column(String(500))
    subtotal = Column(Float, default=0.0)
    impuesto = Column(Float, default=0.0)
    descuento = Column(Float, default=0.0)
    total = Column(Float, default=0.0)
    generar_cxp = Column(Integer, default=0) # 0 = No, 1 = Si

    detalles = relationship("DetalleRecepcion", back_populates="recepcion")
    sucursal = relationship("Sucursal")
    proveedor = relationship("Proveedor")

class DetalleRecepcion(Base):
    __tablename__ = "detalles_recepcion"
    id = Column(Integer, primary_key=True, index=True)
    recepcion_id = Column(Integer, ForeignKey("recepciones.id"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)
    lote = Column(String(100))
    caducidad = Column(DateTime, nullable=True)
    costo_unitario = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False)

    recepcion = relationship("Recepcion", back_populates="detalles")
    producto = relationship("Producto")

class CuentaPorPagar(Base):
    __tablename__ = "cuentas_por_pagar"
    id = Column(Integer, primary_key=True, index=True)
    proveedor_id = Column(Integer, ForeignKey("proveedores.id"))
    recepcion_id = Column(Integer, ForeignKey("recepciones.id"))
    fecha_emision = Column(DateTime, default=datetime.utcnow)
    fecha_vencimiento = Column(DateTime, nullable=True)
    monto_total = Column(Float, nullable=False)
    saldo_pendiente = Column(Float, nullable=False)
    estado = Column(String(50), default="Pendiente") # Pendiente, Pagado, Parcial

    proveedor = relationship("Proveedor")
    recepcion = relationship("Recepcion")

class Cliente(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    rtn = Column(String(50))
    telefono = Column(String(50))
    email = Column(String(100))
    direccion = Column(String(255))
    tipo = Column(String(50), default="Minorista")  # Mayorista, Minorista
    limite_credito = Column(Float, default=0.0)
    dias_credito = Column(Integer, default=0)
    saldo_pendiente = Column(Float, default=0.0)
    puntos_acumulados = Column(Integer, default=0)
    fecha_registro = Column(DateTime, default=datetime.utcnow)
    activo = Column(Integer, default=1)

class Devolucion(Base):
    __tablename__ = "devoluciones"
    id = Column(Integer, primary_key=True, index=True)
    venta_id = Column(Integer, ForeignKey("ventas.id"))
    numero = Column(String(20), unique=True, index=True)
    fecha = Column(DateTime, default=datetime.utcnow)
    motivo = Column(String(50))  # Dañado, Cambio opinion, Defecto fabrica, Otro
    tipo = Column(String(50), default="Devolucion")  # Devolucion, Cambio
    estado = Column(String(50), default="Pendiente")  # Pendiente, Completado, Rechazado
    penalizacion_pct = Column(Float, default=0.0)
    reingresar_inventario = Column(Integer, default=1)
    total_devuelto = Column(Float, default=0.0)
    comentarios = Column(String(500))
    usuario = Column(String(100), default="Cajero Principal")

    venta = relationship("Venta")
    detalles = relationship("DetalleDevolucion", back_populates="devolucion", cascade="all, delete-orphan")

class DetalleDevolucion(Base):
    __tablename__ = "detalles_devolucion"
    id = Column(Integer, primary_key=True, index=True)
    devolucion_id = Column(Integer, ForeignKey("devoluciones.id"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False)

    devolucion = relationship("Devolucion", back_populates="detalles")
    producto = relationship("Producto")

class Membresia(Base):
    __tablename__ = "membresias"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"))
    tipo = Column(String(50), default="Estandar")  # Estandar, Premium, VIP
    fecha_inicio = Column(DateTime, default=datetime.utcnow)
    fecha_expiracion = Column(DateTime, nullable=True)
    saldo_puntos = Column(Integer, default=0)
    beneficios = Column(String(500))

    cliente = relationship("Cliente")

class GiftCard(Base):
    __tablename__ = "gift_cards"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, index=True, nullable=False)
    saldo = Column(Float, default=0.0)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    fecha_activacion = Column(DateTime, default=datetime.utcnow)
    fecha_expiracion = Column(DateTime, nullable=True)
    activa = Column(Integer, default=1)

    cliente = relationship("Cliente")

class ProgramaLealtad(Base):
    __tablename__ = "programas_lealtad"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    regla = Column(String(500))  # ej: "1 punto por cada L.100"
    puntos_por_moneda = Column(Float, default=1.0)  # puntos por unidad monetaria
    moneda_por_punto = Column(Float, default=100.0)  # cuanto comprar para 1 punto
    fecha_inicio = Column(DateTime, nullable=True)
    fecha_fin = Column(DateTime, nullable=True)
    activo = Column(Integer, default=1)

class CanjePuntos(Base):
    __tablename__ = "canjes_puntos"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"))
    venta_id = Column(Integer, ForeignKey("ventas.id"), nullable=True)
    puntos_usados = Column(Integer, nullable=False)
    descuento_aplicado = Column(Float, default=0.0)
    fecha = Column(DateTime, default=datetime.utcnow)

    cliente = relationship("Cliente")
    venta = relationship("Venta")

class CuentaPorCobrar(Base):
    __tablename__ = "cuentas_por_cobrar"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"))
    venta_id = Column(Integer, ForeignKey("ventas.id"))
    fecha_emision = Column(DateTime, default=datetime.utcnow)
    fecha_vencimiento = Column(DateTime, nullable=True)
    monto_total = Column(Float, nullable=False)
    saldo_pendiente = Column(Float, nullable=False)
    estado = Column(String(50), default="Pendiente")  # Pendiente, Pagado, Parcial

    cliente = relationship("Cliente")
    venta = relationship("Venta")

class PagoCxC(Base):
    __tablename__ = "pagos_cxc"
    id = Column(Integer, primary_key=True, index=True)
    cxc_id = Column(Integer, ForeignKey("cuentas_por_cobrar.id"))
    fecha = Column(DateTime, default=datetime.utcnow)
    monto = Column(Float, nullable=False)
    metodo = Column(String(50), default="Efectivo")
    referencia = Column(String(100))

    cxc = relationship("CuentaPorCobrar")

class Promocion(Base):
    __tablename__ = "promociones"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    tipo = Column(String(50))  # BOGO, Volumen, Combo, HappyHour, DescuentoDirecto
    descripcion = Column(String(500))
    fecha_inicio = Column(DateTime, nullable=True)
    fecha_fin = Column(DateTime, nullable=True)
    hora_inicio = Column(String(5), nullable=True)  # HH:MM
    hora_fin = Column(String(5), nullable=True)  # HH:MM
    activa = Column(Integer, default=1)
    prioridad = Column(Integer, default=0)

    reglas = relationship("ReglaPromocion", back_populates="promocion", cascade="all, delete-orphan")

class ReglaPromocion(Base):
    __tablename__ = "reglas_promocion"
    id = Column(Integer, primary_key=True, index=True)
    promocion_id = Column(Integer, ForeignKey("promociones.id"))
    producto_id = Column(Integer, ForeignKey("productos.id"), nullable=True)
    categoria = Column(String(100), nullable=True)
    cantidad_min = Column(Integer, default=1)
    descuento_pct = Column(Float, default=0.0)
    descuento_fijo = Column(Float, default=0.0)
    producto_gratis_id = Column(Integer, ForeignKey("productos.id"), nullable=True)
    cantidad_gratis = Column(Integer, default=0)

    promocion = relationship("Promocion", back_populates="reglas")
    producto = relationship("Producto", foreign_keys=[producto_id])
    producto_gratis = relationship("Producto", foreign_keys=[producto_gratis_id])

class Cupon(Base):
    __tablename__ = "cupones"
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, index=True, nullable=False)
    tipo_descuento = Column(String(20))  # Porcentaje, Fijo
    valor = Column(Float, nullable=False)
    usos_maximos = Column(Integer, default=1)
    usos_actuales = Column(Integer, default=0)
    monto_minimo = Column(Float, default=0.0)
    fecha_expiracion = Column(DateTime, nullable=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    activo = Column(Integer, default=1)

class Almacen(Base):
    __tablename__ = "almacenes"
    id = Column(Integer, primary_key=True, index=True)
    sucursal_id = Column(Integer, ForeignKey("sucursales.id"))
    nombre = Column(String(100), nullable=False)
    tipo = Column(String(50), default="Bodega")  # Bodega, PisoVentas, Cuarentena, Mermas

    sucursal = relationship("Sucursal")

class ProductoVariante(Base):
    __tablename__ = "producto_variantes"
    id = Column(Integer, primary_key=True, index=True)
    producto_padre_id = Column(Integer, ForeignKey("productos.id"))
    talla = Column(String(50))
    color = Column(String(50))
    estilo = Column(String(50))
    codigo_barras = Column(String(50), unique=True)
    precio_ajuste = Column(Float, default=0.0)  # diferencia con precio base
    stock = Column(Integer, default=0)

    producto_padre = relationship("Producto")

class ProductoKit(Base):
    __tablename__ = "producto_kit"
    id = Column(Integer, primary_key=True, index=True)
    kit_id = Column(Integer, ForeignKey("productos.id"))
    componente_id = Column(Integer, ForeignKey("productos.id"))
    cantidad_componente = Column(Integer, default=1)

    kit = relationship("Producto", foreign_keys=[kit_id])
    componente = relationship("Producto", foreign_keys=[componente_id])

class Traspaso(Base):
    __tablename__ = "traspasos"
    id = Column(Integer, primary_key=True, index=True)
    origen_almacen_id = Column(Integer, ForeignKey("almacenes.id"))
    destino_almacen_id = Column(Integer, ForeignKey("almacenes.id"))
    fecha = Column(DateTime, default=datetime.utcnow)
    estado = Column(String(50), default="Borrador")  # Borrador, Confirmado, Cancelado
    usuario = Column(String(100), default="Cajero Principal")
    comentarios = Column(String(500))

    origen = relationship("Almacen", foreign_keys=[origen_almacen_id])
    destino = relationship("Almacen", foreign_keys=[destino_almacen_id])
    detalles = relationship("DetalleTraspaso", back_populates="traspaso", cascade="all, delete-orphan")

class DetalleTraspaso(Base):
    __tablename__ = "detalles_traspaso"
    id = Column(Integer, primary_key=True, index=True)
    traspaso_id = Column(Integer, ForeignKey("traspasos.id"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)

    traspaso = relationship("Traspaso", back_populates="detalles")
    producto = relationship("Producto")

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nombre_completo = Column(String(100), nullable=False)
    rol = Column(String(50), default="Cajero")

class Configuracion(Base):
    __tablename__ = "configuracion"
    id = Column(Integer, primary_key=True, index=True)
    clave = Column(String(100), unique=True, nullable=False)
    valor = Column(String(5000), default="")

class MovimientoCaja(Base):
    __tablename__ = "movimientos_caja"
    id = Column(Integer, primary_key=True, index=True)
    turno_id = Column(Integer, ForeignKey("turnos.id"), nullable=True)
    tipo = Column(String(20), nullable=False)  # Entrada / Salida
    concepto = Column(String(50), nullable=False)  # Pago Proveedor, Compra Negocio, Gasto Varios, Otros, Venta
    monto = Column(Float, nullable=False)
    referencia = Column(String(100))  # Núm factura, etc.
    comentarios = Column(String(255))
    metodo = Column(String(50), default="Efectivo")
    fecha = Column(DateTime, default=datetime.utcnow)
    usuario = Column(String(100), default="Cajero Principal")

class OrdenCompra(Base):
    __tablename__ = "ordenes_compra"
    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(20), unique=True, index=True)
    fecha = Column(DateTime, default=datetime.utcnow)
    proveedor_id = Column(Integer, ForeignKey("proveedores.id"))
    estado = Column(String(50), default="Borrador")  # Borrador, Confirmado, Recibido, Cancelado
    fecha_entrega = Column(Date, nullable=True)
    notas = Column(String(5000), default="")
    subtotal = Column(Float, default=0.0)
    impuesto = Column(Float, default=0.0)
    descuento_global = Column(Float, default=0.0)
    total = Column(Float, default=0.0)

    proveedor = relationship("Proveedor")
    detalles = relationship("DetalleOrdenCompra", back_populates="orden", cascade="all, delete-orphan")

class DetalleOrdenCompra(Base):
    __tablename__ = "detalles_orden_compra"
    id = Column(Integer, primary_key=True, index=True)
    orden_id = Column(Integer, ForeignKey("ordenes_compra.id"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)
    costo_unitario = Column(Float, nullable=False)
    descuento = Column(Float, default=0.0)  # Porcentaje
    subtotal = Column(Float, nullable=False)

    orden = relationship("OrdenCompra", back_populates="detalles")
    producto = relationship("Producto")

def get_config(db, clave, default=""):
    c = db.query(Configuracion).filter(Configuracion.clave == clave).first()
    return c.valor if c else default

def set_config(db, clave, valor):
    c = db.query(Configuracion).filter(Configuracion.clave == clave).first()
    if c:
        c.valor = valor
    else:
        c = Configuracion(clave=clave, valor=valor)
        db.add(c)
    db.commit()

def init_db():
    Base.metadata.create_all(bind=engine)
