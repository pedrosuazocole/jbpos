document.addEventListener('DOMContentLoaded', () => {
    const tbody = document.getElementById('categorias-tbody');
    const searchInput = document.getElementById('cat-search');
    const btnNueva = document.getElementById('btn-nueva-cat');
    const timeEl = document.getElementById('current-time');
    
    // Modal Elements
    const modal = document.getElementById('cat-modal');
    const btnCloseModal = document.getElementById('btn-close-modal');
    const btnCancelModal = document.getElementById('btn-cancel-modal');
    const form = document.getElementById('cat-form');
    const modalTitle = document.getElementById('modal-title');

    let categorias = [];

    // --- Clock Update ---
    setInterval(() => {
        if(!timeEl) return;
        const now = new Date();
        const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
        timeEl.textContent = now.toLocaleDateString('es-ES', options);
    }, 1000);

    // --- Fetch Data ---
    async function loadCategorias() {
        try {
            const response = await fetch('/api/categorias');
            categorias = await response.json();
            renderTable(categorias);
        } catch (error) {
            console.error('Error:', error);
        }
    }

    // --- Render Table ---
    function renderTable(data) {
        tbody.innerHTML = '';
        data.forEach(c => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${c.id}</td>
                <td><strong>${c.nombre}</strong></td>
                <td><span class="stock-badge" style="background-color:#e0e7ff; color:#3730a3;">${c.departamento || '-'}</span></td>
                <td class="td-actions">
                    <button class="btn-icon" onclick="editCat(${c.id})" title="Editar"><i data-lucide="edit-2"></i></button>
                    <button class="btn-icon delete" onclick="deleteCat(${c.id})" title="Eliminar"><i data-lucide="trash-2"></i></button>
                </td>
            `;
            tbody.appendChild(tr);
        });
        lucide.createIcons();
    }

    // --- Search ---
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase();
        const filtered = categorias.filter(c => 
            c.nombre.toLowerCase().includes(query) || 
            (c.departamento && c.departamento.toLowerCase().includes(query))
        );
        renderTable(filtered);
    });

    // --- Modal Logic ---
    function openModal(editMode = false, data = null) {
        modal.classList.add('active');
        form.reset();
        document.getElementById('form-id').value = '';

        if (editMode && data) {
            modalTitle.textContent = 'Editar Categoría';
            document.getElementById('form-id').value = data.id;
            document.getElementById('form-nombre').value = data.nombre;
            document.getElementById('form-departamento').value = data.departamento || '';
        } else {
            modalTitle.textContent = 'Nueva Categoría';
        }
    }

    function closeModal() {
        modal.classList.remove('active');
    }

    btnNueva.addEventListener('click', () => openModal(false));
    btnCloseModal.addEventListener('click', closeModal);
    btnCancelModal.addEventListener('click', closeModal);

    // Global Functions
    window.editCat = (id) => {
        const c = categorias.find(x => x.id === id);
        if (c) openModal(true, c);
    };

    window.deleteCat = async (id) => {
        if (confirm('¿Estás seguro de eliminar esta categoría?')) {
            try {
                const res = await fetch(`/api/categorias/${id}`, { method: 'DELETE' });
                if (res.ok) {
                    loadCategorias();
                } else {
                    alert('Error al eliminar');
                }
            } catch(e) {
                console.error(e);
            }
        }
    };

    // --- Form Submit ---
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const id = document.getElementById('form-id').value;
        const payload = {
            nombre: document.getElementById('form-nombre').value,
            departamento: document.getElementById('form-departamento').value
        };

        const method = id ? 'PUT' : 'POST';
        const url = id ? `/api/categorias/${id}` : '/api/categorias';

        try {
            const res = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            
            const data = await res.json();
            if (res.ok) {
                closeModal();
                loadCategorias();
            } else {
                alert(data.error || 'Error al guardar');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Error de conexión');
        }
    });

    loadCategorias();
});
