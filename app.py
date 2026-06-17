import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
from werkzeug.security import check_password_hash
from sqlalchemy import or_
from models import SessionLocal, Producto, Venta, DetalleVenta, Categoria, Proveedor, Recepcion, DetalleRecepcion, CuentaPorPagar, Sucursal, MovimientoCaja, Usuario, Configuracion, OrdenCompra, DetalleOrdenCompra, get_config, set_config, init_db, Base, Turno, PagoVenta, Cliente, Devolucion, DetalleDevolucion, Membresia, GiftCard, ProgramaLealtad, CanjePuntos, CuentaPorCobrar, PagoCxC, Promocion, ReglaPromocion, Cupon, Almacen, ProductoVariante, ProductoKit, Traspaso, DetalleTraspaso

app = Flask(__name__)
app.secret_key = 'jbpos_secret_session_key_2026'

# Auto-create tables (idempotent: only creates missing ones)
init_db()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function

# Middleware para manejar la sesión de la base de datos
@app.before_request
def get_db():
    request.db = SessionLocal()

@app.teardown_request
def close_db(exception=None):
    if hasattr(request, 'db'):
        request.db.close()

# --- RUTAS DE PÁGINAS ---
@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        db = request.db
        user = db.query(Usuario).filter(Usuario.username == username).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['user_name'] = user.nombre_completo
            session['user_role'] = user.rol
            return jsonify({'success': True})
        
        return jsonify({'success': False, 'message': 'Credenciales incorrectas'}), 401

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

@app.route('/')
@login_required
def index():
    return render_template('index.html', user_name=session.get('user_name'))

@app.route('/productos')
@login_required
def productos_dashboard():
    return render_template('productos_dashboard.html', user_name=session.get('user_name'))

@app.route('/ventas')
@login_required
def ventas_dashboard():
    return render_template('ventas_dashboard.html', user_name=session.get('user_name'))

@app.route('/ventas/devolucion')
@login_required
def devolucion_page():
    # En un sistema real esto generaría un número secuencial basado en BD
    numero_devolucion = "0000000005"
    fecha_actual = "15/06/2026"
    return render_template('devolucion.html', user_name=session.get('user_name'), numero_devolucion=numero_devolucion, fecha=fecha_actual)

@app.route('/ventas/cotizacion')
@login_required
def cotizacion_page():
    numero_cotizacion = "00000892"
    db = request.db
    notas_default = get_config(db, 'notas_cotizacion', '')
    return render_template('cotizacion.html', user_name=session.get('user_name'), numero_cotizacion=numero_cotizacion, notas_default=notas_default)

@app.route('/ventas/cotizacion/imprimir/<numero_cotizacion>')
@login_required
def imprimir_cotizacion(numero_cotizacion):
    return render_template('imprimir_cotizacion.html', user_name=session.get('user_name'), numero_cotizacion=numero_cotizacion)

@app.route('/ventas/pedidos')
@login_required
def venta_pedidos():
    return render_template('venta_pedidos.html', user_name=session.get('user_name'))

@app.route('/ventas/facturar')
@login_required
def venta_facturar():
    numero_factura = "FAC-00000001"
    db = request.db
    notas_default = get_config(db, 'notas_factura', '')
    return render_template('factura.html', user_name=session.get('user_name'), numero_factura=numero_factura, notas_default=notas_default)

@app.route('/ventas/devolucion')
@login_required
def venta_devolucion():
    numero_devolucion = "DEV-00000001"
    db = request.db
    notas_default = get_config(db, 'notas_devolucion', '')
    return render_template('devolucion.html', user_name=session.get('user_name'), numero_devolucion=numero_devolucion, notas_default=notas_default)

@app.route('/ventas/reimpresion')
@login_required
def venta_reimpresion():
    return render_template('venta_reimpresion.html', user_name=session.get('user_name'))

@app.route('/ventas/facturacion-lotes')
@login_required
def venta_facturacion_lotes():
    return render_template('venta_facturacion_lotes.html', user_name=session.get('user_name'))

@app.route('/ventas/nota-entrega')
@login_required
def venta_nota_entrega():
    return render_template('venta_nota_entrega.html', user_name=session.get('user_name'))

@app.route('/ventas/devolucion-ne')
@login_required
def venta_devolucion_ne():
    numero_devolucion_ne = "DNE-00000001"
    db = request.db
    notas_default = get_config(db, 'notas_devolucion_ne', '')
    return render_template('devolucion_ne.html', user_name=session.get('user_name'), numero_devolucion_ne=numero_devolucion_ne, notas_default=notas_default)

@app.route('/cxc')
@login_required
def cxc_page():
    return render_template('cxc_list.html', user_name=session.get('user_name'))

@app.route('/empresa')
@login_required
def empresa_dashboard():
    return render_template('empresa_dashboard.html', user_name=session.get('user_name'))

@app.route('/empresa/configuracion')
@login_required
def empresa_configuracion():
    return render_template('configuracion.html', user_name=session.get('user_name'))

@app.route('/empresa/formatos')
@login_required
def empresa_formatos():
    return render_template('formatos.html', user_name=session.get('user_name'))

# --- Módulo Compras ---

@app.route('/compras')
@login_required
def compras_dashboard():
    return render_template('compras_dashboard.html', user_name=session.get('user_name'))

@app.route('/compras/proveedores')
@login_required
def compras_proveedores():
    return render_template('proveedores.html', user_name=session.get('user_name'))

@app.route('/compras/proveedores/nuevo')
@login_required
def compras_proveedor_nuevo():
    return render_template('proveedor_form.html', user_name=session.get('user_name'))

@app.route('/compras/proveedores/editar/<int:id>')
@login_required
def compras_proveedor_editar(id):
    return render_template('proveedor_form.html', proveedor_id=id, user_name=session.get('user_name'))

@app.route('/compras/recepcion')
@login_required
def compras_recepcion():
    return render_template('recepcion_form.html', user_name=session.get('user_name'))

@app.route('/compras/cxp')
@login_required
def compras_cxp():
    return render_template('cxp_list.html', user_name=session.get('user_name'))

@app.route('/compras/historial')
@login_required
def compras_historial():
    return render_template('recepcion_historial.html', user_name=session.get('user_name'))

@app.route('/compras/ordenes')
@login_required
def compras_ordenes():
    return render_template('compras_ordenes.html', user_name=session.get('user_name'))

@app.route('/compras/ordenes/nueva')
@login_required
def compras_orden_nueva():
    return render_template('orden_compra_form.html', user_name=session.get('user_name'))

@app.route('/compras/ordenes/editar/<int:id>')
@login_required
def compras_orden_editar(id):
    return render_template('orden_compra_form.html', orden_id=id, user_name=session.get('user_name'))

@app.route('/compras/facturas')
@login_required
def compras_facturas():
    return render_template('compras_facturas.html', user_name=session.get('user_name'))

@app.route('/compras/reportes')
@login_required
def compras_reportes():
    return render_template('compras_reportes.html', user_name=session.get('user_name'))


@app.route('/productos/catalogo')
@login_required
def catalogo_page():
    return render_template('inventario.html', user_name=session.get('user_name'))

@app.route('/productos/nuevo')
@login_required
def nuevo_producto():
    return render_template('producto_form.html', user_name=session.get('user_name'))

@app.route('/productos/editar/<int:id>')
@login_required
def editar_producto_page(id):
    return render_template('producto_form.html', producto_id=id, user_name=session.get('user_name'))

@app.route('/productos/categorias')
@login_required
def categorias_page():
    return render_template('categorias.html', user_name=session.get('user_name'))

@app.route('/productos/proveedores')
@login_required
def proveedores_page():
    return redirect('/compras/proveedores')

@app.route('/productos/proveedores/nuevo')
@login_required
def nuevo_proveedor():
    return redirect('/compras/proveedores/nuevo')

@app.route('/productos/proveedores/editar/<int:id>')
@login_required
def editar_proveedor_page(id):
    return redirect('/compras/proveedores/editar/' + str(id))

@app.route('/productos/checador-precios')
@login_required
def checador_precios():
    return render_template('checador_precios.html', user_name=session.get('user_name'))

@app.route('/productos/recepcion/nueva')
@login_required
def nueva_recepcion():
    return redirect('/compras/recepcion')

# --- RUTAS DE API ---

@app.route('/api/productos', methods=['GET'])
def get_productos():
    db = request.db
    todos = request.args.get('todos', '')
    q = db.query(Producto)
    if not todos:
        q = q.filter(Producto.stock > 0)
    q = q.order_by(Producto.descripcion).all()
    return jsonify([{
        'id': p.id, 'codigo': p.codigo, 'descripcion': p.descripcion,
        'precio': p.precio, 'precio_compra': p.precio_compra,
        'stock': p.stock, 'categoria': p.categoria,
        'tipo_producto': p.tipo_producto, 'unidad_medida': p.unidad_medida
    } for p in q])

@app.route('/api/productos/buscar', methods=['GET'])
def buscar_producto():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])
    
    db = request.db
    productos = db.query(Producto).filter(
        (Producto.codigo == query) | (Producto.descripcion.ilike(f'%{query}%'))
    ).limit(10).all()
    
    return jsonify([{
        'id': p.id,
        'codigo': p.codigo,
        'descripcion': p.descripcion,
        'precio': p.precio,
        'precio_compra': p.precio_compra,
        'stock': p.stock,
        'stock_minimo': p.stock_minimo,
        'categoria': p.categoria,
        'imagen_url': p.imagen_url,
        'tipo_producto': p.tipo_producto,
        'impuesto': p.impuesto,
        'unidad_medida': p.unidad_medida
    } for p in productos])

