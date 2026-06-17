document.addEventListener('DOMContentLoaded', () => {
    const tbody = document.getElementById('proveedores-tbody');
    const searchInput = document.getElementById('prov-search');
    const btnNuevo = document.getElementById('btn-nuevo-prov');
    const timeEl = document.getElementById('current-time');
    
    // Modal Elements
    const modal = document.getElementById('prov-modal');
    const btnCloseModal = document.getElementById('btn-close-modal');
    const btnCancelModal = document.getElementById('btn-cancel-modal');
    const form = document.getElementById('prov-form');
    const modalTitle = document.getElementById('modal-title');

    let proveedores = [];

    // --- Clock Update ---
    setInterval(() => {
        if(!timeEl) return;
        const now = new Date();
        const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
        timeEl.textContent = now.toLocaleDateString('es-ES', options);
    }, 1000);

    // --- Fetch Data ---
    async function loadProveedores() {
        try {
            const response = await fetch('/api/proveedores');
            proveedores = await response.json();
            renderTable(proveedores);
        } catch (error) {
            console.error('Error:', error);
        }
    }

    // --- Render Table ---
    function renderTable(data) {
        tbody.innerHTML = '';
        data.forEach(p => {
            const tr = document.createElement('tr');
            let pagoHtml = p.tipo_pago === 'Crédito' ? 
                `<span class="stock-badge" style="background-color:#fee2e2; color:#b91c1c;">Crédito (${p.dias_credito} días)</span>` : 
                `<span class="stock-badge" style="background-color:#dcfce7; color:#15803d;">Contado</span>`;
                
            tr.innerHTML = `
                <td><strong>${p.nombre}</strong></td>
                <td>${p.rtn || '-'}</td>
                <td>${p.contacto || '-'}</td>
                <td>${pagoHtml}</td>
                <td>${p.telefono || '-'}</td>
                <td class="td-actions">
                    <button class="btn-icon" onclick="editProv(${p.id})" title="Editar"><i data-lucide="edit-2"></i></button>
                    <button class="btn-icon delete" onclick="deleteProv(${p.id})" title="Eliminar"><i data-lucide="trash-2"></i></button>
                </td>
            `;
            tbody.appendChild(tr);
        });
        lucide.createIcons();
    }

    // --- Search ---
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        const filtered = proveedores.filter(p => 
            p.nombre.toLowerCase().includes(query) || 
            (p.rtn && p.rtn.toLowerCase().includes(query)) ||
            (p.contacto && p.contacto.toLowerCase().includes(query)) ||
            (p.email && p.email.toLowerCase().includes(query))
        );
        renderTable(filtered);
    });

    // Global Functions
    window.editProv = (id) => {
        window.location.href = `/productos/proveedores/editar/${id}`;
    };

    window.deleteProv = async (id) => {
        if (confirm('¿Estás seguro de eliminar este proveedor?')) {
            try {
                const res = await fetch(`/api/proveedores/${id}`, { method: 'DELETE' });
                if (res.ok) {
                    loadProveedores();
                } else {
                    alert('Error al eliminar');
                }
            } catch(e) {
                console.error(e);
            }
        }
    };

    loadProveedores();
});
