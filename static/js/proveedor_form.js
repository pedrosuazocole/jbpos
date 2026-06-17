document.addEventListener('DOMContentLoaded', () => {
    const provId = document.getElementById('prov-id').value;
    
    const elements = {
        nombre: document.getElementById('nombre'),
        rtn: document.getElementById('rtn'),
        contacto: document.getElementById('contacto'),
        telefono: document.getElementById('telefono'),
        email: document.getElementById('email'),
        direccion: document.getElementById('direccion'),
        tipoPago: document.getElementById('tipo-pago'),
        diasCredito: document.getElementById('dias-credito'),
        diasCreditoContainer: document.getElementById('dias-credito-container')
    };

    const bcName = document.getElementById('bc-name');
    const btnSave = document.getElementById('btn-save');

    // Dynamic Text Updates
    elements.nombre.addEventListener('input', (e) => {
        bcName.textContent = e.target.value || 'Nuevo';
    });

    // Handle Payment Type Change
    elements.tipoPago.addEventListener('change', (e) => {
        if (e.target.value === 'Crédito') {
            elements.diasCreditoContainer.style.display = 'flex';
        } else {
            elements.diasCreditoContainer.style.display = 'none';
            elements.diasCredito.value = 0;
        }
    });

    // Load Data if Edit Mode
    async function loadData() {
        if (!provId) return;
        
        try {
            const res = await fetch(`/api/proveedores/${provId}`);
            if (res.ok) {
                const data = await res.json();
                elements.nombre.value = data.nombre;
                elements.rtn.value = data.rtn || '';
                elements.contacto.value = data.contacto || '';
                elements.telefono.value = data.telefono || '';
                elements.email.value = data.email || '';
                elements.direccion.value = data.direccion || '';
                
                elements.tipoPago.value = data.tipo_pago || 'Contado';
                elements.diasCredito.value = data.dias_credito || 0;
                
                // trigger change event to show/hide days
                elements.tipoPago.dispatchEvent(new Event('change'));

                bcName.textContent = data.nombre;
            } else {
                alert('Error cargando proveedor');
            }
        } catch (e) {
            console.error(e);
        }
    }

    if (provId) {
        loadData();
    }

    // Save Logic
    btnSave.addEventListener('click', async () => {
        const payload = {
            nombre: elements.nombre.value,
            rtn: elements.rtn.value,
            contacto: elements.contacto.value,
            telefono: elements.telefono.value,
            email: elements.email.value,
            direccion: elements.direccion.value,
            tipo_pago: elements.tipoPago.value,
            dias_credito: elements.diasCredito.value
        };

        if (!payload.nombre) {
            alert("El nombre o razón social es requerido.");
            return;
        }

        const method = provId ? 'PUT' : 'POST';
        const url = provId ? `/api/proveedores/${provId}` : '/api/proveedores';

        try {
            const res = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            
            if (res.ok) {
                window.location.href = '/productos/proveedores';
            } else {
                alert(data.error || 'Error al guardar');
            }
        } catch (e) {
            console.error(e);
            alert('Error de conexión');
        }
    });
});