@app.route('/api/inventario', methods=['GET'])
def get_inventario():
    db = request.db
    productos = db.query(Producto).all()
    
    data = []
    total_costo = 0
    total_ventas = 0
    
    for p in productos:
        total_costo += (p.precio_compra * p.stock)
        total_ventas += (p.precio * p.stock)
        data.append({
            'id': p.id,
            'codigo': p.codigo,
            'descripcion': p.descripcion,
            'precio': p.precio,
            'precio_compra': p.precio_compra,
            'stock': p.stock,
            'stock_minimo': p.stock_minimo,
            'categoria': p.categoria,
            'imagen_url': p.imagen_url,
            'tipo_producto': p.tipo_producto,
            'impuesto': p.impuesto,
            'unidad_medida': p.unidad_medida
        })
        
    return jsonify({
        'productos': data,
        'stats': {
            'total_productos': len(data),
            'costo_inventario': total_costo,
            'ventas_esperadas': total_ventas
        }
    })

import os
from werkzeug.utils import secure_filename

@app.route('/api/productos', methods=['POST'])
def crear_producto():
    data = request.form
    db = request.db
    
    if db.query(Producto).filter(Producto.codigo == data.get('codigo')).first():
        return jsonify({'error': 'El código ya existe'}), 400
        
    imagen_url = data.get('imagen_url', '')
    if 'imagen' in request.files:
        file = request.files['imagen']
        if file.filename != '':
            filename = secure_filename(file.filename)
            filepath = os.path.join('static', 'uploads', filename)
            file.save(filepath)
            imagen_url = f'/static/uploads/{filename}'
            
    nuevo = Producto(
        codigo=data.get('codigo'),
        descripcion=data.get('descripcion'),
        precio=float(data.get('precio', 0)),
        precio_compra=float(data.get('precio_compra', 0)),
        stock=int(data.get('stock', 0)),
        stock_minimo=int(data.get('stock_minimo', 5)),
        categoria=data.get('categoria', ''),
        imagen_url=imagen_url,
        tipo_producto=data.get('tipo_producto', 'Almacenable'),
        impuesto=data.get('impuesto', '15% ISV'),
        unidad_medida=data.get('unidad_medida', 'Unidad')
    )
    db.add(nuevo)
    db.commit()
    return jsonify({'mensaje': 'Producto creado', 'id': nuevo.id})

@app.route('/api/productos/<int:id>', methods=['GET'])
def get_producto(id):
    db = request.db
    p = db.query(Producto).filter(Producto.id == id).first()
    if not p:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify({
        'id': p.id,
        'codigo': p.codigo,
        'descripcion': p.descripcion,
        'precio': p.precio,
        'precio_compra': p.precio_compra,
        'stock': p.stock,
        'stock_minimo': p.stock_minimo,
        'categoria': p.categoria,
        'imagen_url': p.imagen_url,
        'tipo_producto': p.tipo_producto,
        'impuesto': p.impuesto,
        'unidad_medida': p.unidad_medida
    })

@app.route('/api/productos/<int:id>', methods=['PUT'])
def actualizar_producto(id):
    data = request.form
    db = request.db
    producto = db.query(Producto).filter(Producto.id == id).first()
    
    if not producto:
        return jsonify({'error': 'No encontrado'}), 404
        
    if data.get('codigo') != producto.codigo:
        if db.query(Producto).filter(Producto.codigo == data.get('codigo')).first():
            return jsonify({'error': 'El código ya está en uso'}), 400

    imagen_url = producto.imagen_url
    if 'imagen' in request.files:
        file = request.files['imagen']
        if file.filename != '':
            filename = secure_filename(file.filename)
            filepath = os.path.join('static', 'uploads', filename)
            file.save(filepath)
            imagen_url = f'/static/uploads/{filename}'

    producto.codigo = data.get('codigo', producto.codigo)
    producto.descripcion = data.get('descripcion', producto.descripcion)
    producto.precio = float(data.get('precio', producto.precio))
    producto.precio_compra = float(data.get('precio_compra', producto.precio_compra))
    producto.stock = int(data.get('stock', producto.stock))
    producto.stock_minimo = int(data.get('stock_minimo', producto.stock_minimo))
    producto.categoria = data.get('categoria', producto.categoria)
    producto.imagen_url = imagen_url
    producto.tipo_producto = data.get('tipo_producto', producto.tipo_producto)
    producto.impuesto = data.get('impuesto', producto.impuesto)
    producto.unidad_medida = data.get('unidad_medida', producto.unidad_medida)
    
    db.commit()
    return jsonify({'mensaje': 'Producto actualizado'})

@app.route('/api/productos/<int:id>', methods=['DELETE'])
def eliminar_producto(id):
    db = request.db
    producto = db.query(Producto).filter(Producto.id == id).first()
    if not producto:
        return jsonify({'error': 'No encontrado'}), 404
        
    db.delete(producto)
    db.commit()
    return jsonify({'mensaje': 'Producto eliminado'})

@app.route('/api/categorias', methods=['GET'])
def get_categorias():
    db = request.db
    cats = db.query(Categoria).all()
    return jsonify([{'id': c.id, 'nombre': c.nombre, 'departamento': c.departamento} for c in cats])

@app.route('/api/categorias/<int:id>', methods=['GET'])
def get_categoria(id):
    db = request.db
    c = db.query(Categoria).filter(Categoria.id == id).first()
    if not c: return jsonify({'error': 'No encontrada'}), 404
    return jsonify({'id': c.id, 'nombre': c.nombre, 'departamento': c.departamento})

@app.route('/api/categorias', methods=['POST'])
def crear_categoria():
    data = request.json
    db = request.db
    if db.query(Categoria).filter(Categoria.nombre == data.get('nombre')).first():
        return jsonify({'error': 'La categoría ya existe'}), 400
    nueva = Categoria(nombre=data.get('nombre'), departamento=data.get('departamento', ''))
    db.add(nueva)
    db.commit()
    return jsonify({'mensaje': 'Categoría creada', 'id': nueva.id})

@app.route('/api/categorias/<int:id>', methods=['PUT'])
def actualizar_categoria(id):
    data = request.json
    db = request.db
    cat = db.query(Categoria).filter(Categoria.id == id).first()
    if not cat: return jsonify({'error': 'No encontrada'}), 404
    
    if data.get('nombre') != cat.nombre:
        if db.query(Categoria).filter(Categoria.nombre == data.get('nombre')).first():
            return jsonify({'error': 'El nombre ya está en uso'}), 400
            
    cat.nombre = data.get('nombre', cat.nombre)
    cat.departamento = data.get('departamento', cat.departamento)
    db.commit()
    return jsonify({'mensaje': 'Categoría actualizada'})

@app.route('/api/categorias/<int:id>', methods=['DELETE'])
def eliminar_categoria(id):
    db = request.db
    cat = db.query(Categoria).filter(Categoria.id == id).first()
    if not cat: return jsonify({'error': 'No encontrada'}), 404
    db.delete(cat)
    db.commit()
    return jsonify({'mensaje': 'Categoría eliminada'})

@app.route('/api/proveedores', methods=['GET'])
def get_proveedores():
    db = request.db
    provs = db.query(Proveedor).all()
    return jsonify([{
        'id': p.id, 'nombre': p.nombre, 'rtn': p.rtn,
        'contacto': p.contacto, 'telefono': p.telefono,
        'email': p.email, 'direccion': p.direccion,
        'tipo_pago': p.tipo_pago, 'dias_credito': p.dias_credito
    } for p in provs])

@app.route('/api/proveedores/<int:id>', methods=['GET'])
def get_proveedor(id):
    db = request.db
    p = db.query(Proveedor).filter(Proveedor.id == id).first()
    if not p: return jsonify({'error': 'No encontrado'}), 404
    return jsonify({
        'id': p.id, 'nombre': p.nombre, 'rtn': p.rtn,
        'contacto': p.contacto, 'telefono': p.telefono,
        'email': p.email, 'direccion': p.direccion,
        'tipo_pago': p.tipo_pago, 'dias_credito': p.dias_credito
    })

@app.route('/api/proveedores', methods=['POST'])
def crear_proveedor():
    data = request.json
    db = request.db
    nuevo = Proveedor(
        nombre=data.get('nombre'),
        rtn=data.get('rtn', ''),
        contacto=data.get('contacto', ''),
        telefono=data.get('telefono', ''),
        email=data.get('email', ''),
        direccion=data.get('direccion', ''),
        tipo_pago=data.get('tipo_pago', 'Contado'),
        dias_credito=int(data.get('dias_credito', 0))
    )
    db.add(nuevo)
    db.commit()
    return jsonify({'mensaje': 'Proveedor creado', 'id': nuevo.id})

