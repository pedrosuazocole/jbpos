document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('checador-input');
    const resultDiv = document.getElementById('checador-result');
    const errorDiv = document.getElementById('checador-error');
    let timeoutId = null;

    async function buscarPrecio(query) {
        if (!query.trim()) {
            resultDiv.classList.remove('visible');
            errorDiv.classList.remove('visible');
            return;
        }

        try {
            const res = await fetch(`/api/productos/buscar?q=${encodeURIComponent(query.trim())}`);
            const productos = await res.json();

            if (productos.length === 0) {
                resultDiv.classList.remove('visible');
                errorDiv.classList.add('visible');
                return;
            }

            const p = productos[0];
            errorDiv.classList.remove('visible');
            document.getElementById('ch-producto').textContent = p.descripcion;
            document.getElementById('ch-codigo').textContent = `Código: ${p.codigo}`;
            document.getElementById('ch-precio').textContent = `L. ${p.precio.toFixed(2)}`;
            document.getElementById('ch-stock').textContent = p.stock;
            document.getElementById('ch-costo').textContent = `L. ${(p.precio_compra || 0).toFixed(2)}`;
            document.getElementById('ch-categoria').textContent = p.categoria || 'Sin categoría';
            resultDiv.classList.add('visible');
        } catch (e) {
            console.error(e);
        }
    }

    // Buscar en tiempo real mientras escribe
    input.addEventListener('input', () => {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => buscarPrecio(input.value), 200);
    });

    // Enter busca inmediatamente
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            clearTimeout(timeoutId);
            buscarPrecio(input.value);
        }
        if (e.key === 'Escape') {
            input.value = '';
            resultDiv.classList.remove('visible');
            errorDiv.classList.remove('visible');
        }
    });
});
