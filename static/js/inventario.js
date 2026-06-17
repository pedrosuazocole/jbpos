document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('catalog-grid');
    const listTbody = document.getElementById('inventory-tbody');
    const searchInput = document.getElementById('inv-search');
    const statTotal = document.getElementById('stat-total-productos');
    const statCosto = document.getElementById('stat-costo');
    const statVentas = document.getElementById('stat-ventas');
    const catalogCount = document.getElementById('catalog-count');
    const timeEl = document.getElementById('current-time');
    const btnGrid = document.getElementById('btn-grid');
    const btnList = document.getElementById('btn-list');

    let productos = [];
    let viewMode = 'grid';

    setInterval(() => {
        const now = new Date();
        timeEl.textContent = now.toLocaleDateString('es-ES', { year:'numeric', month:'short', day:'numeric', hour:'2-digit', minute:'2-digit' });
    }, 1000);

    async function loadInventario() {
        try {
            const response = await fetch('/api/inventario');
            const data = await response.json();
            productos = data.productos;
            statTotal.textContent = data.stats.total_productos;
            statCosto.textContent = `L. ${data.stats.costo_inventario.toFixed(2)}`;
            statVentas.textContent = `L. ${data.stats.ventas_esperadas.toFixed(2)}`;
            renderAll();
        } catch (error) {
            console.error('Error cargando inventario:', error);
        }
    }

    function renderAll() {
        const query = searchInput.value.toLowerCase();
        const filtered = productos.filter(p =>
            p.codigo.toLowerCase().includes(query) ||
            p.descripcion.toLowerCase().includes(query) ||
            (p.categoria && p.categoria.toLowerCase().includes(query))
        );
        catalogCount.textContent = `${filtered.length} de ${productos.length} productos`;
        renderGrid(filtered);
        renderList(filtered);
    }

    function renderGrid(data) {
        grid.innerHTML = '';
        data.forEach(p => {
            const isLowStock = p.stock < p.stock_minimo;
            const card = document.createElement('div');
            card.className = 'prod-card';
            card.innerHTML = `
                <div class="prod-card-img">
                    ${p.imagen_url
                        ? `<div class="prod-card-img-bg" style="background-image:url('${p.imagen_url}')"></div>`
                        : `<div class="prod-card-img-bg no-img"><i data-lucide="image-off"></i></div>`
                    }
                </div>
                <div class="prod-card-body">
                    <div class="prod-card-top">
                        <span class="prod-card-code">${p.codigo}</span>
                        <span class="stock-badge ${isLowStock ? 'stock-low' : 'stock-ok'}">${p.stock} uds</span>
                    </div>
                    <div class="prod-card-name">${p.descripcion}</div>
                    <div class="prod-card-cat">${p.categoria || 'Sin categoría'}</div>
                    <div class="prod-card-price">L. ${p.precio.toFixed(2)}</div>
                </div>
                <div class="prod-card-actions">
                    <button class="btn-icon" onclick="editProduct(${p.id})" title="Editar"><i data-lucide="edit-2"></i></button>
                    <button class="btn-icon delete" onclick="deleteProduct(${p.id})" title="Eliminar"><i data-lucide="trash-2"></i></button>
                </div>
            `;
            grid.appendChild(card);
        });
        lucide.createIcons();
    }

    function renderList(data) {
        listTbody.innerHTML = '';
        data.forEach(p => {
            const isLowStock = p.stock < p.stock_minimo;
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>
                    <div class="list-img">
                        ${p.imagen_url
                            ? `<div class="list-img-bg" style="background-image:url('${p.imagen_url}')"></div>`
                            : `<div class="list-img-bg no-img"><i data-lucide="image-off"></i></div>`
                        }
                    </div>
                </td>
                <td><strong>${p.codigo}</strong></td>
                <td>${p.descripcion}</td>
                <td>${p.categoria || '-'}</td>
                <td><span class="stock-badge ${isLowStock ? 'stock-low' : 'stock-ok'}">${p.stock}</span></td>
                <td><span class="td-price">L. ${p.precio_compra.toFixed(2)}</span></td>
                <td><span class="td-price">L. ${p.precio.toFixed(2)}</span></td>
                <td class="td-actions">
                    <button class="btn-icon" onclick="editProduct(${p.id})" title="Editar"><i data-lucide="edit-2"></i></button>
                    <button class="btn-icon delete" onclick="deleteProduct(${p.id})" title="Eliminar"><i data-lucide="trash-2"></i></button>
                </td>
            `;
            listTbody.appendChild(tr);
        });
        lucide.createIcons();
    }

    searchInput.addEventListener('input', renderAll);

    btnGrid.addEventListener('click', () => {
        viewMode = 'grid';
        btnGrid.classList.add('active');
        btnList.classList.remove('active');
        grid.style.display = '';
        document.getElementById('catalog-list').style.display = 'none';
    });

    btnList.addEventListener('click', () => {
        viewMode = 'list';
        btnList.classList.add('active');
        btnGrid.classList.remove('active');
        grid.style.display = 'none';
        document.getElementById('catalog-list').style.display = '';
    });

    window.editProduct = (id) => { window.location.href = `/productos/editar/${id}`; };

    window.deleteProduct = async (id) => {
        if (confirm('¿Estás seguro de eliminar este producto?')) {
            try {
                const res = await fetch(`/api/productos/${id}`, { method: 'DELETE' });
                if (res.ok) loadInventario();
                else alert('Error al eliminar');
            } catch(e) { console.error(e); }
        }
    };

    loadInventario();
});