@app.route('/api/proveedores/<int:id>', methods=['PUT'])
def actualizar_proveedor(id):
    data = request.json
    db = request.db
    p = db.query(Proveedor).filter(Proveedor.id == id).first()
    if not p: return jsonify({'error': 'No encontrado'}), 404
    
    p.nombre = data.get('nombre', p.nombre)
    p.rtn = data.get('rtn', p.rtn)
    p.contacto = data.get('contacto', p.contacto)
    p.telefono = data.get('telefono', p.telefono)
    p.email = data.get('email', p.email)
    p.direccion = data.get('direccion', p.direccion)
    p.tipo_pago = data.get('tipo_pago', p.tipo_pago)
    p.dias_credito = int(data.get('dias_credito', p.dias_credito))
    db.commit()
    return jsonify({'mensaje': 'Proveedor actualizado'})

@app.route('/api/proveedores/<int:id>', methods=['DELETE'])
def eliminar_proveedor(id):
    db = request.db
    p = db.query(Proveedor).filter(Proveedor.id == id).first()
    if not p: return jsonify({'error': 'No encontrado'}), 404
    db.delete(p)
    db.commit()
    return jsonify({'mensaje': 'Proveedor eliminado'})

@app.route('/api/recepcion', methods=['POST'])
def crear_recepcion():
    data = request.json
    db = request.db
    # Create Reception
    recepcion = Recepcion(
        num_factura=data.get('num_factura', ''),
        tipo_movimiento=data.get('tipo_movimiento', 'Entrada'),
        proveedor_id=data.get('proveedor_id'),
        sucursal_id=1, # Default SUCURSAL MATRIZ
        comentarios=data.get('comentarios', ''),
        subtotal=data.get('subtotal', 0.0),
        impuesto=data.get('impuesto', 0.0),
        total=data.get('total', 0.0),
        generar_cxp=1 if data.get('generar_cxp') else 0
    )
    db.add(recepcion)
    db.flush() # to get recepcion.id
    
    # Create details and update stock
    for item in data.get('productos', []):
        det = DetalleRecepcion(
            recepcion_id=recepcion.id,
            producto_id=item['id'],
            cantidad=item['cantidad'],
            lote=item.get('lote', ''),
            caducidad=datetime.datetime.strptime(item['caducidad'], "%Y-%m-%d") if item.get('caducidad') else None,
            costo_unitario=item['costo_unitario'],
            subtotal=item['subtotal']
        )
        db.add(det)
        
        # Update stock and purchase price
        prod = db.query(Producto).filter(Producto.id == item['id']).first()
        if prod:
            prod.stock += int(item['cantidad'])
            prod.precio_compra = float(item['costo_unitario'])
            
    # Create Cuentas por Pagar if checked
    if recepcion.generar_cxp == 1 and recepcion.proveedor_id:
        prov = db.query(Proveedor).filter(Proveedor.id == recepcion.proveedor_id).first()
        dias_credito = prov.dias_credito if prov else 0
        vencimiento = datetime.datetime.utcnow() + datetime.timedelta(days=dias_credito)
        cxp = CuentaPorPagar(
            proveedor_id=recepcion.proveedor_id,
            recepcion_id=recepcion.id,
            fecha_vencimiento=vencimiento,
            monto_total=recepcion.total,
            saldo_pendiente=recepcion.total,
            estado="Pendiente"
        )
        db.add(cxp)
        
    db.commit()
    return jsonify({'mensaje': 'Recepción completada', 'id': recepcion.id})

@app.route('/api/ventas', methods=['POST'])
def registrar_venta():
    data = request.json
    detalles_data = data.get('detalles', [])
    pagos_data = data.get('pagos', [])
    
    if not detalles_data:
        return jsonify({'error': 'La venta no tiene productos'}), 400
    
    db = request.db
    user_id = session.get('user_id')
    turno_activo = None
    if user_id:
        turno_activo = db.query(Turno).filter(Turno.usuario_id == user_id, Turno.estado == 'Abierto').first()
    turno_id = turno_activo.id if turno_activo else None

    total_venta = 0
    cliente_id = data.get('cliente_id')
    cliente_nombre = 'Cliente de Mostrador'
    if cliente_id:
        cli = db.query(Cliente).filter(Cliente.id == cliente_id).first()
        if cli:
            cliente_nombre = cli.nombre

    nueva_venta = Venta(
        total=0,
        turno_id=turno_id,
        cliente_nombre=cliente_nombre,
        cliente_id=cliente_id,
        vendedor=data.get('vendedor', session.get('user_name', '')),
        estado=data.get('estado', 'Facturado'),
        tipo=data.get('tipo', 'Factura')
    )
    db.add(nueva_venta)
    db.flush()
    nueva_venta.numero = f"{'FAC' if nueva_venta.tipo == 'Factura' else 'COT'}-{nueva_venta.id:06d}"
    
    descuento_cupon = float(data.get('descuento_cupon', 0))
    puntos_descuento = float(data.get('puntos_descuento', 0))
    
    for item in detalles_data:
        prod = db.query(Producto).filter(Producto.codigo == item['codigo']).first()
        if prod:
            dto_item = float(item.get('descuento', 0))
            precio_final = prod.precio * (1 - dto_item / 100)
            subtotal = precio_final * item['cantidad']
            total_venta += subtotal
            detalle = DetalleVenta(
                venta_id=nueva_venta.id,
                producto_id=prod.id,
                cantidad=item['cantidad'],
                precio_unitario=precio_final,
                subtotal=subtotal
            )
            db.add(detalle)
            if nueva_venta.tipo == 'Factura':
                prod.stock -= item['cantidad']
    
    total_final = max(0, total_venta - descuento_cupon - puntos_descuento)
    nueva_venta.total = total_final
    
    total_pagado = 0
    if not pagos_data:
        pagos_data = [{'metodo': 'Efectivo', 'monto': total_final}]
        
    es_credito = False
    for p_data in pagos_data:
        monto_pago = float(p_data.get('monto', 0))
        total_pagado += monto_pago
        pago = PagoVenta(
            venta_id=nueva_venta.id,
            metodo_pago=p_data.get('metodo', 'Efectivo'),
            monto=monto_pago,
            referencia=p_data.get('referencia', '')
        )
        db.add(pago)
        
        if p_data.get('metodo') == 'Crédito Tienda':
            es_credito = True
        
        if monto_pago > 0 and nueva_venta.tipo == 'Factura' and p_data.get('metodo') != 'Crédito Tienda':
            mov = MovimientoCaja(
                turno_id=turno_id,
                tipo="Entrada", concepto="Venta",
                monto=monto_pago, referencia=f"Venta #{nueva_venta.id}",
                comentarios=f"Venta registrada desde POS",
                metodo=p_data.get('metodo', 'Efectivo')
            )
            db.add(mov)

    # Si es crédito tienda, crear CxC
    if es_credito and cliente_id and total_final > 0:
        cli = db.query(Cliente).filter(Cliente.id == cliente_id).first()
        dias = cli.dias_credito if cli else 15
        venc = datetime.datetime.utcnow() + datetime.timedelta(days=dias)
        cxc = CuentaPorCobrar(
            cliente_id=cliente_id, venta_id=nueva_venta.id,
            monto_total=total_final, saldo_pendiente=total_final,
            fecha_vencimiento=venc
        )
        db.add(cxc)
        if cli:
            cli.saldo_pendiente = (cli.saldo_pendiente or 0) + total_final

    # Acumular puntos lealtad
    if cliente_id and nueva_venta.tipo == 'Factura':
        prog = db.query(ProgramaLealtad).filter(ProgramaLealtad.activo == 1).first()
        if prog and prog.moneda_por_punto > 0:
            puntos = int(total_venta / prog.moneda_por_punto)
            if puntos > 0:
                cli = db.query(Cliente).filter(Cliente.id == cliente_id).first()
                if cli:
                    cli.puntos_acumulados = (cli.puntos_acumulados or 0) + puntos

    db.commit()

    return jsonify({'mensaje': 'Venta registrada con éxito', 'venta_id': nueva_venta.id, 'total': total_final, 'pagado': total_pagado, 'es_credito': es_credito})

# --- API: Facturar (cotizaciones) ---

@app.route('/api/ventas/cotizaciones', methods=['GET'])
@login_required
def listar_cotizaciones():
    db = request.db
    search = request.args.get('search', '').strip()
    query = db.query(Venta).filter(Venta.estado == 'Cotización')
    if search:
        query = query.filter(
            or_(
                Venta.numero.ilike(f'%{search}%'),
                Venta.cliente_nombre.ilike(f'%{search}%')
            )
        )
    ventas = query.order_by(Venta.fecha.desc()).all()
    return jsonify([{
        'id': v.id,
        'numero': v.numero or f'COT-{v.id:06d}',
        'fecha': v.fecha.isoformat() if v.fecha else None,
        'total': v.total,
        'cliente_nombre': v.cliente_nombre or 'Cliente de Mostrador',
        'vendedor': v.vendedor or '',
        'notas': v.notas or ''
    } for v in ventas])

