document.addEventListener('DOMContentLoaded', () => {
    const prodId = document.getElementById('prod-id').value;
    
    // Inputs
    const elements = {
        descripcion: document.getElementById('descripcion'),
        tipo_producto: document.getElementById('tipo_producto'),
        categoria: document.getElementById('categoria'),
        codigo: document.getElementById('codigo'),
        imagen_url_input: document.getElementById('imagen_url_input'),
        precio: document.getElementById('precio'),
        precio_compra: document.getElementById('precio_compra'),
        impuesto: document.getElementById('impuesto'),
        unidad_medida: document.getElementById('unidad_medida'),
        stock_minimo: document.getElementById('stock_minimo'),
        stock: document.getElementById('stock')
    };

    // Displays
    const displays = {
        bcName: document.getElementById('bc-name'),
        imgPreview: document.getElementById('img-preview'),
        utilidadLps: document.getElementById('utilidad-lps'),
        utilidadPct: document.getElementById('utilidad-pct'),
        stockVal: document.getElementById('stock-val'),
        stockUnitLabel: document.getElementById('stock-unit-label')
    };

    const btnSave = document.getElementById('btn-save');

    // --- Utility Calculation ---
    function calcUtility() {
        const p = parseFloat(elements.precio.value) || 0;
        const c = parseFloat(elements.precio_compra.value) || 0;
        
        const utilLps = p - c;
        let utilPct = 0;
        if (p > 0) {
            utilPct = (utilLps / p) * 100;
        }

        displays.utilidadLps.textContent = utilLps.toFixed(2);
        displays.utilidadPct.textContent = utilPct.toFixed(2) + ' %';

        const colorClass = utilLps >= 0 ? 'profit-green' : 'profit-red';
        displays.utilidadLps.className = colorClass;
        displays.utilidadPct.className = colorClass;
    }

    elements.precio.addEventListener('input', calcUtility);
    elements.precio_compra.addEventListener('input', calcUtility);

    // --- Image Preview ---
    let selectedImageFile = null;
    const fileInput = document.getElementById('imagen_file_input');
    
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            selectedImageFile = file;
            const reader = new FileReader();
            reader.onload = (e) => {
                displays.imgPreview.style.backgroundImage = `url(${e.target.result})`;
                displays.imgPreview.innerHTML = '';
            };
            reader.readAsDataURL(file);
        } else {
            selectedImageFile = null;
            displays.imgPreview.style.backgroundImage = 'none';
            displays.imgPreview.innerHTML = '<i data-lucide="camera" style="width:32px; height:32px;"></i>';
            lucide.createIcons();
        }
    });

    // --- Dynamic Text Updates ---
    elements.descripcion.addEventListener('input', (e) => {
        displays.bcName.textContent = e.target.value || 'Nuevo';
    });

    elements.unidad_medida.addEventListener('change', (e) => {
        displays.stockUnitLabel.textContent = e.target.value;
    });

    elements.stock.addEventListener('input', (e) => {
        displays.stockVal.textContent = parseFloat(e.target.value || 0).toFixed(2);
    });

    // --- Fetch Categories ---
    async function loadCategorias() {
        try {
            const res = await fetch('/api/categorias');
            if (res.ok) {
                const cats = await res.json();
                elements.categoria.innerHTML = '<option value="">Seleccione...</option>';
                cats.forEach(c => {
                    const opt = document.createElement('option');
                    opt.value = c.nombre;
                    opt.textContent = `${c.nombre} (${c.departamento || 'Sin Depto'})`;
                    elements.categoria.appendChild(opt);
                });
            }
        } catch(e) { console.error(e); }
    }

    // --- Load Data if Edit Mode ---
    async function loadData() {
        if (!prodId) return;
        
        try {
            const res = await fetch(`/api/productos/${prodId}`);
            if (res.ok) {
                const data = await res.json();
                
                // Populate fields
                Object.keys(elements).forEach(key => {
                    if(data[key] !== undefined && elements[key]) {
                        elements[key].value = data[key];
                    }
                });

                // Trigger updates
                displays.bcName.textContent = data.descripcion;
                if (data.imagen_url) {
                    displays.imgPreview.style.backgroundImage = `url(${data.imagen_url})`;
                    displays.imgPreview.innerHTML = '';
                }
                calcUtility();
                displays.stockVal.textContent = parseFloat(data.stock || 0).toFixed(2);
                displays.stockUnitLabel.textContent = data.unidad_medida || 'Unidad';

            } else {
                alert('Error cargando producto');
            }
        } catch (e) {
            console.error(e);
        }
    }

    async function init() {
        await loadCategorias();
        if (prodId) {
            await loadData();
        }
    }
    init();

    // --- Save Logic ---
    btnSave.addEventListener('click', async () => {
        const formData = new FormData();
        Object.keys(elements).forEach(key => {
            if (key !== 'imagen_url_input' && elements[key]) {
                formData.append(key, elements[key].value);
            }
        });
        
        if (selectedImageFile) {
            formData.append('imagen', selectedImageFile);
        }

        const method = prodId ? 'PUT' : 'POST';
        const url = prodId ? `/api/productos/${prodId}` : '/api/productos';

        try {
            const res = await fetch(url, {
                method: method,
                body: formData // No Content-Type header so browser sets multipart/form-data boundary
            });
            const data = await res.json();
            
            if (res.ok) {
                // Redirect back to catalog
                window.location.href = '/productos/catalogo';
            } else {
                alert(data.error || 'Error al guardar');
            }
        } catch (e) {
            console.error(e);
            alert('Error de conexión');
        }
    });

});
