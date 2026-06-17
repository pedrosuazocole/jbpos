document.addEventListener('DOMContentLoaded', () => {
    let ticketItems = [];
    let selectedItemIndex = -1;
    let ticketMode = 'factura';
    let clienteNombre = '';
    let heldTicket = null;

    const searchInput = document.getElementById('search-input');
    const ticketItemsContainer = document.getElementById('ticket-items');
    const emptyState = document.getElementById('empty-state');
    const totalAmountEl = document.getElementById('total-amount');
    const subtotalAmountEl = document.getElementById('subtotal-amount');
    const btnCobrar = document.getElementById('btn-cobrar');
    const timeEl = document.getElementById('current-time');
    const clienteInfo = document.getElementById('cliente-info');

    setInterval(() => {
        const now = new Date();
        const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
        timeEl.textContent = now.toLocaleDateString('es-ES', options);
    }, 1000);

    // --- Mode via dropdown ---
    document.getElementById('doc-type-select').addEventListener('change', (e) => {
        const map = { ticket: 'factura', factura: 'factura', nota_venta: 'nota_venta' };
        ticketMode = map[e.target.value] || 'factura';
        updateCobrarLabel();
    });

    function updateCobrarLabel() {
        const labels = { factura: 'Cobrar', cotizar: 'Cotizar', nota_venta: 'Nota Venta' };
        const icon = labels[ticketMode] === 'Cobrar' ? 'credit-card' : 'file-text';
        btnCobrar.innerHTML = `<i data-lucide="${icon}"></i> ${labels[ticketMode] || 'Cobrar'} <span class="badge">F12</span>`;
        lucide.createIcons();
    }

    // --- Search ---
    searchInput.addEventListener('keydown', async (e) => {
        if (e.key === 'Enter') {
            const query = searchInput.value.trim();
            if (!query) return;
            try {
                const response = await fetch(`/api/productos/buscar?q=${encodeURIComponent(query)}`);
                const productos = await response.json();
                if (productos.length > 0) {
                    addItemToTicket(productos[0]);
                    searchInput.value = '';
                } else {
                    showToast('Producto no encontrado', 'error');
                }
            } catch (error) {
                console.error('Error buscando producto:', error);
            }
        }
    });

    // --- Add Item to Ticket ---
    function addItemToTicket(producto, cantidad = 1, descuento = 0) {
        const existingItem = ticketItems.find(item => item.codigo === producto.codigo && item.descuento === descuento);
        if (existingItem && descuento === 0) {
            existingItem.cantidad += cantidad;
            existingItem.importe = existingItem.cantidad * existingItem.precio * (1 - existingItem.descuento / 100);
        } else {
            ticketItems.push({
                id: producto.id,
                codigo: producto.codigo,
                descripcion: producto.descripcion,
                precio: producto.precio,
                cantidad: cantidad,
                descuento: descuento,
                importe: producto.precio * cantidad * (1 - descuento / 100)
            });
        }
        renderTicket();
        showToast(`${producto.descripcion} agregado`, 'success');
    }

    // --- Remove Item ---
    function removeItemFromTicket(index) {
        ticketItems.splice(index, 1);
        if (selectedItemIndex >= ticketItems.length) selectedItemIndex = ticketItems.length - 1;
        renderTicket();
    }

    window.handleRemove = (index) => {
        removeItemFromTicket(index);
    };

    // --- Select Item ---
    window.selectItem = (index) => {
        selectedItemIndex = index;
        document.querySelectorAll('.ticket-row').forEach((row, i) => {
            row.classList.toggle('selected', i === index);
        });
    };

    // --- Render Ticket ---
    function renderTicket() {
        if (ticketItems.length === 0) {
            ticketItemsContainer.innerHTML = '';
            ticketItemsContainer.appendChild(emptyState);
            emptyState.style.display = 'flex';
            updateTotals();
            return;
        }

        emptyState.style.display = 'none';
        let html = '';
        ticketItems.forEach((item, index) => {
            const isSelected = index === selectedItemIndex ? 'selected' : '';
            html += `
                <div class="ticket-row ${isSelected}" onclick="selectItem(${index})">
                    <div>${item.codigo}</div>
                    <div>${item.descripcion}</div>
                    <div>${item.cantidad}</div>
                    <div>L. ${item.precio.toFixed(2)}</div>
                    <div>${item.descuento > 0 ? item.descuento + '%' : '-'}</div>
                    <div>L. ${item.importe.toFixed(2)}</div>
                    <div>
                        <button class="btn-remove" onclick="event.stopPropagation(); handleRemove(${index})">
                            <i data-lucide="x"></i>
                        </button>
                    </div>
                </div>
            `;
        });
        ticketItemsContainer.innerHTML = html;
        lucide.createIcons();
        updateTotals();
        ticketItemsContainer.scrollTop = ticketItemsContainer.scrollHeight;
    }

    function updateTotals() {
        const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
        const subtotal = total / 1.15;
        totalAmountEl.textContent = `L. ${total.toFixed(2)}`;
        subtotalAmountEl.textContent = `L. ${subtotal.toFixed(2)}`;
    }

    // --- Cliente (F4) con autocomplete ---
    let selectedClienteId = null;
    let clientesList = [];

    function openClienteModal() {
        document.getElementById('cliente-input').value = clienteNombre;
        document.getElementById('cliente-results').style.display = 'none';
        document.getElementById('cliente-saldo-info').textContent = '';
        document.getElementById('cliente-puntos-info').textContent = '';
        document.getElementById('cliente-clear-btn').style.display = clienteNombre ? 'inline-flex' : 'none';
        selectedClienteId = null;
        document.getElementById('cliente-modal').classList.add('active');
        setTimeout(() => document.getElementById('cliente-input').focus(), 100);
    }

    async function buscarClientes(query) {
        if (!query || query.length < 1) { document.getElementById('cliente-results').style.display = 'none'; return; }
        try {
            const res = await fetch(`/api/clientes?q=${encodeURIComponent(query)}`);
            clientesList = await res.json();
            const resultsDiv = document.getElementById('cliente-results');
            if (clientesList.length === 0) {
                resultsDiv.style.display = 'none';
                return;
            }
            resultsDiv.innerHTML = clientesList.map(c => `
                <div class="cliente-result-item" data-id="${c.id}" data-nombre="${c.nombre}" data-saldo="${c.saldo_pendiente}" data-puntos="${c.puntos_acumulados}" data-rtn="${c.rtn || ''}" data-tel="${c.telefono || ''}" data-tipo="${c.tipo || ''}">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <strong>${c.nombre}</strong>
                        <span style="font-size:0.75rem;color:#6b7280;">${c.tipo || ''}</span>
                    </div>
                    <div style="font-size:0.8rem;color:#6b7280;">${c.rtn ? c.rtn + ' • ' : ''}${c.telefono || ''}</div>
                    <div style="font-size:0.75rem;margin-top:2px;">
                        <span style="color:#059669;">L. ${c.saldo_pendiente.toFixed(2)}</span>
                        <span style="color:#8b5cf6;margin-left:1rem;">${c.puntos_acumulados} pts</span>
                    </div>
                </div>
            `).join('');
            resultsDiv.style.display = 'block';
            resultsDiv.querySelectorAll('.cliente-result-item').forEach(el => {
                el.addEventListener('click', () => {
                    selectedClienteId = parseInt(el.dataset.id);
                    clienteNombre = el.dataset.nombre;
                    document.getElementById('cliente-input').value = el.dataset.nombre;
                    const saldo = parseFloat(el.dataset.saldo);
                    const puntos = parseInt(el.dataset.puntos);
                    document.getElementById('cliente-saldo-info').textContent = saldo > 0 ? `Saldo: L. ${saldo.toFixed(2)}` : '';
                    document.getElementById('cliente-puntos-info').textContent = puntos > 0 ? `Puntos: ${puntos}` : '';
                    document.getElementById('cliente-clear-btn').style.display = 'inline-flex';
                    resultsDiv.style.display = 'none';
                });
            });
        } catch(e) { console.error(e); }
    }

    function saveCliente() {
        const name = document.getElementById('cliente-input').value.trim();
        if (name && !selectedClienteId) {
            showToast('Seleccione un cliente de la lista o deje vacío', 'warning');
            return;
        }
        clienteNombre = name || '';
        document.getElementById('cliente-modal').classList.remove('active');
        if (name && selectedClienteId) {
            document.getElementById('cliente-name').textContent = name;
            clienteInfo.style.display = 'flex';
        } else {
            clienteInfo.style.display = 'none';
            selectedClienteId = null;
        }
        document.getElementById('cliente-results').style.display = 'none';
    }

    document.getElementById('btn-cliente').addEventListener('click', openClienteModal);
    document.getElementById('cliente-ok').addEventListener('click', saveCliente);
    document.getElementById('cliente-clear-btn').addEventListener('click', () => {
        clienteNombre = '';
        selectedClienteId = null;
        document.getElementById('cliente-input').value = '';
        document.getElementById('cliente-saldo-info').textContent = '';
        document.getElementById('cliente-puntos-info').textContent = '';
        document.getElementById('cliente-clear-btn').style.display = 'none';
        document.getElementById('cliente-results').style.display = 'none';
        showToast('Cliente quitado', 'info');
    });
    document.querySelectorAll('#cliente-cancel, #cliente-cancel-btn').forEach(el => {
        el.addEventListener('click', () => document.getElementById('cliente-modal').classList.remove('active'));
    });
    document.getElementById('cliente-input').addEventListener('input', (e) => buscarClientes(e.target.value));
    document.getElementById('cliente-input').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') { e.preventDefault(); saveCliente(); }
        if (e.key === 'Escape') document.getElementById('cliente-modal').classList.remove('active');
    });

    // --- Cantidad (F3) ---
    document.getElementById('btn-cantidad').addEventListener('click', () => {
        if (selectedItemIndex < 0 || selectedItemIndex >= ticketItems.length) {
            showToast('Seleccione un producto primero', 'warning');
            return;
        }
        const item = ticketItems[selectedItemIndex];
        const input = document.getElementById('cantidad-input');
        input.value = item.cantidad;
        input.min = 1;
        document.getElementById('cantidad-modal').classList.add('active');
        setTimeout(() => input.focus(), 100);
    });

    function saveCantidad() {
        const val = parseInt(document.getElementById('cantidad-input').value);
        if (val > 0 && selectedItemIndex >= 0 && selectedItemIndex < ticketItems.length) {
            ticketItems[selectedItemIndex].cantidad = val;
            ticketItems[selectedItemIndex].importe = val * ticketItems[selectedItemIndex].precio * (1 - ticketItems[selectedItemIndex].descuento / 100);
            renderTicket();
        }
        document.getElementById('cantidad-modal').classList.remove('active');
    }

    document.getElementById('cantidad-ok').addEventListener('click', saveCantidad);
    document.querySelectorAll('#cantidad-cancel, #cantidad-cancel-btn').forEach(el => {
        el.addEventListener('click', () => document.getElementById('cantidad-modal').classList.remove('active'));
    });
    document.getElementById('cantidad-input').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') saveCantidad();
        if (e.key === 'Escape') document.getElementById('cantidad-modal').classList.remove('active');
    });

    // --- % Descuento (F5) ---
    document.getElementById('btn-descuento').addEventListener('click', () => {
        if (ticketItems.length === 0) {
            showToast('El ticket está vacío', 'warning');
            return;
        }
        document.getElementById('descuento-input').value = '0';
        document.getElementById('descuento-modal').classList.add('active');
        setTimeout(() => document.getElementById('descuento-input').focus(), 100);
    });

    function saveDescuento() {
        const pct = parseFloat(document.getElementById('descuento-input').value) || 0;
        if (pct < 0 || pct > 100) {
            showToast('Descuento debe ser entre 0 y 100', 'warning');
            return;
        }
        if (selectedItemIndex >= 0 && selectedItemIndex < ticketItems.length) {
            ticketItems[selectedItemIndex].descuento = pct;
            const item = ticketItems[selectedItemIndex];
            item.importe = item.cantidad * item.precio * (1 - pct / 100);
        } else {
            ticketItems.forEach(item => {
                item.descuento = pct;
                item.importe = item.cantidad * item.precio * (1 - pct / 100);
            });
        }
        renderTicket();
        document.getElementById('descuento-modal').classList.remove('active');
    }

    document.getElementById('descuento-ok').addEventListener('click', saveDescuento);
    document.querySelectorAll('#descuento-cancel, #descuento-cancel-btn').forEach(el => {
        el.addEventListener('click', () => document.getElementById('descuento-modal').classList.remove('active'));
    });
    document.getElementById('descuento-input').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') saveDescuento();
        if (e.key === 'Escape') document.getElementById('descuento-modal').classList.remove('active');
    });

    document.querySelectorAll('input[name="desc-tipo"]').forEach(r => {
        r.addEventListener('change', () => {
            const label = document.querySelector('[for="descuento-input"]');
            label.textContent = document.querySelector('input[name="desc-tipo"]:checked').value === 'item' ? 'Descuento % (ítem seleccionado):' : 'Descuento % (ticket completo):';
        });
    });

    // --- Catálogo (Alt+P) ---
    let catalogoProductos = [];

    async function openCatalogo() {
        document.getElementById('catalogo-modal').classList.add('active');
        try {
            const res = await fetch('/api/inventario');
            const data = await res.json();
            catalogoProductos = data.productos || [];
            renderCatalogo(catalogoProductos);
        } catch (e) {
            console.error(e);
        }
    }

    function renderCatalogo(productos) {
        const grid = document.getElementById('catalogo-grid');
        grid.innerHTML = '';
        productos.forEach(p => {
            const card = document.createElement('div');
            card.className = 'catalogo-card';
            const img = p.imagen_url || `https://ui-avatars.com/api/?name=${encodeURIComponent(p.descripcion)}&background=random&size=80`;
            card.innerHTML = `
                <img src="${img}" alt="${p.descripcion}" class="catalogo-img">
                <div class="catalogo-info">
                    <strong>${p.codigo}</strong>
                    <span>${p.descripcion}</span>
                    <span class="catalogo-price">L. ${p.precio.toFixed(2)}</span>
                    <small>Stock: ${p.stock}</small>
                </div>
            `;
            card.addEventListener('click', () => {
                addItemToTicket(p);
                document.getElementById('catalogo-modal').classList.remove('active');
            });
            grid.appendChild(card);
        });
    }

    document.getElementById('btn-catalogo').addEventListener('click', openCatalogo);
    document.getElementById('catalogo-close').addEventListener('click', () => {
        document.getElementById('catalogo-modal').classList.remove('active');
    });
    document.getElementById('catalogo-search').addEventListener('input', (e) => {
        const q = e.target.value.toLowerCase();
        const filtered = catalogoProductos.filter(p =>
            p.codigo.toLowerCase().includes(q) ||
            p.descripcion.toLowerCase().includes(q) ||
            (p.categoria && p.categoria.toLowerCase().includes(q))
        );
        renderCatalogo(filtered);
    });

    // --- Genérico (F2) ---
    document.getElementById('btn-generico').addEventListener('click', () => {
        document.getElementById('generico-input-nombre').value = '';
        document.getElementById('generico-input-precio').value = '0';
        document.getElementById('generico-modal').classList.add('active');
        setTimeout(() => document.getElementById('generico-input-nombre').focus(), 100);
    });

    function saveGenerico() {
        const nombre = document.getElementById('generico-input-nombre').value.trim();
        const precio = parseFloat(document.getElementById('generico-input-precio').value) || 0;
        if (!nombre) {
            showToast('Ingrese el nombre del producto', 'warning');
            return;
        }
        if (precio <= 0) {
            showToast('Ingrese un precio válido', 'warning');
            return;
        }
        const prod = {
            id: 0,
            codigo: 'GEN',
            descripcion: nombre,
            precio: precio,
            precio_compra: 0,
            stock: 0,
            stock_minimo: 0,
            categoria: '',
            imagen_url: '',
            tipo_producto: 'Consumible',
            impuesto: '15% ISV',
            unidad_medida: 'Unidad'
        };
        addItemToTicket(prod);
        document.getElementById('generico-modal').classList.remove('active');
    }

    document.getElementById('generico-ok').addEventListener('click', saveGenerico);
    document.querySelectorAll('#generico-cancel, #generico-cancel-btn').forEach(el => {
        el.addEventListener('click', () => document.getElementById('generico-modal').classList.remove('active'));
    });
    document.getElementById('generico-input-nombre').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') document.getElementById('generico-input-precio').focus();
    });
    document.getElementById('generico-input-precio').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') saveGenerico();
        if (e.key === 'Escape') document.getElementById('generico-modal').classList.remove('active');
    });

    // --- Espera ---
    document.getElementById('btn-espera').addEventListener('click', () => {
        if (ticketItems.length === 0) {
            showToast('El ticket está vacío', 'warning');
            return;
        }
        heldTicket = {
            items: JSON.parse(JSON.stringify(ticketItems)),
            cliente: clienteNombre,
            total: document.getElementById('total-amount').textContent
        };
        localStorage.setItem('jbpos_held_ticket', JSON.stringify(heldTicket));
        ticketItems = [];
        selectedItemIndex = -1;
        renderTicket();
        document.getElementById('btn-retomar').style.display = 'flex';
        showToast('Ticket guardado en espera', 'success');
    });

    // --- Retomar ---
    document.getElementById('btn-retomar').addEventListener('click', () => {
        const saved = localStorage.getItem('jbpos_held_ticket');
        if (!saved) {
            showToast('No hay ticket en espera', 'warning');
            return;
        }
        heldTicket = JSON.parse(saved);
        if (ticketItems.length > 0) {
            if (!confirm('El ticket actual se perderá. ¿Desea continuar?')) return;
        }
        ticketItems = heldTicket.items || [];
        clienteNombre = heldTicket.cliente || '';
        if (clienteNombre) {
            document.getElementById('cliente-name').textContent = clienteNombre;
            clienteInfo.style.display = 'flex';
        }
        renderTicket();
        document.getElementById('btn-retomar').style.display = 'none';
        localStorage.removeItem('jbpos_held_ticket');
        showToast('Ticket retomado', 'success');
    });

    if (localStorage.getItem('jbpos_held_ticket')) {
        document.getElementById('btn-retomar').style.display = 'flex';
    } else {
        document.getElementById('btn-retomar').style.display = 'none';
    }

    // --- Efectivo / Caja (entradas, salidas, pagos) ---
    document.getElementById('btn-efectivo').addEventListener('click', async () => {
        document.getElementById('caja-modal').classList.add('active');
        await loadCajaResumen();
        await loadCajaMovimientos();
    });

    async function loadCajaResumen() {
        try {
            const res = await fetch('/api/caja/resumen');
            const data = await res.json();
            document.getElementById('caja-total-entradas').textContent = `L. ${data.total_entradas.toFixed(2)}`;
            document.getElementById('caja-total-salidas').textContent = `L. ${data.total_salidas.toFixed(2)}`;
            document.getElementById('caja-saldo').textContent = `L. ${data.saldo_actual.toFixed(2)}`;
        } catch(e) { console.error(e); }
    }

    async function loadCajaMovimientos() {
        try {
            const res = await fetch('/api/caja/movimientos');
            const data = await res.json();
            const lista = document.getElementById('caja-lista');
            lista.innerHTML = '';
            data.movimientos.forEach(m => {
                const div = document.createElement('div');
                div.className = `caja-item caja-${m.tipo.toLowerCase()}`;
                const signo = m.tipo === 'Entrada' ? '+' : '-';
                const color = m.tipo === 'Entrada' ? '#10b981' : '#ef4444';
                div.innerHTML = `
                    <div class="caja-item-info">
                        <strong>${m.concepto}</strong>
                        <span>${m.referencia ? m.referencia + ' • ' : ''}${m.fecha ? new Date(m.fecha).toLocaleString('es-ES') : ''}</span>
                        <small>${m.comentarios || ''}</small>
                    </div>
                    <div class="caja-item-monto" style="color:${color}">${signo} L. ${m.monto.toFixed(2)}</div>
                `;
                lista.appendChild(div);
            });
            if (data.movimientos.length === 0) {
                lista.innerHTML = '<div class="caja-empty">No hay movimientos registrados</div>';
            }
        } catch(e) { console.error(e); }
    }

    document.getElementById('caja-close').addEventListener('click', () => {
        document.getElementById('caja-modal').classList.remove('active');
    });

    document.getElementById('caja-tipo').addEventListener('change', (e) => {
        const concepto = document.getElementById('caja-concepto');
        if (e.target.value === 'Entrada') {
            concepto.innerHTML = `
                <option value="Ingreso Extra">Ingreso Extra</option>
                <option value="Pago Cliente">Pago de Cliente</option>
                <option value="Otros">Otros</option>
            `;
        } else {
            concepto.innerHTML = `
                <option value="Pago Proveedor">Pago a Proveedor</option>
                <option value="Compra Negocio">Compra para el Negocio</option>
                <option value="Gasto Varios">Gasto Varios</option>
                <option value="Retiro">Retiro de Caja</option>
                <option value="Otros">Otros</option>
            `;
        }
    });

    document.getElementById('caja-registrar').addEventListener('click', async () => {
        const tipo = document.getElementById('caja-tipo').value;
        const concepto = document.getElementById('caja-concepto').value;
        const monto = parseFloat(document.getElementById('caja-monto').value) || 0;
        const referencia = document.getElementById('caja-referencia').value.trim();
        const comentarios = document.getElementById('caja-comentarios').value.trim();

        if (monto <= 0) {
            showToast('Ingrese un monto válido', 'warning');
            return;
        }

        try {
            const res = await fetch('/api/caja/movimientos', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ tipo, concepto, monto, referencia, comentarios })
            });
            if (res.ok) {
                showToast(`${tipo} registrada: L. ${monto.toFixed(2)}`, 'success');
                document.getElementById('caja-monto').value = '';
                document.getElementById('caja-referencia').value = '';
                document.getElementById('caja-comentarios').value = '';
                await loadCajaResumen();
                await loadCajaMovimientos();
            } else {
                const data = await res.json();
                showToast(data.error || 'Error al registrar movimiento', 'error');
            }
        } catch(e) {
            console.error(e);
            showToast('Error de conexión', 'error');
        }
    });

    // --- Turno (Apertura y Cierre) ---
    document.getElementById('btn-turno').addEventListener('click', async () => {
        document.getElementById('turno-modal').classList.add('active');
        await loadTurnoStatus();
    });

    document.getElementById('turno-close').addEventListener('click', () => {
        document.getElementById('turno-modal').classList.remove('active');
    });

    async function loadTurnoStatus() {
        const container = document.getElementById('turno-estado-container');
        container.innerHTML = '<div style="text-align:center; padding:2rem;"><i data-lucide="loader-2" style="animation:spin 1s linear infinite;"></i></div>';
        lucide.createIcons();
        try {
            const res = await fetch('/api/turnos/estado');
            const data = await res.json();
            
            if (data.abierto) {
                container.innerHTML = `
                    <div style="background:#ecfdf5; color:#065f46; padding:1rem; border-radius:6px; margin-bottom:1rem; border:1px solid #10b981; display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <strong><i data-lucide="check-circle" style="width:18px;"></i> Turno Abierto</strong>
                            <div style="font-size:0.875rem; margin-top:0.25rem;">Iniciado el: ${new Date(data.fecha_apertura).toLocaleString()}</div>
                        </div>
                        <button class="btn-primary" onclick="imprimirCorteX()"><i data-lucide="printer"></i> Imprimir Corte X</button>
                    </div>
                    <div class="form-group" style="margin-top:1rem;">
                        <label>Declaración de Efectivo en Caja (Cierre Ciego)</label>
                        <input type="number" id="turno-efectivo-dec" placeholder="0.00" style="font-size:1.5rem; padding:0.5rem;">
                    </div>
                    <div class="form-group" style="margin-top:1rem;">
                        <label>Declaración de Tarjetas (Lotes de POS)</label>
                        <input type="number" id="turno-tarjeta-dec" placeholder="0.00" style="font-size:1.5rem; padding:0.5rem;">
                    </div>
                    <button class="btn-primary" style="background:#ef4444; border-color:#ef4444; margin-top:1.5rem; width:100%; justify-content:center;" onclick="cerrarTurno()">
                        <i data-lucide="lock"></i> Cerrar Turno (Corte Z)
                    </button>
                `;
            } else {
                container.innerHTML = `
                    <div style="background:#fef2f2; color:#991b1b; padding:1rem; border-radius:6px; margin-bottom:1rem; border:1px solid #ef4444; display:flex; align-items:center; gap:0.5rem;">
                        <i data-lucide="alert-triangle"></i> <strong>Turno Cerrado</strong>. Abra un turno para facturar.
                    </div>
                    <div class="form-group" style="margin-top:1rem;">
                        <label>Fondo Inicial (Efectivo en Caja)</label>
                        <input type="number" id="turno-fondo-inicial" placeholder="0.00" style="font-size:1.5rem; padding:0.5rem;" value="0">
                    </div>
                    <button class="btn-primary" style="margin-top:1.5rem; width:100%; justify-content:center;" onclick="abrirTurno()">
                        <i data-lucide="unlock"></i> Abrir Turno
                    </button>
                `;
            }
            lucide.createIcons();
        } catch (e) {
            container.innerHTML = `<div style="color:red; text-align:center;">Error de conexión.</div>`;
        }
    }

    window.abrirTurno = async () => {
        const fondo = parseFloat(document.getElementById('turno-fondo-inicial').value) || 0;
        try {
            const res = await fetch('/api/turnos/abrir', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({fondo_inicial: fondo})
            });
            const data = await res.json();
            if (res.ok) {
                showToast(data.mensaje, 'success');
                loadTurnoStatus();
            } else {
                showToast(data.error, 'error');
            }
        } catch(e) { showToast('Error', 'error'); }
    };

    window.cerrarTurno = async () => {
        if(!confirm('¿Está seguro de cerrar el turno? Esta acción no se puede deshacer.')) return;
        const efectivo = parseFloat(document.getElementById('turno-efectivo-dec').value) || 0;
        const tarjeta = parseFloat(document.getElementById('turno-tarjeta-dec').value) || 0;
        try {
            const res = await fetch('/api/turnos/cerrar', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({efectivo_declarado: efectivo, tarjeta_declarado: tarjeta, otros_declarado: 0})
            });
            const data = await res.json();
            if (res.ok) {
                const c = data.corte;
                alert(`TURNO CERRADO\n\nEsperado Efectivo: L. ${c.efectivo_esperado.toFixed(2)}\nDeclarado: L. ${c.efectivo_declarado.toFixed(2)}\nDiferencia: L. ${c.diferencia_efectivo.toFixed(2)}\n\nEsperado Tarjeta: L. ${c.tarjeta_esperada.toFixed(2)}\nDeclarado: L. ${c.tarjeta_declarado.toFixed(2)}\nDiferencia: L. ${c.diferencia_tarjeta.toFixed(2)}`);
                showToast(data.mensaje, 'success');
                loadTurnoStatus();
            } else {
                showToast(data.error, 'error');
            }
        } catch(e) { showToast('Error', 'error'); }
    };

    window.imprimirCorteX = async () => {
        try {
            const res = await fetch('/api/turnos/corte-x');
            const c = await res.json();
            if(res.ok) {
                alert(`--- CORTE X ---\n\nFondo Inicial: L. ${c.fondo_inicial.toFixed(2)}\n\nVentas Efectivo: L. ${c.entradas_efectivo.toFixed(2)}\nSalidas Efectivo: L. ${c.salidas_efectivo.toFixed(2)}\nTotal Efectivo Esperado: L. ${c.efectivo_esperado.toFixed(2)}\n\nVentas Tarjeta: L. ${c.entradas_tarjeta.toFixed(2)}\nTotal Tarjeta Esperada: L. ${c.tarjeta_esperada.toFixed(2)}`);
            }
        } catch(e) { showToast('Error', 'error'); }
    };

    // --- Cobrar / Procesar Venta ---
    async function procesarPago(metodo, montoRecibido, referencia) {
        if (ticketItems.length === 0) {
            showToast('El ticket está vacío', 'error');
            return;
        }

        const btnOriginalText = btnCobrar.innerHTML;
        btnCobrar.innerHTML = '<i data-lucide="loader" class="spin"></i> Procesando...';
        btnCobrar.disabled = true;

        try {
            const totalVenta = ticketItems.reduce((acc, item) => acc + item.importe, 0);
            const bodyData = { 
                cliente_id: selectedClienteId,
                detalles: ticketItems.map(item => ({...item, descuento: item.descuento || 0})),
                pagos: Array.isArray(metodo) ? metodo : [{metodo: metodo, monto: totalVenta, referencia: referencia}]
            };
            const response = await fetch('/api/ventas', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(bodyData)
            });

            const data = await response.json();

            if (response.ok) {
                const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
                const cambio = montoRecibido ? (montoRecibido - total).toFixed(2) : 0;
                let msjMetodo = '';
                if (Array.isArray(metodo)) {
                    msjMetodo = ' (Múltiples Pagos)';
                } else if (metodo !== 'Efectivo') {
                    msjMetodo = ` (${metodo}${referencia ? ': ' + referencia : ''})`;
                }
                const msjCambio = cambio > 0 && (!Array.isArray(metodo) && metodo === 'Efectivo') ? `, Cambio: L. ${cambio}` : '';

                if (ticketMode === 'cotizar') {
                    showToast(`Cotización generada #${data.venta_id}`, 'success');
                } else if (ticketMode === 'nota_venta') {
                    showToast(`Nota de Venta #${data.venta_id} registrada${msjMetodo}`, 'success');
                } else {
                    showToast(`Venta #${data.venta_id} registrada${msjMetodo}. Total: L. ${data.total.toFixed(2)}${msjCambio}`, 'success');
                }
                ticketItems = [];
                selectedItemIndex = -1;
                clienteNombre = '';
                clienteInfo.style.display = 'none';
                renderTicket();
            } else {
                showToast('Error: ' + data.error, 'error');
            }
        } catch (error) {
            console.error('Error registrando venta:', error);
            showToast('Error de conexión', 'error');
        } finally {
            btnCobrar.innerHTML = btnOriginalText;
            btnCobrar.disabled = false;
            lucide.createIcons();
        }
    }

    let selectedPaymentMethod = 'efectivo';

    function openPaymentModal() {
        if (ticketItems.length === 0) {
            showToast('El ticket está vacío', 'warning');
            return;
        }
        const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
        document.getElementById('efectivo-total').textContent = `L. ${total.toFixed(2)}`;
        document.getElementById('efectivo-recibido').value = '';
        document.getElementById('efectivo-cambio').textContent = 'L. 0.00';
        document.getElementById('efectivo-modal').classList.add('active');
        selectPaymentMethod('efectivo');
        setTimeout(() => document.getElementById('efectivo-recibido').focus(), 100);
    }

    btnCobrar.addEventListener('click', openPaymentModal);

    // --- Payment Method Switching ---
    function selectPaymentMethod(method) {
        selectedPaymentMethod = method;
        document.querySelectorAll('.pay-method-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.method === method);
        });

        const reciboSec = document.getElementById('pago-recibo-section');
        const extraSec = document.getElementById('pago-extra-section');

        switch (method) {
            case 'efectivo':
                reciboSec.style.display = 'flex';
                extraSec.style.display = 'none';
                document.querySelector('#efectivo-pagar i').setAttribute('data-lucide', 'banknote');
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="banknote"></i> Cobrar';
                break;
            case 'debito':
            case 'credito':
                reciboSec.style.display = 'none';
                extraSec.style.display = 'block';
                extraSec.innerHTML = `
                    <label style="font-size:1.5rem; color:#374151;">${method === 'debito' ? 'Tarjeta de Débito' : 'Tarjeta de Crédito'}</label>
                    <div style="font-size:1rem; color:#6b7280; margin-top:0.5rem;">Confirme el cobro de <strong>L. ${ticketItems.reduce((acc, item) => acc + item.importe, 0).toFixed(2)}</strong> con ${method === 'debito' ? 'Tarjeta Débito' : 'Tarjeta Crédito'}.</div>
                `;
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="credit-card"></i> Cobrar con ' + (method === 'debito' ? 'Débito' : 'Crédito');
                break;
            case 'transferencia':
                reciboSec.style.display = 'flex';
                reciboSec.querySelector('label').textContent = 'Referencia:';
                document.getElementById('efectivo-recibido').placeholder = 'Núm. de transferencia';
                document.getElementById('efectivo-recibido').style.fontSize = '1.5rem';
                extraSec.style.display = 'none';
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="arrow-right-left"></i> Cobrar con Transferencia';
                break;
            case 'cheque':
                reciboSec.style.display = 'flex';
                reciboSec.querySelector('label').textContent = 'Núm. Cheque:';
                document.getElementById('efectivo-recibido').placeholder = 'Número de cheque';
                document.getElementById('efectivo-recibido').style.fontSize = '1.5rem';
                extraSec.style.display = 'none';
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="mail"></i> Cobrar con Cheque';
                break;
            case 'credito-tienda':
                reciboSec.style.display = 'none';
                extraSec.style.display = 'block';
                extraSec.innerHTML = `
                    <label style="font-size:1.5rem; color:#374151;">Crédito en Tienda</label>
                    <div style="margin-top:0.75rem; display:flex; gap:1rem; align-items:center;">
                        <span style="font-size:1rem; color:#6b7280;">Cliente:</span>
                        <input type="text" id="credito-cliente" value="${clienteNombre}" style="flex:1; font-size:1.25rem; padding:0.5rem; border:2px solid #d1d5db; border-radius:4px;" placeholder="Nombre del cliente">
                    </div>
                    <div style="margin-top:0.75rem; display:flex; gap:1rem; align-items:center;">
                        <span style="font-size:1rem; color:#6b7280;">Días:</span>
                        <input type="number" id="credito-dias" value="15" min="1" style="width:100px; font-size:1.25rem; padding:0.5rem; border:2px solid #d1d5db; border-radius:4px;">
                    </div>
                `;
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="file-text"></i> Otorgar Crédito';
                break;
            case 'combinado':
                reciboSec.style.display = 'none';
                const methods = [
                    { id: 'comb-efectivo', label: 'Efectivo', icon: 'banknote', color: '#22c55e' },
                    { id: 'comb-debito', label: 'Débito', icon: 'credit-card', color: '#3b82f6' },
                    { id: 'comb-credito', label: 'Crédito', icon: 'credit-card', color: '#0284c7' },
                    { id: 'comb-transfe', label: 'Transfe.', icon: 'arrow-right-left', color: '#64748b' }
                ];
                extraSec.style.display = 'block';
                const totalComb = ticketItems.reduce((acc, item) => acc + item.importe, 0);
                let html = `<label style="font-size:1.5rem; color:#374151;">Pago Combinado</label>
                    <div style="font-size:0.875rem; color:#6b7280; margin-top:0.5rem;">Divida el total (L. ${totalComb.toFixed(2)}) entre varios métodos</div>
                    <div style="margin-top:0.5rem; font-size:1.25rem; font-weight:600; display:flex; justify-content:space-between;">
                        <span>Saldo pendiente:</span>
                        <strong style="color:#ef4444;">L. ${totalComb.toFixed(2)}</strong>
                    </div>
                    <div style="margin-top:1rem;">`;
                methods.forEach(m => {
                    html += `
                        <div style="display:flex; align-items:center; gap:0.75rem; margin-bottom:0.5rem;">
                            <span style="width:100px; display:flex; align-items:center; gap:0.5rem;">
                                <i data-lucide="${m.icon}" style="width:18px; color:${m.color};"></i> ${m.label}
                            </span>
                            <input type="number" id="${m.id}" min="0" step="0.01" value="0" style="flex:1; font-size:1.25rem; padding:0.5rem; border:2px solid #d1d5db; border-radius:4px;">
                        </div>`;
                });
                html += '</div>';
                extraSec.innerHTML = html;
                extraSec.querySelectorAll('input').forEach(inp => {
                    inp.addEventListener('input', recalcCombinado);
                });
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="layers"></i> Cobrar Combinado';
                break;
            case 'apartar':
                reciboSec.style.display = 'flex';
                reciboSec.querySelector('label').textContent = 'Anticipo:';
                document.getElementById('efectivo-recibido').placeholder = 'Monto de anticipo';
                document.getElementById('efectivo-recibido').style.fontSize = '1.5rem';
                extraSec.style.display = 'block';
                const mitad = (ticketItems.reduce((acc, item) => acc + item.importe, 0) * 0.5).toFixed(2);
                extraSec.innerHTML = `
                    <label style="font-size:1.5rem; color:#374151;">Apartado</label>
                    <div style="font-size:1rem; color:#6b7280; margin-top:0.5rem;">Anticipo sugerido: <strong>L. ${mitad}</strong> (50%)</div>
                    <div style="font-size:0.875rem; color:#9ca3af; margin-top:0.25rem;">El cliente pagará el resto al retirar el producto.</div>
                `;
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="shopping-bag"></i> Registrar Apartado';
                break;
            case 'monedero':
                reciboSec.style.display = 'flex';
                reciboSec.querySelector('label').textContent = 'Monto:';
                document.getElementById('efectivo-recibido').placeholder = 'Monto desde monedero';
                document.getElementById('efectivo-recibido').style.fontSize = '1.5rem';
                extraSec.style.display = 'none';
                document.getElementById('efectivo-pagar').innerHTML = '<i data-lucide="wallet"></i> Cobrar con Monedero';
                break;
        }

        // Reset recibe label for non-efectivo methods that use it
        if (!['efectivo', 'transferencia', 'cheque', 'apartar', 'monedero'].includes(method)) {
            // already handled above
        } else if (method === 'efectivo') {
            reciboSec.querySelector('label').textContent = 'Recibe:';
            document.getElementById('efectivo-recibido').placeholder = '';
            document.getElementById('efectivo-recibido').style.fontSize = '2.5rem';
        }

        lucide.createIcons();
    }

    function recalcCombinado() {
        const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
        const ids = ['comb-efectivo', 'comb-debito', 'comb-credito', 'comb-transfe'];
        let suma = 0;
        ids.forEach(id => {
            suma += parseFloat(document.getElementById(id).value) || 0;
        });
        const diff = total - suma;
        const lbl = document.querySelector('#pago-extra-section strong');
        if (lbl) {
            lbl.textContent = `L. ${diff.toFixed(2)}`;
            lbl.style.color = Math.abs(diff) < 0.01 ? '#22c55e' : '#ef4444';
        }
    }

    document.querySelectorAll('.pay-method-btn').forEach(btn => {
        btn.addEventListener('click', () => selectPaymentMethod(btn.dataset.method));
    });

    document.querySelectorAll('#efectivo-cancel, #efectivo-cancel-btn').forEach(el => {
        el.addEventListener('click', () => document.getElementById('efectivo-modal').classList.remove('active'));
    });

    // Calcular cambio en tiempo real mientras escribe
    document.getElementById('efectivo-recibido').addEventListener('input', (e) => {
        const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
        const recibido = parseFloat(e.target.value) || 0;
        const cambio = recibido - total;
        const cambioEl = document.getElementById('efectivo-cambio');
        if (cambio >= 0) {
            cambioEl.textContent = `L. ${cambio.toFixed(2)}`;
            cambioEl.style.color = '#22c55e';
        } else {
            cambioEl.textContent = `- L. ${Math.abs(cambio).toFixed(2)}`;
            cambioEl.style.color = '#ef4444';
        }
    });

    // Enter en Recibe → procesar cobro
    document.getElementById('efectivo-recibido').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            document.getElementById('efectivo-pagar').click();
        }
    });

    document.getElementById('efectivo-pagar').addEventListener('click', () => {
        if (ticketItems.length === 0) return;

        switch (selectedPaymentMethod) {
            case 'efectivo': {
                const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
                const recibido = parseFloat(document.getElementById('efectivo-recibido').value) || 0;
                if (recibido < total) {
                    showToast('El monto recibido es insuficiente', 'warning');
                    return;
                }
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Efectivo', recibido);
                break;
            }
            case 'debito':
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Tarjeta Débito');
                break;
            case 'credito':
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Tarjeta Crédito');
                break;
            case 'transferencia': {
                const ref = document.getElementById('efectivo-recibido').value.trim();
                if (!ref) { showToast('Ingrese la referencia de transferencia', 'warning'); return; }
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Transferencia', 0, ref);
                break;
            }
            case 'cheque': {
                const nro = document.getElementById('efectivo-recibido').value.trim();
                if (!nro) { showToast('Ingrese el número de cheque', 'warning'); return; }
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Cheque', 0, nro);
                break;
            }
            case 'credito-tienda': {
                const cli = document.getElementById('credito-cliente')?.value.trim() || clienteNombre || 'Cliente General';
                const dias = parseInt(document.getElementById('credito-dias')?.value) || 15;
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Crédito Tienda', 0, `${cli} (${dias} días)`);
                break;
            }
            case 'combinado': {
                const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
                const ids = ['comb-efectivo', 'comb-debito', 'comb-credito', 'comb-transfe'];
                let suma = 0;
                ids.forEach(id => { suma += parseFloat(document.getElementById(id).value) || 0; });
                if (Math.abs(total - suma) > 0.01) {
                    showToast('La suma de los métodos no cubre el total', 'warning');
                    return;
                }
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Combinado');
                break;
            }
            case 'apartar': {
                const anticipo = parseFloat(document.getElementById('efectivo-recibido').value) || 0;
                if (anticipo <= 0) { showToast('Ingrese un anticipo válido', 'warning'); return; }
                document.getElementById('efectivo-modal').classList.remove('active');
                procesarPago('Apartado', anticipo);
                break;
            }
            case 'monedero': {
                const codigoGC = document.getElementById('efectivo-recibido').value.trim().toUpperCase();
                if (!codigoGC) { showToast('Ingrese código de Gift Card / Monedero', 'warning'); return; }
                // Validar si es un código de Gift Card
                (async () => {
                    try {
                        const r = await fetch('/api/gift-cards/validar', {
                            method:'POST', headers:{'Content-Type':'application/json'},
                            body: JSON.stringify({codigo: codigoGC})
                        });
                        const gc = await r.json();
                        if (gc.valida) {
                            const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
                            if (gc.saldo < total) { showToast(`Saldo insuficiente: L. ${gc.saldo.toFixed(2)}`, 'warning'); return; }
                            await fetch(`/api/gift-cards/${gc.id}/usar`, {
                                method:'POST', headers:{'Content-Type':'application/json'},
                                body: JSON.stringify({monto: total})
                            });
                            document.getElementById('efectivo-modal').classList.remove('active');
                            procesarPago('Gift Card', total, codigoGC);
                        } else {
                            // Si no es gift card válida, tratar como monedero normal
                            const monto = parseFloat(codigoGC) || 0;
                            if (monto <= 0) { showToast(gc.error || 'Gift Card inválida', 'warning'); return; }
                            document.getElementById('efectivo-modal').classList.remove('active');
                            procesarPago('Monedero', monto);
                        }
                    } catch(e) {
                        showToast('Error validando Gift Card', 'error');
                    }
                })();
                break;
            }
        }
    });

    // --- Precios ---
    document.getElementById('btn-precios').addEventListener('click', () => {
        if (selectedItemIndex < 0 || selectedItemIndex >= ticketItems.length) {
            showToast('Seleccione un producto primero', 'warning');
            return;
        }
        const item = ticketItems[selectedItemIndex];
        document.getElementById('precios-input').value = item.precio;
        document.getElementById('precios-modal').classList.add('active');
        setTimeout(() => document.getElementById('precios-input').focus(), 100);
    });

    function savePrecio() {
        const val = parseFloat(document.getElementById('precios-input').value);
        if (val > 0 && selectedItemIndex >= 0 && selectedItemIndex < ticketItems.length) {
            ticketItems[selectedItemIndex].precio = val;
            const item = ticketItems[selectedItemIndex];
            item.importe = item.cantidad * val * (1 - item.descuento / 100);
            renderTicket();
        }
        document.getElementById('precios-modal').classList.remove('active');
    }

    document.getElementById('precios-ok').addEventListener('click', savePrecio);
    document.querySelectorAll('#precios-cancel, #precios-cancel-btn').forEach(el => {
        el.addEventListener('click', () => document.getElementById('precios-modal').classList.remove('active'));
    });
    document.getElementById('precios-input').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') savePrecio();
        if (e.key === 'Escape') document.getElementById('precios-modal').classList.remove('active');
    });

    // --- Apartado ---
    document.getElementById('btn-apartado').addEventListener('click', () => {
        if (ticketItems.length === 0) {
            showToast('El ticket está vacío', 'warning');
            return;
        }
        if (confirm('¿Desea registrar este ticket como APARTADO? Se cobrará el 50% de anticipo.')) {
            const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
            showToast(`Apartado registrado. Anticipo requerido: L. ${(total * 0.5).toFixed(2)}`, 'success');
            ticketItems = [];
            selectedItemIndex = -1;
            renderTicket();
        }
    });

    // --- Devolución (F9) ---
    document.getElementById('btn-devolucion').addEventListener('click', async () => {
        const codigo = prompt('Ingrese el código del producto a devolver:');
        if (!codigo) return;

        try {
            const response = await fetch(`/api/productos/buscar?q=${encodeURIComponent(codigo)}`);
            const productos = await response.json();
            if (productos.length === 0) {
                showToast('Producto no encontrado', 'error');
                return;
            }
            const prod = productos[0];
            const cant = parseInt(prompt(`Cantidad a devolver de ${prod.descripcion}:`, '1')) || 1;
            ticketItems.push({
                id: prod.id,
                codigo: prod.codigo,
                descripcion: prod.descripcion + ' (DEVOLUCIÓN)',
                precio: -prod.precio,
                cantidad: cant,
                descuento: 0,
                importe: -prod.precio * cant
            });
            renderTicket();
            showToast('Devolución agregada al ticket', 'success');
        } catch (e) {
            console.error(e);
        }
    });

    // --- Cotizar (desde action grid) ---
    document.getElementById('btn-cotizar-action').addEventListener('click', () => {
        ticketMode = 'cotizar';
        document.getElementById('doc-type-select').value = 'ticket';
        updateCobrarLabel();
        showToast('Modo Cotización activado', 'info');
    });

    // --- Puntos (Canje de puntos lealtad) ---
    document.getElementById('btn-puntos').addEventListener('click', async () => {
        if (!selectedClienteId) {
            showToast('Seleccione un cliente primero (F4)', 'warning');
            return;
        }
        const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
        const pts = prompt(`Cliente: ${clienteNombre}\nTotal: L. ${total.toFixed(2)}\n¿Cuántos puntos desea canjear? (100 pts = L.1)`);
        const puntos = parseInt(pts);
        if (!puntos || puntos <= 0) return;
        try {
            const r = await fetch(`/api/clientes/${selectedClienteId}/canjear-puntos`, {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({puntos, venta_id: null, valor_punto: 0.01})
            });
            const data = await r.json();
            if (r.ok) {
                showToast(`Canje exitoso: -L. ${data.descuento.toFixed(2)} (${puntos} pts). Restan: ${data.puntos_restantes}`, 'success');
            } else {
                showToast(data.error || 'Error', 'error');
            }
        } catch(e) { showToast('Error de conexión', 'error'); }
    });

    // --- Cupón (Validar y aplicar) ---
    document.getElementById('btn-cupon').addEventListener('click', async () => {
        const codigo = prompt('Ingrese código del cupón:');
        if (!codigo) return;
        const total = ticketItems.reduce((acc, item) => acc + item.importe, 0);
        try {
            const r = await fetch('/api/cupones/validar', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({codigo: codigo.toUpperCase(), total_venta: total})
            });
            const data = await r.json();
            if (data.valido) {
                if (confirm(`Cupón válido: ${data.tipo === 'Fijo' ? 'L.' : ''}${data.descuento}${data.tipo === 'Porcentaje' ? '%' : ''} de descuento. ¿Aplicar?`)) {
                    await fetch(`/api/cupones/${data.cupon_id}/usar`, { method: 'POST' });
                    showToast(`Cupón aplicado: -L. ${data.descuento.toFixed(2)}`, 'success');
                }
            } else {
                showToast(data.error || 'Cupón inválido', 'warning');
            }
        } catch(e) { showToast('Error de conexión', 'error'); }
    });

    // --- Toast System ---
    function showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        container.appendChild(toast);
        setTimeout(() => {
            toast.classList.add('toast-fade');
            setTimeout(() => toast.remove(), 300);
        }, 2500);
    }

    // --- Keyboard Shortcuts ---
    window.addEventListener('keydown', (e) => {
        const activeModals = document.querySelectorAll('.modal-overlay.active');

        // Escape siempre cierra modales
        if (e.key === 'Escape' && activeModals.length > 0) {
            e.preventDefault();
            activeModals.forEach(m => m.classList.remove('active'));
            return;
        }

        // F1-F9 para seleccionar método de pago en el modal de cobro
        if (document.getElementById('efectivo-modal').classList.contains('active')) {
            const methodMap = {
                'F1': 'efectivo', 'F2': 'debito', 'F3': 'credito',
                'F4': 'transferencia', 'F5': 'cheque', 'F6': 'credito-tienda',
                'F7': 'combinado', 'F8': 'apartar', 'F9': 'monedero'
            };
            if (methodMap[e.key]) {
                e.preventDefault();
                selectPaymentMethod(methodMap[e.key]);
                return;
            }
            return; // Si el modal de cobro está abierto, ignorar el resto
        }

        // Si otro modal está abierto, solo permitir Escape (ya manejado arriba)
        if (activeModals.length > 0) return;

        switch (e.key) {
            case 'F12': e.preventDefault(); btnCobrar.click(); break;
            case 'F3': e.preventDefault(); document.getElementById('btn-cantidad').click(); break;
            case 'F4': e.preventDefault(); document.getElementById('btn-cliente').click(); break;
            case 'F5': e.preventDefault(); document.getElementById('btn-descuento').click(); break;
            case 'F2': e.preventDefault(); document.getElementById('btn-generico').click(); break;
            case 'F8': e.preventDefault(); document.getElementById('btn-turno').click(); break;
            case 'F9': e.preventDefault(); document.getElementById('btn-devolucion').click(); break;
        }
        if (e.altKey && e.key === 'p') { e.preventDefault(); document.getElementById('btn-catalogo').click(); }

        // +/- to adjust quantity of selected item
        if ((e.key === '+' || e.key === '=') && selectedItemIndex >= 0 && selectedItemIndex < ticketItems.length) {
            e.preventDefault();
            ticketItems[selectedItemIndex].cantidad += 1;
            const item = ticketItems[selectedItemIndex];
            item.importe = item.cantidad * item.precio * (1 - item.descuento / 100);
            renderTicket();
        }
        if (e.key === '-' && selectedItemIndex >= 0 && selectedItemIndex < ticketItems.length) {
            e.preventDefault();
            const item = ticketItems[selectedItemIndex];
            if (item.cantidad > 1) {
                item.cantidad -= 1;
                item.importe = item.cantidad * item.precio * (1 - item.descuento / 100);
                renderTicket();
            }
        }

        // Supr / Delete to remove selected item
        if ((e.key === 'Delete' || e.key === 'Supr') && selectedItemIndex >= 0 && selectedItemIndex < ticketItems.length) {
            e.preventDefault();
            removeItemFromTicket(selectedItemIndex);
        }
    });

    // Focus search on load
    searchInput.focus();
});