@app.route('/api/ventas/<int:venta_id>/detalles', methods=['GET'])
@login_required
def venta_detalles(venta_id):
    db = request.db
    v = db.query(Venta).filter(Venta.id == venta_id).first()
    if not v:
        return jsonify({'error': 'Venta no encontrada'}), 404
    return jsonify({
        'id': v.id,
        'numero': v.numero or f'COT-{v.id:06d}',
        'fecha': v.fecha.isoformat() if v.fecha else None,
        'total': v.total,
        'cliente_nombre': v.cliente_nombre or 'Cliente de Mostrador',
        'estado': v.estado,
        'tipo': v.tipo,
        'vendedor': v.vendedor or '',
        'notas': v.notas or '',
        'detalles': [{
            'id': d.id,
            'producto_codigo': d.producto.codigo if d.producto else '',
            'producto_descripcion': d.producto.descripcion if d.producto else 'Producto eliminado',
            'cantidad': d.cantidad,
            'precio_unitario': d.precio_unitario,
            'subtotal': d.subtotal
        } for d in v.detalles]
    })

@app.route('/api/ventas/<int:venta_id>/facturar', methods=['POST'])
@login_required
def facturar_venta(venta_id):
    db = request.db
    v = db.query(Venta).filter(Venta.id == venta_id, Venta.estado == 'Cotización').first()
    if not v:
        return jsonify({'error': 'Cotización no encontrada o ya fue facturada'}), 404
    v.estado = 'Facturado'
    v.tipo = 'Factura'
    v.numero = f"FAC-{v.id:06d}"
    db.commit()
    return jsonify({'mensaje': f'Cotización {v.numero} facturada con éxito', 'venta_id': v.id})

# --- API: Movimientos de Caja ---

@app.route('/api/caja/movimientos', methods=['GET'])
def get_movimientos_caja():
    db = request.db
    movs = db.query(MovimientoCaja).order_by(MovimientoCaja.fecha.desc()).limit(50).all()
    total_entradas = db.query(MovimientoCaja).filter(MovimientoCaja.tipo == "Entrada").with_entities(db.func.sum(MovimientoCaja.monto)).scalar() or 0
    total_salidas = db.query(MovimientoCaja).filter(MovimientoCaja.tipo == "Salida").with_entities(db.func.sum(MovimientoCaja.monto)).scalar() or 0
    return jsonify({
        'movimientos': [{
            'id': m.id, 'tipo': m.tipo, 'concepto': m.concepto,
            'monto': m.monto, 'referencia': m.referencia or '',
            'comentarios': m.comentarios or '', 'metodo': m.metodo,
            'fecha': m.fecha.isoformat() if m.fecha else '',
            'usuario': m.usuario
        } for m in movs],
        'total_entradas': total_entradas,
        'total_salidas': total_salidas,
        'saldo': total_entradas - total_salidas
    })

@app.route('/api/caja/movimientos', methods=['POST'])
def crear_movimiento_caja():
    data = request.json
    db = request.db
    user_id = session.get('user_id')
    turno_id = None
    if user_id:
        turno_activo = db.query(Turno).filter(Turno.usuario_id == user_id, Turno.estado == 'Abierto').first()
        if turno_activo:
            turno_id = turno_activo.id

    mov = MovimientoCaja(
        turno_id=turno_id,
        tipo=data.get('tipo', 'Salida'),
        concepto=data.get('concepto', 'Otros'),
        monto=float(data.get('monto', 0)),
        referencia=data.get('referencia', ''),
        comentarios=data.get('comentarios', ''),
        metodo=data.get('metodo', 'Efectivo')
    )
    db.add(mov)
    db.commit()
    return jsonify({'mensaje': 'Movimiento registrado', 'id': mov.id})

# --- API: Turnos ---

def generar_corte(db, turno):
    movimientos = db.query(MovimientoCaja).filter(MovimientoCaja.turno_id == turno.id).all()
    entradas_efectivo = sum(m.monto for m in movimientos if m.tipo == 'Entrada' and m.metodo == 'Efectivo')
    salidas_efectivo = sum(m.monto for m in movimientos if m.tipo == 'Salida' and m.metodo == 'Efectivo')
    entradas_tarjeta = sum(m.monto for m in movimientos if m.tipo == 'Entrada' and m.metodo == 'Tarjeta')
    salidas_tarjeta = sum(m.monto for m in movimientos if m.tipo == 'Salida' and m.metodo == 'Tarjeta')
    
    efectivo_esperado = turno.fondo_inicial + entradas_efectivo - salidas_efectivo
    tarjeta_esperada = entradas_tarjeta - salidas_tarjeta
    
    dif_efectivo = (turno.efectivo_declarado - efectivo_esperado) if turno.efectivo_declarado is not None else 0
    dif_tarjeta = (turno.tarjeta_declarado - tarjeta_esperada) if turno.tarjeta_declarado is not None else 0
    
    return {
        'fondo_inicial': turno.fondo_inicial,
        'efectivo_esperado': efectivo_esperado,
        'tarjeta_esperada': tarjeta_esperada,
        'efectivo_declarado': turno.efectivo_declarado,
        'tarjeta_declarado': turno.tarjeta_declarado,
        'diferencia_efectivo': dif_efectivo,
        'diferencia_tarjeta': dif_tarjeta,
        'entradas_efectivo': entradas_efectivo,
        'salidas_efectivo': salidas_efectivo,
        'entradas_tarjeta': entradas_tarjeta,
        'salidas_tarjeta': salidas_tarjeta
    }

@app.route('/api/turnos/estado', methods=['GET'])
@login_required
def estado_turno():
    db = request.db
    user_id = session.get('user_id')
    turno = db.query(Turno).filter(Turno.usuario_id == user_id, Turno.estado == 'Abierto').first()
    if turno:
        return jsonify({'abierto': True, 'turno_id': turno.id, 'fecha_apertura': turno.fecha_apertura.isoformat()})
    return jsonify({'abierto': False})

@app.route('/api/turnos/abrir', methods=['POST'])
@login_required
def abrir_turno():
    data = request.json
    db = request.db
    user_id = session.get('user_id')
    turno_existente = db.query(Turno).filter(Turno.usuario_id == user_id, Turno.estado == 'Abierto').first()
    if turno_existente:
        return jsonify({'error': 'Ya tienes un turno abierto'}), 400
    
    nuevo_turno = Turno(
        usuario_id=user_id,
        fondo_inicial=float(data.get('fondo_inicial', 0.0))
    )
    db.add(nuevo_turno)
    db.commit()
    return jsonify({'mensaje': 'Turno abierto exitosamente', 'turno_id': nuevo_turno.id})

@app.route('/api/turnos/corte-x', methods=['GET'])
@login_required
def corte_x():
    db = request.db
    user_id = session.get('user_id')
    turno = db.query(Turno).filter(Turno.usuario_id == user_id, Turno.estado == 'Abierto').first()
    if not turno:
        return jsonify({'error': 'No tienes un turno abierto'}), 400
    
    return jsonify(generar_corte(db, turno))

@app.route('/api/turnos/cerrar', methods=['POST'])
@login_required
def cerrar_turno():
    data = request.json
    db = request.db
    user_id = session.get('user_id')
    turno = db.query(Turno).filter(Turno.usuario_id == user_id, Turno.estado == 'Abierto').first()
    if not turno:
        return jsonify({'error': 'No tienes un turno abierto'}), 400
    
    turno.efectivo_declarado = float(data.get('efectivo_declarado', 0.0))
    turno.tarjeta_declarado = float(data.get('tarjeta_declarado', 0.0))
    turno.otros_declarado = float(data.get('otros_declarado', 0.0))
    turno.fecha_cierre = datetime.datetime.utcnow()
    turno.estado = 'Cerrado'
    
    corte_data = generar_corte(db, turno)
    db.commit()
    return jsonify({'mensaje': 'Turno cerrado', 'corte': corte_data})

@app.route('/api/caja/resumen', methods=['GET'])
def resumen_caja():
    db = request.db
    total_entradas = db.query(MovimientoCaja).filter(MovimientoCaja.tipo == "Entrada").with_entities(db.func.sum(MovimientoCaja.monto)).scalar() or 0
    total_salidas = db.query(MovimientoCaja).filter(MovimientoCaja.tipo == "Salida").with_entities(db.func.sum(MovimientoCaja.monto)).scalar() or 0
    ventas_hoy = db.query(Venta).filter(db.func.date(Venta.fecha) == db.func.current_date()).count()
    total_ventas_hoy = db.query(Venta).filter(db.func.date(Venta.fecha) == db.func.current_date()).with_entities(db.func.sum(Venta.total)).scalar() or 0
    return jsonify({
        'total_entradas': total_entradas,
        'total_salidas': total_salidas,
        'saldo_actual': total_entradas - total_salidas,
        'ventas_hoy': ventas_hoy,
        'total_ventas_hoy': total_ventas_hoy
    })

@app.route('/api/config/notas-cotizacion', methods=['GET', 'POST'])
@login_required
def api_notas_cotizacion():
    db = request.db
    if request.method == 'POST':
        data = request.get_json()
        set_config(db, 'notas_cotizacion', data.get('notas', ''))
        return jsonify({'ok': True})
    return jsonify({'notas': get_config(db, 'notas_cotizacion', '')})

@app.route('/api/config/notas-factura', methods=['GET', 'POST'])
@login_required
def api_notas_factura():
    db = request.db
    if request.method == 'POST':
        data = request.get_json()
        set_config(db, 'notas_factura', data.get('notas', ''))
        return jsonify({'ok': True})
    return jsonify({'notas': get_config(db, 'notas_factura', '')})

