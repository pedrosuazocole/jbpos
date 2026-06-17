let cotizaciones = [];
let selectedId = null;
let searchTimer = null;

function mostrarToast(mensaje, tipo = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${tipo}`;
    toast.innerHTML = `<i data-lucide="${tipo === 'success' ? 'check-circle' : tipo === 'error' ? 'alert-circle' : 'info'}"></i> ${mensaje}`;
    container.appendChild(toast);
    lucide.createIcons({ scope: toast });
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 3000);
}

async function cargarCotizaciones(search = '') {
    const tbody = document.getElementById('cotizaciones-body');
    const empty = document.getElementById('empty-state');
    const loading = document.getElementById('loading-state');
    const count = document.getElementById('cotizaciones-count');

    loading.style.display = 'flex';
    empty.style.display = 'none';
    tbody.innerHTML = '';

    try {
        const params = search ? `?search=${encodeURIComponent(search)}` : '';
        const res = await fetch(`/api/ventas/cotizaciones${params}`);
        cotizaciones = await res.json();

        loading.style.display = 'none';
        count.textContent = `${cotizaciones.length} cotización(es) pendiente(s)`;

        if (cotizaciones.length === 0) {
            empty.style.display = 'flex';
            return;
        }

        tbody.innerHTML = cotizaciones.map(c => `
            <tr onclick="verDetalle(${c.id})">
                <td><strong>${c.numero}</strong></td>
                <td>${c.cliente_nombre}</td>
                <td>${c.fecha ? new Date(c.fecha).toLocaleDateString('es-ES') : '-'}</td>
                <td>${c.vendedor || '-'}</td>
                <td style="text-align:right;font-weight:600;">L. ${c.total.toFixed(2)}</td>
                <td style="text-align:center;">
                    <button class="btn btn-sm btn-success" onclick="event.stopPropagation();verDetalle(${c.id})">
                        <i data-lucide="file-check" style="width:14px;"></i> Facturar
                    </button>
                </td>
            </tr>
        `).join('');
        lucide.createIcons();
    } catch (e) {
        loading.style.display = 'none';
        empty.style.display = 'flex';
        empty.innerHTML = `<i data-lucide="alert-circle" style="width:48px;height:48px;"></i><p>Error al cargar</p><span>${e.message}</span>`;
        lucide.createIcons();
    }
}

async function verDetalle(id) {
    selectedId = id;
    const modal = document.getElementById('detalle-modal');
    modal.style.display = 'flex';

    document.getElementById('detalle-body').innerHTML = '<tr><td colspan="5" style="text-align:center;padding:2rem;color:#9ca3af;">Cargando...</td></tr>';

    try {
        const res = await fetch(`/api/ventas/${id}/detalles`);
        const v = await res.json();

        document.getElementById('detalle-numero').textContent = v.numero;
        document.getElementById('detalle-cliente').textContent = v.cliente_nombre;
        document.getElementById('detalle-fecha').textContent = v.fecha ? new Date(v.fecha).toLocaleDateString('es-ES', { year: 'numeric', month: 'long', day: 'numeric' }) : '-';
        document.getElementById('detalle-vendedor').textContent = v.vendedor || '-';
        document.getElementById('detalle-estado').innerHTML = `<span class="badge badge-cotizacion">${v.estado}</span>`;
        document.getElementById('detalle-total').textContent = v.total.toFixed(2);

        const notasEl = document.getElementById('detalle-notas');
        if (v.notas) {
            notasEl.textContent = `📝 ${v.notas}`;
            notasEl.style.display = 'block';
        } else {
            notasEl.style.display = 'none';
        }

        const tbody = document.getElementById('detalle-body');
        tbody.innerHTML = v.detalles.map(d => `
            <tr>
                <td>${d.producto_descripcion}</td>
                <td style="color:var(--text-muted);">${d.producto_codigo}</td>
                <td style="text-align:center;">${d.cantidad}</td>
                <td style="text-align:right;">L. ${d.precio_unitario.toFixed(2)}</td>
                <td style="text-align:right;font-weight:600;">L. ${d.subtotal.toFixed(2)}</td>
            </tr>
        `).join('');

        document.getElementById('facturar-btn').disabled = false;
        document.getElementById('facturar-btn').innerHTML = '<i data-lucide="file-check" style="width:16px;"></i> Facturar ahora';
        lucide.createIcons();
    } catch (e) {
        document.getElementById('detalle-body').innerHTML = `<tr><td colspan="5" style="text-align:center;padding:2rem;color:#dc2626;">Error: ${e.message}</td></tr>`;
        document.getElementById('facturar-btn').disabled = true;
    }
}

function cerrarDetalle() {
    document.getElementById('detalle-modal').style.display = 'none';
    selectedId = null;
}

async function facturar() {
    if (!selectedId) return;

    const btn = document.getElementById('facturar-btn');
    btn.disabled = true;
    btn.innerHTML = '<i data-lucide="loader-2" style="width:16px;animation:spin 1s linear infinite;"></i> Procesando...';
    lucide.createIcons();

    try {
        const res = await fetch(`/api/ventas/${selectedId}/facturar`, { method: 'POST' });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error);

        mostrarToast(data.mensaje, 'success');
        cerrarDetalle();
        const search = document.getElementById('search-input').value;
        cargarCotizaciones(search);
    } catch (e) {
        mostrarToast(e.message, 'error');
        btn.disabled = false;
        btn.innerHTML = '<i data-lucide="file-check" style="width:16px;"></i> Facturar ahora';
        lucide.createIcons();
    }
}

// Init
document.addEventListener('DOMContentLoaded', () => {
    cargarCotizaciones();

    const searchInput = document.getElementById('search-input');
    searchInput.addEventListener('input', () => {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {
            cargarCotizaciones(searchInput.value);
        }, 300);
    });

    document.getElementById('refresh-btn').addEventListener('click', () => {
        cargarCotizaciones(searchInput.value);
    });

    // Close modal on overlay click
    document.getElementById('detalle-modal').addEventListener('click', (e) => {
        if (e.target === e.currentTarget) cerrarDetalle();
    });

    // Keyboard: Escape to close modal
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') cerrarDetalle();
    });
});
