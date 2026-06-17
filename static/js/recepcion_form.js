document.addEventListener('DOMContentLoaded', () => {
    // Top inputs
    const proveedorSelect = document.getElementById('proveedor_id');
    const fechaInput = document.getElementById('fecha');
    const cxpCheckbox = document.getElementById('generar_cxp');
    const cxpStatus = document.getElementById('cxp-status');

    // Set Date
    const now = new Date();
    const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    fechaInput.value = now.toLocaleDateString('es-ES', options);

    // Toggle CxP text
    cxpCheckbox.addEventListener('change', (e) => {
        if(e.target.checked) {
            cxpStatus.textContent = "(Activado)";
            cxpStatus.style.color = "#0d9488";
        } else {
            cxpStatus.textContent = "(Desactivado)";
            cxpStatus.style.color = "#6b7280";
        }
    });

    // Load Proveedores
    async function loadProveedores() {
        try {
            const res = await fetch('/api/proveedores');
            if(res.ok) {
                const provs = await res.json();
                provs.forEach(p => {
                    const opt = document.createElement('option');
                    opt.value = p.id;
                    opt.textContent = `${p.nombre} ${p.rtn ? '('+p.rtn+')' : ''}`;
                    proveedorSelect.appendChild(opt);
                });
            }
        } catch(e) { console.error(e); }
    }
    loadProveedores();

    // Table and search logic
    const searchInput = document.getElementById('prod-search');
    const searchResults = document.getElementById('search-results');
    const tbody = document.getElementById('detalles-tbody');
    
    let productosDisponibles = [];
    let itemsRecepcion = []; // { id, codigo, nombre, cantidad, lote, caducidad, costo, subtotal }

    // Load all products for search (in a real app, use an autocomplete endpoint)
    async function loadProductos() {
        try {
            const res = await fetch('/api/productos/buscar?q=');
            if(res.ok) {
                productosDisponibles = await res.json();
            }
        } catch(e) { console.error(e); }
    }
    loadProductos();

    // Search bar
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        searchResults.innerHTML = '';
        if(query.length === 0) {
            searchResults.style.display = 'none';
            return;
        }

        const filtered = productosDisponibles.filter(p => 
            (p.descripcion && p.descripcion.toLowerCase().includes(query)) || 
            (p.codigo && p.codigo.toLowerCase().includes(query))
        );

        if(filtered.length > 0) {
            filtered.forEach(p => {
                const div = document.createElement('div');
                div.className = 'search-result-item';
                div.innerHTML = `<span><strong>${p.codigo}</strong> - ${p.descripcion}</span><span>L ${p.precio}</span>`;
                div.addEventListener('click', () => {
                    agregarProducto(p);
                    searchInput.value = '';
                    searchResults.style.display = 'none';
                });
                searchResults.appendChild(div);
            });
            searchResults.style.display = 'block';
        } else {
            searchResults.style.display = 'none';
        }
    });

    // Hide search on click outside
    document.addEventListener('click', (e) => {
        if(!e.target.closest('.search-wrapper')) {
            searchResults.style.display = 'none';
        }
    });

    function agregarProducto(p) {
        // Check if already in list
        const existing = itemsRecepcion.find(i => i.id === p.id);
        if(existing) {
            existing.cantidad += 1;
            existing.subtotal = existing.cantidad * existing.costo;
        } else {
            itemsRecepcion.push({
                id: p.id,
                codigo: p.codigo,
                nombre: p.descripcion,
                cantidad: 1,
                lote: '',
                caducidad: '',
                costo: p.precio_compra || 0.0,
                subtotal: (p.precio_compra || 0.0) * 1
            });
        }
        renderTable();
    }

    function removeProducto(id) {
        itemsRecepcion = itemsRecepcion.filter(i => i.id !== id);
        renderTable();
    }

    function renderTable() {
        tbody.innerHTML = '';
        let globalSubtotal = 0;

        itemsRecepcion.forEach((item, index) => {
            const tr = document.createElement('tr');
            
            // Re-calculate subtotal
            item.subtotal = item.cantidad * item.costo;
            globalSubtotal += item.subtotal;

            tr.innerHTML = `
                <td>${item.codigo}</td>
                <td>${item.nombre}</td>
                <td><input type="number" min="1" value="${item.cantidad}" class="input-qty" data-id="${item.id}"></td>
                <td><input type="text" placeholder="Núm. Lote" value="${item.lote}" class="input-lote" data-id="${item.id}"></td>
                <td><input type="date" value="${item.caducidad}" class="input-caducidad" data-id="${item.id}"></td>
                <td><input type="number" min="0" step="0.01" value="${item.costo}" class="input-costo" data-id="${item.id}"></td>
                <td>L ${item.subtotal.toFixed(2)}</td>
                <td><button class="btn-icon delete" title="Eliminar"><i data-lucide="trash-2"></i></button></td>
            `;

            // Events
            tr.querySelector('.input-qty').addEventListener('input', (e) => {
                item.cantidad = parseFloat(e.target.value) || 0;
                renderTable(); // re-render to update subtotals
            });
            tr.querySelector('.input-lote').addEventListener('input', (e) => {
                item.lote = e.target.value;
            });
            tr.querySelector('.input-caducidad').addEventListener('input', (e) => {
                item.caducidad = e.target.value;
            });
            tr.querySelector('.input-costo').addEventListener('input', (e) => {
                item.costo = parseFloat(e.target.value) || 0;
                renderTable();
            });
            tr.querySelector('.delete').addEventListener('click', () => {
                removeProducto(item.id);
            });

            tbody.appendChild(tr);
        });

        lucide.createIcons();
        updateTotals(globalSubtotal);
    }

    function updateTotals(subtotal) {
        // Assume 15% tax for simplicity, but only if configured. For now, let's keep it simple.
        // Usually, in reception, tax is calculated if the supplier charges it.
        const impuesto = subtotal * 0.15; 
        const total = subtotal + impuesto;

        document.getElementById('lbl-subtotal').textContent = `L ${subtotal.toFixed(2)}`;
        document.getElementById('lbl-impuesto').textContent = `L ${impuesto.toFixed(2)}`;
        document.getElementById('lbl-total').textContent = `L ${total.toFixed(2)}`;

        // Save to hidden vars if needed, or recalculate on save
        window.currentTotals = { subtotal, impuesto, total };
    }

    // Keyboard Shortcuts
    document.addEventListener('keydown', (e) => {
        if(e.ctrlKey && e.key.toLowerCase() === 'g') {
            e.preventDefault();
            document.getElementById('btn-save').click();
        }
        if(e.key === 'Escape') {
            window.location.href = '/productos';
        }
    });

    // Save
    document.getElementById('btn-save').addEventListener('click', async () => {
        if(itemsRecepcion.length === 0) {
            alert('Agregue al menos un producto a la recepción.');
            return;
        }

        const payload = {
            num_factura: document.getElementById('num_factura').value,
            tipo_movimiento: document.getElementById('tipo_movimiento').value,
            proveedor_id: proveedorSelect.value || null,
            comentarios: document.getElementById('comentarios').value,
            generar_cxp: cxpCheckbox.checked,
            subtotal: window.currentTotals?.subtotal || 0,
            impuesto: window.currentTotals?.impuesto || 0,
            total: window.currentTotals?.total || 0,
            productos: itemsRecepcion.map(i => ({
                id: i.id,
                cantidad: i.cantidad,
                costo_unitario: i.costo,
                subtotal: i.subtotal,
                lote: i.lote,
                caducidad: i.caducidad
            }))
        };

        if(payload.generar_cxp && !payload.proveedor_id) {
            alert('Para generar Cuentas por Pagar debe seleccionar un proveedor.');
            return;
        }

        try {
            const res = await fetch('/api/recepcion', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if(res.ok) {
                alert('Recepción guardada exitosamente. El inventario ha sido actualizado.');
                window.location.href = '/productos';
            } else {
                alert(data.error || 'Error al guardar');
            }
        } catch(e) {
            console.error(e);
            alert('Error de red al guardar.');
        }
    });

});