@app.route('/api/config/notas-devolucion', methods=['GET', 'POST'])
@login_required
def api_notas_devolucion():
    db = request.db
    if request.method == 'POST':
        data = request.get_json()
        set_config(db, 'notas_devolucion', data.get('notas', ''))
        return jsonify({'ok': True})
    return jsonify({'notas': get_config(db, 'notas_devolucion', '')})

@app.route('/api/config/notas-devolucion-ne', methods=['GET', 'POST'])
@login_required
def api_notas_devolucion_ne():
    db = request.db
    if request.method == 'POST':
        data = request.get_json()
        set_config(db, 'notas_devolucion_ne', data.get('notas', ''))
        return jsonify({'ok': True})
    return jsonify({'notas': get_config(db, 'notas_devolucion_ne', '')})


# --- API: Compras / CxP ---

@app.route('/api/compras/cxp', methods=['GET'])
@login_required
def api_cxp_list():
    db = request.db
    estado = request.args.get('estado', '')
    proveedor_id = request.args.get('proveedor_id', type=int)
    q = db.query(CuentaPorPagar)
    if estado:
        q = q.filter(CuentaPorPagar.estado == estado)
    if proveedor_id:
        q = q.filter(CuentaPorPagar.proveedor_id == proveedor_id)
    q = q.order_by(CuentaPorPagar.fecha_vencimiento.asc())
    return jsonify([{
        'id': c.id,
        'proveedor': c.proveedor.nombre if c.proveedor else 'N/A',
        'proveedor_id': c.proveedor_id,
        'recepcion_id': c.recepcion_id,
        'fecha_emision': c.fecha_emision.isoformat() if c.fecha_emision else '',
        'fecha_vencimiento': c.fecha_vencimiento.isoformat() if c.fecha_vencimiento else '',
        'monto_total': c.monto_total,
        'saldo_pendiente': c.saldo_pendiente,
        'estado': c.estado,
        'dias_restantes': (c.fecha_vencimiento - datetime.datetime.utcnow()).days if c.fecha_vencimiento else 0
    } for c in q.all()])

@app.route('/api/compras/cxp/<int:cxp_id>/pagar', methods=['POST'])
@login_required
def api_cxp_pagar(cxp_id):
    db = request.db
    cxp = db.query(CuentaPorPagar).filter(CuentaPorPagar.id == cxp_id).first()
    if not cxp:
        return jsonify({'error': 'CxP no encontrada'}), 404
    data = request.json
    monto = float(data.get('monto', cxp.saldo_pendiente))
    if monto <= 0 or monto > cxp.saldo_pendiente:
        return jsonify({'error': 'Monto inválido'}), 400
    cxp.saldo_pendiente -= monto
    if cxp.saldo_pendiente <= 0.01:
        cxp.estado = 'Pagado'
        cxp.saldo_pendiente = 0
    else:
        cxp.estado = 'Parcial'
    mov = MovimientoCaja(
        tipo='Salida', concepto='Pago Proveedor',
        monto=monto, referencia=data.get('referencia', 'Pago CxP #'+str(cxp.id)),
        comentarios=f'Pago a {cxp.proveedor.nombre if cxp.proveedor else ""}',
        metodo=data.get('metodo', 'Efectivo')
    )
    db.add(mov)
    db.commit()
    return jsonify({'mensaje': 'Pago registrado', 'saldo': cxp.saldo_pendiente, 'estado': cxp.estado})

@app.route('/api/compras/proveedores', methods=['GET'])
@login_required
def api_proveedores_list():
    db = request.db
    provs = db.query(Proveedor).order_by(Proveedor.nombre).all()
    return jsonify([{
        'id': p.id, 'nombre': p.nombre, 'rtn': p.rtn or '',
        'telefono': p.telefono or '', 'contacto': p.contacto or '',
        'dias_credito': p.dias_credito
    } for p in provs])

# --- API: Compras / Historial Recepciones ---

@app.route('/api/compras/recepciones', methods=['GET'])
@login_required
def api_recepciones_list():
    db = request.db
    proveedor_id = request.args.get('proveedor_id', type=int)
    desde = request.args.get('desde')
    hasta = request.args.get('hasta')
    q = db.query(Recepcion)
    if proveedor_id:
        q = q.filter(Recepcion.proveedor_id == proveedor_id)
    if desde:
        q = q.filter(Recepcion.fecha >= desde)
    if hasta:
        q = q.filter(Recepcion.fecha <= hasta + ' 23:59:59')
    q = q.order_by(Recepcion.fecha.desc()).limit(100)
    return jsonify([{
        'id': r.id,
        'fecha': r.fecha.isoformat() if r.fecha else '',
        'num_factura': r.num_factura or '',
        'proveedor': r.proveedor.nombre if r.proveedor else 'N/A',
        'proveedor_id': r.proveedor_id,
        'total': r.total,
        'comentarios': r.comentarios or '',
        'generar_cxp': r.generar_cxp,
        'detalles': [{
            'producto': d.producto.descripcion if d.producto else '',
            'cantidad': d.cantidad,
            'costo_unitario': d.costo_unitario,
            'subtotal': d.subtotal
        } for d in r.detalles]
    } for r in q.all()])


# --- API: Órdenes de Compra ---

@app.route('/api/compras/ordenes', methods=['GET'])
@login_required
def api_ordenes_list():
    db = request.db
    estado = request.args.get('estado', '')
    proveedor_id = request.args.get('proveedor_id', type=int)
    q = db.query(OrdenCompra)
    if estado:
        q = q.filter(OrdenCompra.estado == estado)
    if proveedor_id:
        q = q.filter(OrdenCompra.proveedor_id == proveedor_id)
    q = q.order_by(OrdenCompra.fecha.desc()).limit(100)
    return jsonify([{
        'id': o.id,
        'numero': o.numero or f'OC-{o.id:06d}',
        'fecha': o.fecha.isoformat() if o.fecha else '',
        'proveedor': o.proveedor.nombre if o.proveedor else 'N/A',
        'proveedor_id': o.proveedor_id,
        'estado': o.estado,
        'total': o.total,
        'fecha_entrega': o.fecha_entrega.isoformat() if o.fecha_entrega else ''
    } for o in q.all()])

@app.route('/api/compras/ordenes', methods=['POST'])
@login_required
def api_ordenes_create():
    db = request.db
    data = request.json
    orden = OrdenCompra(
        proveedor_id=data.get('proveedor_id'),
        estado='Borrador',
        fecha_entrega=datetime.datetime.strptime(data['fecha_entrega'], '%Y-%m-%d').date() if data.get('fecha_entrega') else None,
        notas=data.get('notas', ''),
        subtotal=0, impuesto=0, descuento_global=0, total=0
    )
    db.add(orden)
    db.flush()
    orden.numero = f"OC-{orden.id:06d}"
    total = 0
    for item in data.get('detalles', []):
        prod = db.query(Producto).filter(Producto.id == item['producto_id']).first()
        if not prod:
            continue
        cant = int(item.get('cantidad', 1))
        costo = float(item.get('costo_unitario', prod.precio_compra or 0))
        dto = float(item.get('descuento', 0))
        subtotal = cant * costo * (1 - dto / 100)
        total += subtotal
        det = DetalleOrdenCompra(
            orden_id=orden.id, producto_id=prod.id,
            cantidad=cant, costo_unitario=costo,
            descuento=dto, subtotal=subtotal
        )
        db.add(det)
    orden.subtotal = total
    orden.total = total
    db.commit()
    return jsonify({'mensaje': 'Orden creada', 'id': orden.id, 'numero': orden.numero})

@app.route('/api/compras/ordenes/<int:orden_id>', methods=['GET'])
@login_required
def api_ordenes_get(orden_id):
    db = request.db
    o = db.query(OrdenCompra).filter(OrdenCompra.id == orden_id).first()
    if not o:
        return jsonify({'error': 'Orden no encontrada'}), 404
    return jsonify({
        'id': o.id, 'numero': o.numero,
        'fecha': o.fecha.isoformat() if o.fecha else '',
        'proveedor_id': o.proveedor_id,
        'proveedor': o.proveedor.nombre if o.proveedor else 'N/A',
        'estado': o.estado,
        'fecha_entrega': o.fecha_entrega.isoformat() if o.fecha_entrega else '',
        'notas': o.notas or '',
        'subtotal': o.subtotal, 'impuesto': o.impuesto,
        'descuento_global': o.descuento_global, 'total': o.total,
        'detalles': [{
            'id': d.id, 'producto_id': d.producto_id,
            'producto': d.producto.descripcion if d.producto else '',
            'codigo': d.producto.codigo if d.producto else '',
            'cantidad': d.cantidad, 'costo_unitario': d.costo_unitario,
            'descuento': d.descuento, 'subtotal': d.subtotal
        } for d in o.detalles]
    })

@app.route('/api/compras/ordenes/<int:orden_id>/confirmar', methods=['POST'])
@login_required
def api_ordenes_confirmar(orden_id):
    db = request.db
    o = db.query(OrdenCompra).filter(OrdenCompra.id == orden_id).first()
    if not o:
        return jsonify({'error': 'Orden no encontrada'}), 404
    if o.estado != 'Borrador':
        return jsonify({'error': 'Solo se pueden confirmar órdenes en borrador'}), 400
    o.estado = 'Confirmado'
    db.commit()
    return jsonify({'mensaje': 'Orden confirmada', 'estado': o.estado})

@app.route('/api/compras/ordenes/<int:orden_id>/recibir', methods=['POST'])
@login_required
def api_ordenes_recibir(orden_id):
    db = request.db
    o = db.query(OrdenCompra).filter(OrdenCompra.id == orden_id).first()
    if not o:
        return jsonify({'error': 'Orden no encontrada'}), 404
    if o.estado not in ('Confirmado', 'Borrador'):
        return jsonify({'error': 'La orden no se puede recibir'}), 400
    data = request.json or {}
    # Crear recepción automática
    rec = Recepcion(
        proveedor_id=o.proveedor_id,
        num_factura=data.get('num_factura', o.numero),
        tipo_movimiento='Entrada',
        comentarios=f'Recepción automática de {o.numero}',
        subtotal=o.subtotal, impuesto=o.impuesto,
        descuento=o.descuento_global, total=o.total,
        generar_cxp=1 if data.get('generar_cxp', 1) else 0
    )
    db.add(rec)
    db.flush()
    for det in o.detalles:
        drec = DetalleRecepcion(
            recepcion_id=rec.id, producto_id=det.producto_id,
            cantidad=det.cantidad, costo_unitario=det.costo_unitario,
            subtotal=det.subtotal
        )
        db.add(drec)
        prod = db.query(Producto).filter(Producto.id == det.producto_id).first()
        if prod:
            prod.stock = (prod.stock or 0) + det.cantidad
            prod.precio_compra = det.costo_unitario
    # Crear CxP si aplica
    if rec.generar_cxp and o.proveedor_id:
        prov = db.query(Proveedor).filter(Proveedor.id == o.proveedor_id).first()
        dias_credito = prov.dias_credito if prov else 0
        vencimiento = datetime.datetime.utcnow() + datetime.timedelta(days=dias_credito)
        cxp = CuentaPorPagar(
            proveedor_id=o.proveedor_id, recepcion_id=rec.id,
            fecha_vencimiento=vencimiento, monto_total=o.total,
            saldo_pendiente=o.total, estado='Pendiente'
        )
        db.add(cxp)
    o.estado = 'Recibido'
    db.commit()
    return jsonify({'mensaje': 'Orden recibida', 'recepcion_id': rec.id})

@app.route('/api/compras/ordenes/<int:orden_id>/cancelar', methods=['POST'])
@login_required
def api_ordenes_cancelar(orden_id):
    db = request.db
    o = db.query(OrdenCompra).filter(OrdenCompra.id == orden_id).first()
    if not o:
        return jsonify({'error': 'Orden no encontrada'}), 404
    if o.estado in ('Recibido', 'Cancelado'):
        return jsonify({'error': 'No se puede cancelar una orden recibida o ya cancelada'}), 400
    o.estado = 'Cancelado'
    db.commit()
    return jsonify({'mensaje': 'Orden cancelada', 'estado': o.estado})

@app.route('/api/compras/ordenes/<int:orden_id>', methods=['PUT'])
@login_required
def api_ordenes_update(orden_id):
    db = request.db
    o = db.query(OrdenCompra).filter(OrdenCompra.id == orden_id).first()
    if not o:
        return jsonify({'error': 'Orden no encontrada'}), 404
    if o.estado != 'Borrador':
        return jsonify({'error': 'Solo se pueden editar órdenes en borrador'}), 400
    data = request.json
    o.proveedor_id = data.get('proveedor_id', o.proveedor_id)
    if data.get('fecha_entrega'):
        o.fecha_entrega = datetime.datetime.strptime(data['fecha_entrega'], '%Y-%m-%d').date()
    o.notas = data.get('notas', o.notas)
    # Eliminar detalles anteriores y recrear
    for d in o.detalles:
        db.delete(d)
    total = 0
    for item in data.get('detalles', []):
        prod = db.query(Producto).filter(Producto.id == item['producto_id']).first()
        if not prod:
            continue
        cant = int(item.get('cantidad', 1))
        costo = float(item.get('costo_unitario', prod.precio_compra or 0))
        dto = float(item.get('descuento', 0))
        subtotal = cant * costo * (1 - dto / 100)
        total += subtotal
        det = DetalleOrdenCompra(
            orden_id=o.id, producto_id=prod.id,
            cantidad=cant, costo_unitario=costo,
            descuento=dto, subtotal=subtotal
        )
        db.add(det)
    o.subtotal = total
    o.total = total
    db.commit()
    return jsonify({'mensaje': 'Orden actualizada', 'id': o.id})


# =============================================================================
# CLIENTES API
# =============================================================================
@app.route('/api/clientes', methods=['GET'])
@login_required
def listar_clientes():
    db = request.db
    query = request.args.get('q', '').strip()
    if query:
        clientes = db.query(Cliente).filter(
            (Cliente.nombre.ilike(f'%{query}%')) | (Cliente.rtn.ilike(f'%{query}%')) | (Cliente.telefono.ilike(f'%{query}%'))
        ).order_by(Cliente.nombre).limit(50).all()
    else:
        clientes = db.query(Cliente).filter(Cliente.activo == 1).order_by(Cliente.nombre).all()
    return jsonify([{
        'id': c.id, 'nombre': c.nombre, 'rtn': c.rtn, 'telefono': c.telefono,
        'email': c.email, 'direccion': c.direccion, 'tipo': c.tipo,
        'limite_credito': c.limite_credito, 'dias_credito': c.dias_credito,
        'saldo_pendiente': c.saldo_pendiente, 'puntos_acumulados': c.puntos_acumulados,
        'fecha_registro': c.fecha_registro.isoformat() if c.fecha_registro else None
    } for c in clientes])

@app.route('/api/clientes/<int:id>', methods=['GET'])
@login_required
def get_cliente(id):
    db = request.db
    c = db.query(Cliente).filter(Cliente.id == id).first()
    if not c:
        return jsonify({'error': 'Cliente no encontrado'}), 404
    return jsonify({
        'id': c.id, 'nombre': c.nombre, 'rtn': c.rtn, 'telefono': c.telefono,
        'email': c.email, 'direccion': c.direccion, 'tipo': c.tipo,
        'limite_credito': c.limite_credito, 'dias_credito': c.dias_credito,
        'saldo_pendiente': c.saldo_pendiente, 'puntos_acumulados': c.puntos_acumulados,
        'fecha_registro': c.fecha_registro.isoformat() if c.fecha_registro else None
    })

@app.route('/api/clientes', methods=['POST'])
@login_required
def crear_cliente():
    db = request.db
    data = request.json
    c = Cliente(
        nombre=data['nombre'],
        rtn=data.get('rtn', ''),
        telefono=data.get('telefono', ''),
        email=data.get('email', ''),
        direccion=data.get('direccion', ''),
        tipo=data.get('tipo', 'Minorista'),
        limite_credito=float(data.get('limite_credito', 0)),
        dias_credito=int(data.get('dias_credito', 0))
    )
    db.add(c)
    db.commit()
    return jsonify({'mensaje': 'Cliente creado', 'id': c.id})

@app.route('/api/clientes/<int:id>', methods=['PUT'])
@login_required
def actualizar_cliente(id):
    db = request.db
    c = db.query(Cliente).filter(Cliente.id == id).first()
    if not c:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.json
    for field in ['nombre', 'rtn', 'telefono', 'email', 'direccion', 'tipo']:
        if field in data:
            setattr(c, field, data[field])
    if 'limite_credito' in data: c.limite_credito = float(data['limite_credito'])
    if 'dias_credito' in data: c.dias_credito = int(data['dias_credito'])
    db.commit()
    return jsonify({'mensaje': 'Cliente actualizado'})

# =============================================================================
# CLIENTES TEMPLATES
# =============================================================================
@app.route('/clientes')
@login_required
def clientes_dashboard():
    db = request.db
    clientes = db.query(Cliente).filter(Cliente.activo == 1).order_by(Cliente.nombre).all()
    return render_template('clientes.html', user_name=session.get('user_name'), clientes=clientes)

@app.route('/clientes/nuevo')
@login_required
def cliente_nuevo():
    return render_template('cliente_form.html', user_name=session.get('user_name'), cliente=None)

@app.route('/clientes/<int:id>/editar')
@login_required
def cliente_editar(id):
    db = request.db
    c = db.query(Cliente).filter(Cliente.id == id).first()
    if not c:
        return redirect('/clientes')
    return render_template('cliente_form.html', user_name=session.get('user_name'), cliente=c)

# =============================================================================
# DEVOLUCIONES API
# =============================================================================
@app.route('/api/devoluciones', methods=['GET'])
@login_required
def listar_devoluciones():
    db = request.db
    devs = db.query(Devolucion).order_by(Devolucion.fecha.desc()).limit(100).all()
    return jsonify([{
        'id': d.id, 'numero': d.numero, 'venta_id': d.venta_id,
        'fecha': d.fecha.isoformat() if d.fecha else None,
        'motivo': d.motivo, 'tipo': d.tipo, 'estado': d.estado,
        'penalizacion_pct': d.penalizacion_pct, 'total_devuelto': d.total_devuelto,
        'comentarios': d.comentarios, 'usuario': d.usuario
    } for d in devs])

@app.route('/api/devoluciones', methods=['POST'])
@login_required
def crear_devolucion():
    db = request.db
    data = request.json
    venta = db.query(Venta).filter(Venta.id == data['venta_id']).first()
    if not venta:
        return jsonify({'error': 'Venta no encontrada'}), 404

    numero = f"DEV-{data['venta_id']}-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
    pen_pct = float(data.get('penalizacion_pct', 0))
    total_dev = 0.0
    detalles_data = data.get('detalles', [])

    dev = Devolucion(
        venta_id=data['venta_id'], numero=numero,
        motivo=data.get('motivo', 'Otro'), tipo=data.get('tipo', 'Devolucion'),
        estado='Completado', penalizacion_pct=pen_pct,
        reingresar_inventario=int(data.get('reingresar_inventario', 1)),
        comentarios=data.get('comentarios', ''),
        usuario=session.get('user_name', 'Cajero')
    )
    db.add(dev)
    db.flush()

    for det in detalles_data:
        subt = float(det.get('subtotal', 0))
        total_dev += subt
        dd = DetalleDevolucion(
            devolucion_id=dev.id, producto_id=int(det['producto_id']),
            cantidad=int(det.get('cantidad', 1)),
            precio_unitario=float(det.get('precio_unitario', 0)),
            subtotal=subt
        )
        db.add(dd)
        if dev.reingresar_inventario:
            prod = db.query(Producto).filter(Producto.id == dd.producto_id).first()
            if prod:
                prod.stock += dd.cantidad

    descuento_pen = total_dev * (pen_pct / 100)
    dev.total_devuelto = total_dev - descuento_pen

    venta.estado = 'Devuelto'
    db.commit()
    return jsonify({'mensaje': f'Devolución #{dev.numero} registrada', 'id': dev.id, 'total': dev.total_devuelto})

@app.route('/api/ventas/<int:id>/detalles-completos')
@login_required
def venta_detalles_completos(id):
    db = request.db
    v = db.query(Venta).filter(Venta.id == id).first()
    if not v:
        return jsonify({'error': 'No encontrada'}), 404
    return jsonify({
        'id': v.id, 'numero': v.numero, 'fecha': v.fecha.isoformat() if v.fecha else None,
        'total': v.total, 'cliente_nombre': v.cliente_nombre, 'estado': v.estado, 'tipo': v.tipo,
        'detalles': [{
            'id': d.id, 'producto_id': d.producto_id,
            'codigo': d.producto.codigo if d.producto else '',
            'descripcion': d.producto.descripcion if d.producto else '',
            'cantidad': d.cantidad, 'precio_unitario': d.precio_unitario, 'subtotal': d.subtotal
        } for d in v.detalles],
        'pagos': [{'id': p.id, 'metodo': p.metodo_pago, 'monto': p.monto, 'referencia': p.referencia} for p in v.pagos]
    })

# =============================================================================
# CXC (CUENTAS POR COBRAR)
# =============================================================================
@app.route('/api/cxc', methods=['GET'])
@login_required
def listar_cxc():
    db = request.db
    estado = request.args.get('estado', '')
    query = db.query(CuentaPorCobrar)
    if estado:
        query = query.filter(CuentaPorCobrar.estado == estado)
    cuentas = query.order_by(CuentaPorCobrar.fecha_emision.desc()).all()
    return jsonify([{
        'id': c.id, 'cliente_id': c.cliente_id,
        'cliente_nombre': c.cliente.nombre if c.cliente else 'N/A',
        'venta_id': c.venta_id,
        'fecha_emision': c.fecha_emision.isoformat() if c.fecha_emision else None,
        'fecha_vencimiento': c.fecha_vencimiento.isoformat() if c.fecha_vencimiento else None,
        'monto_total': c.monto_total, 'saldo_pendiente': c.saldo_pendiente, 'estado': c.estado
    } for c in cuentas])

@app.route('/api/cxc/<int:id>/pagar', methods=['POST'])
@login_required
def pagar_cxc(id):
    db = request.db
    cxc = db.query(CuentaPorCobrar).filter(CuentaPorCobrar.id == id).first()
    if not cxc:
        return jsonify({'error': 'No encontrada'}), 404
    data = request.json
    monto = float(data.get('monto', 0))
    if monto <= 0 or monto > cxc.saldo_pendiente:
        return jsonify({'error': 'Monto inválido'}), 400
    pago = PagoCxC(
        cxc_id=cxc.id, monto=monto,
        metodo=data.get('metodo', 'Efectivo'),
        referencia=data.get('referencia', '')
    )
    db.add(pago)
    cxc.saldo_pendiente -= monto
    cxc.estado = 'Pagado' if cxc.saldo_pendiente <= 0 else 'Parcial'
    if cxc.cliente:
        cxc.cliente.saldo_pendiente = max(0, cxc.cliente.saldo_pendiente - monto)
    # Registrar en caja
    mov = MovimientoCaja(
        turno_id=None, tipo='Entrada', concepto='Pago CxC',
        monto=monto, referencia=f"Cliente #{cxc.cliente_id}",
        comentarios=f"Pago CxC #{cxc.id} - {cxc.cliente.nombre if cxc.cliente else ''}",
        metodo=data.get('metodo', 'Efectivo'),
        usuario=session.get('user_name', 'Cajero')
    )
    db.add(mov)
    db.commit()
    return jsonify({'mensaje': f'Pago registrado: L. {monto:.2f}', 'saldo_restante': cxc.saldo_pendiente})

# =============================================================================
# PROMOCIONES
# =============================================================================
@app.route('/api/promociones', methods=['GET'])
@login_required
def listar_promociones():
    db = request.db
    solo_activas = request.args.get('activas', '0') == '1'
    query = db.query(Promocion)
    if solo_activas:
        now = datetime.datetime.utcnow()
        query = query.filter(
            Promocion.activa == 1,
            (Promocion.fecha_inicio == None) | (Promocion.fecha_inicio <= now),
            (Promocion.fecha_fin == None) | (Promocion.fecha_fin >= now)
        )
    promos = query.order_by(Promocion.prioridad.desc(), Promocion.nombre).all()
    return jsonify([{
        'id': p.id, 'nombre': p.nombre, 'tipo': p.tipo, 'descripcion': p.descripcion,
        'fecha_inicio': p.fecha_inicio.isoformat() if p.fecha_inicio else None,
        'fecha_fin': p.fecha_fin.isoformat() if p.fecha_fin else None,
        'hora_inicio': p.hora_inicio, 'hora_fin': p.hora_fin,
        'activa': p.activa, 'prioridad': p.prioridad,
        'reglas': [{
            'id': r.id, 'producto_id': r.producto_id,
            'categoria': r.categoria, 'cantidad_min': r.cantidad_min,
            'descuento_pct': r.descuento_pct, 'descuento_fijo': r.descuento_fijo,
            'producto_gratis_id': r.producto_gratis_id, 'cantidad_gratis': r.cantidad_gratis
        } for r in p.reglas]
    } for p in promos])

@app.route('/api/promociones', methods=['POST'])
@login_required
def crear_promocion():
    db = request.db
    data = request.json
    p = Promocion(
        nombre=data['nombre'], tipo=data.get('tipo', 'DescuentoDirecto'),
        descripcion=data.get('descripcion', ''),
        fecha_inicio=datetime.datetime.fromisoformat(data['fecha_inicio']) if data.get('fecha_inicio') else None,
        fecha_fin=datetime.datetime.fromisoformat(data['fecha_fin']) if data.get('fecha_fin') else None,
        hora_inicio=data.get('hora_inicio'), hora_fin=data.get('hora_fin'),
        prioridad=int(data.get('prioridad', 0))
    )
    db.add(p)
    db.flush()
    for r in data.get('reglas', []):
        reg = ReglaPromocion(
            promocion_id=p.id, producto_id=r.get('producto_id'),
            categoria=r.get('categoria'), cantidad_min=int(r.get('cantidad_min', 1)),
            descuento_pct=float(r.get('descuento_pct', 0)),
            descuento_fijo=float(r.get('descuento_fijo', 0)),
            producto_gratis_id=r.get('producto_gratis_id'), cantidad_gratis=int(r.get('cantidad_gratis', 0))
        )
        db.add(reg)
    db.commit()
    return jsonify({'mensaje': 'Promoción creada', 'id': p.id})

@app.route('/api/promociones/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_promocion(id):
    db = request.db
    p = db.query(Promocion).filter(Promocion.id == id).first()
    if not p:
        return jsonify({'error': 'No encontrada'}), 404
    p.activa = 0 if p.activa else 1
    db.commit()
    return jsonify({'activa': p.activa})

# =============================================================================
# CUPONES
# =============================================================================
@app.route('/api/cupones/validar', methods=['POST'])
@login_required
def validar_cupon():
    db = request.db
    data = request.json
    codigo = data.get('codigo', '').strip().upper()
    total_venta = float(data.get('total_venta', 0))
    cupon = db.query(Cupon).filter(Cupon.codigo == codigo).first()
    if not cupon:
        return jsonify({'valido': False, 'error': 'Cupón no encontrado'})
    if not cupon.activo:
        return jsonify({'valido': False, 'error': 'Cupón desactivado'})
    if cupon.usos_maximos > 0 and cupon.usos_actuales >= cupon.usos_maximos:
        return jsonify({'valido': False, 'error': 'Cupón agotado'})
    if cupon.fecha_expiracion and cupon.fecha_expiracion < datetime.datetime.utcnow():
        return jsonify({'valido': False, 'error': 'Cupón expirado'})
    if total_venta < cupon.monto_minimo:
        return jsonify({'valido': False, 'error': f'Mínimo L. {cupon.monto_minimo:.2f}'})
    descuento = cupon.valor if cupon.tipo_descuento == 'Fijo' else (total_venta * cupon.valor / 100)
    return jsonify({'valido': True, 'tipo': cupon.tipo_descuento, 'valor': cupon.valor, 'descuento': round(descuento, 2), 'cupon_id': cupon.id})

@app.route('/api/cupones/<int:id>/usar', methods=['POST'])
@login_required
def usar_cupon(id):
    db = request.db
    cupon = db.query(Cupon).filter(Cupon.id == id).first()
    if not cupon:
        return jsonify({'error': 'No encontrado'}), 404
    cupon.usos_actuales += 1
    if cupon.usos_maximos > 0 and cupon.usos_actuales >= cupon.usos_maximos:
        cupon.activo = 0
    db.commit()
    return jsonify({'mensaje': 'Cupón usado'})

@app.route('/api/cupones', methods=['GET'])
@login_required
def listar_cupones():
    db = request.db
    cupones = db.query(Cupon).order_by(Cupon.codigo).all()
    return jsonify([{
        'id': c.id, 'codigo': c.codigo, 'tipo_descuento': c.tipo_descuento,
        'valor': c.valor, 'usos_maximos': c.usos_maximos, 'usos_actuales': c.usos_actuales,
        'monto_minimo': c.monto_minimo, 'activo': c.activo,
        'fecha_expiracion': c.fecha_expiracion.isoformat() if c.fecha_expiracion else None
    } for c in cupones])

# =============================================================================
# LEALTAD / GIFT CARDS
# =============================================================================
@app.route('/api/clientes/<int:id>/acumular-puntos', methods=['POST'])
@login_required
def acumular_puntos(id):
    db = request.db
    c = db.query(Cliente).filter(Cliente.id == id).first()
    if not c:
        return jsonify({'error': 'Cliente no encontrado'}), 404
    data = request.json
    total_venta = float(data.get('total_venta', 0))
    # Buscar programa activo
    prog = db.query(ProgramaLealtad).filter(ProgramaLealtad.activo == 1).first()
    if prog and prog.moneda_por_punto > 0:
        puntos = int(total_venta / prog.moneda_por_punto)
        c.puntos_acumulados += puntos
        db.commit()
        return jsonify({'puntos_acumulados': c.puntos_acumulados, 'puntos_nuevos': puntos})
    return jsonify({'puntos_acumulados': c.puntos_acumulados, 'puntos_nuevos': 0})

@app.route('/api/clientes/<int:id>/canjear-puntos', methods=['POST'])
@login_required
def canjear_puntos(id):
    db = request.db
    c = db.query(Cliente).filter(Cliente.id == id).first()
    if not c:
        return jsonify({'error': 'Cliente no encontrado'}), 404
    data = request.json
    puntos = int(data.get('puntos', 0))
    if puntos <= 0 or puntos > c.puntos_acumulados:
        return jsonify({'error': 'Puntos insuficientes'}), 400
    # Cada 100 puntos = L.1 de descuento (configurable)
    valor_punto = float(data.get('valor_punto', 0.01))
    descuento = puntos * valor_punto
    canje = CanjePuntos(
        cliente_id=c.id, venta_id=data.get('venta_id'),
        puntos_usados=puntos, descuento_aplicado=descuento
    )
    db.add(canje)
    c.puntos_acumulados -= puntos
    db.commit()
    return jsonify({'descuento': descuento, 'puntos_restantes': c.puntos_acumulados})

@app.route('/api/gift-cards', methods=['POST'])
@login_required
def crear_gift_card():
    db = request.db
    data = request.json
    import random, string
    codigo = data.get('codigo', '').upper() or ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    gc = GiftCard(
        codigo=codigo, saldo=float(data.get('saldo', 0)),
        cliente_id=data.get('cliente_id'),
        fecha_expiracion=datetime.datetime.fromisoformat(data['fecha_expiracion']) if data.get('fecha_expiracion') else None
    )
    db.add(gc)
    db.commit()
    return jsonify({'mensaje': 'Gift Card creada', 'codigo': gc.codigo, 'id': gc.id})

@app.route('/api/gift-cards/validar', methods=['POST'])
@login_required
def validar_gift_card():
    db = request.db
    data = request.json
    codigo = data.get('codigo', '').strip().upper()
    gc = db.query(GiftCard).filter(GiftCard.codigo == codigo, GiftCard.activa == 1).first()
    if not gc:
        return jsonify({'valida': False, 'error': 'Gift Card no encontrada'})
    if gc.saldo <= 0:
        return jsonify({'valida': False, 'error': 'Sin saldo disponible'})
    if gc.fecha_expiracion and gc.fecha_expiracion < datetime.datetime.utcnow():
        return jsonify({'valida': False, 'error': 'Gift Card expirada'})
    return jsonify({'valida': True, 'id': gc.id, 'saldo': gc.saldo, 'codigo': gc.codigo})

@app.route('/api/gift-cards/<int:id>/usar', methods=['POST'])
@login_required
def usar_gift_card(id):
    db = request.db
    gc = db.query(GiftCard).filter(GiftCard.id == id).first()
    if not gc:
        return jsonify({'error': 'No encontrada'}), 404
    monto = float(request.json.get('monto', 0))
    if monto <= 0 or monto > gc.saldo:
        return jsonify({'error': 'Monto inválido'}), 400
    gc.saldo -= monto
    if gc.saldo <= 0:
        gc.activa = 0
    db.commit()
    return jsonify({'saldo_restante': gc.saldo})

# =============================================================================
# ALMACENES / TRASPASOS
# =============================================================================
@app.route('/api/almacenes', methods=['GET'])
@login_required
def listar_almacenes():
    db = request.db
    almacenes = db.query(Almacen).order_by(Almacen.nombre).all()
    return jsonify([{
        'id': a.id, 'nombre': a.nombre, 'tipo': a.tipo,
        'sucursal_id': a.sucursal_id,
        'sucursal_nombre': a.sucursal.nombre if a.sucursal else ''
    } for a in almacenes])

@app.route('/api/traspasos', methods=['GET'])
@login_required
def listar_traspasos():
    db = request.db
    traspasos = db.query(Traspaso).order_by(Traspaso.fecha.desc()).limit(100).all()
    return jsonify([{
        'id': t.id,
        'origen': t.origen.nombre if t.origen else '',
        'destino': t.destino.nombre if t.destino else '',
        'fecha': t.fecha.isoformat() if t.fecha else None,
        'estado': t.estado, 'usuario': t.usuario,
        'comentarios': t.comentarios
    } for t in traspasos])

@app.route('/api/traspasos', methods=['POST'])
@login_required
def crear_traspaso():
    db = request.db
    data = request.json
    t = Traspaso(
        origen_almacen_id=int(data['origen_almacen_id']),
        destino_almacen_id=int(data['destino_almacen_id']),
        usuario=session.get('user_name', 'Cajero'),
        comentarios=data.get('comentarios', '')
    )
    db.add(t)
    db.flush()
    for det in data.get('detalles', []):
        dt = DetalleTraspaso(
            traspaso_id=t.id, producto_id=int(det['producto_id']),
            cantidad=int(det.get('cantidad', 1))
        )
        db.add(dt)
    db.commit()
    return jsonify({'mensaje': 'Traspaso creado', 'id': t.id})

@app.route('/api/traspasos/<int:id>/confirmar', methods=['POST'])
@login_required
def confirmar_traspaso(id):
    db = request.db
    t = db.query(Traspaso).filter(Traspaso.id == id).first()
    if not t:
        return jsonify({'error': 'No encontrado'}), 404
    if t.estado != 'Borrador':
        return jsonify({'error': 'Ya fue procesado'}), 400
    # Restar del origen, sumar al destino
    for det in t.detalles:
        prod = db.query(Producto).filter(Producto.id == det.producto_id).first()
        if prod:
            prod.stock -= det.cantidad  # Se descuenta del stock general
    t.estado = 'Confirmado'
    db.commit()
    return jsonify({'mensaje': 'Traspaso confirmado'})

@app.route('/api/productos/<int:id>/variantes', methods=['GET'])
@login_required
def get_variantes(id):
    db = request.db
    variantes = db.query(ProductoVariante).filter(ProductoVariante.producto_padre_id == id).all()
    return jsonify([{
        'id': v.id, 'talla': v.talla, 'color': v.color, 'estilo': v.estilo,
        'codigo_barras': v.codigo_barras, 'precio_ajuste': v.precio_ajuste, 'stock': v.stock
    } for v in variantes])

@app.route('/api/productos/<int:id>/kit', methods=['GET'])
@login_required
def get_kit(id):
    db = request.db
    componentes = db.query(ProductoKit).filter(ProductoKit.kit_id == id).all()
    return jsonify([{
        'id': c.id, 'componente_id': c.componente_id,
        'codigo': c.componente.codigo if c.componente else '',
        'descripcion': c.componente.descripcion if c.componente else '',
        'cantidad': c.cantidad_componente
    } for c in componentes])


if __name__ == '__main__':
    app.run(debug=True, port=5000)
