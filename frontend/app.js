const API_URL = "http://127.0.0.1:5000/api";
let tokenJWT = "";

// 1. Función de Login
async function login() {
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const errorP = document.getElementById('loginError');
    
    // Ocultar error previo
    errorP.classList.add('d-none'); 

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email: email, password: password })
        });

        const data = await response.json();

        if (response.ok) {
            tokenJWT = data.token;
            
            // OCULTAR LOGIN y MOSTRAR PANEL USANDO LAS CLASES DE BOOTSTRAP
            document.getElementById('loginSection').classList.add('d-none');
            document.getElementById('systemSection').classList.remove('d-none');
            
            // Cargar todos los datos
            cargarDocumentos();
            cargarReportes();
            cargarTiempos();
        } else {
            errorP.innerText = data.error || "Credenciales incorrectas";
            errorP.classList.remove('d-none');
        }
    } catch (error) {
        errorP.innerText = "Error de conexión con el servidor. ¿Está encendido Flask?";
        errorP.classList.remove('d-none');
    }
}

// 2. Función de Logout
function logout() {
    tokenJWT = "";
    // MOSTRAR LOGIN y OCULTAR PANEL
    document.getElementById('loginSection').classList.remove('d-none');
    document.getElementById('systemSection').classList.add('d-none');
}

// 3. Función para cambiar entre pestañas (Documentos/Reportes)
function showTab(tabName, element) {
    document.getElementById('tab-documentos').classList.add('d-none');
    document.getElementById('tab-reportes').classList.add('d-none');
    document.getElementById(`tab-${tabName}`).classList.remove('d-none');

    document.querySelectorAll('.sidebar .nav-link').forEach(link => link.classList.remove('active'));
    element.classList.add('active');
}

// 4. Cargar Tabla de Documentos (Con Fecha)
async function cargarDocumentos() {
    try {
        const response = await fetch(`${API_URL}/documentos`);
        const documentos = await response.json();
        const tbody = document.getElementById('tablaDocumentos');
        tbody.innerHTML = '';

        documentos.forEach(doc => {
            // Formatear la fecha
            const fecha = new Date(doc.fecha_recepcion).toLocaleDateString('es-ES');
            
            // Color del badge según el estado
            let badgeColor = 'bg-secondary';
            if (doc.estado === 'recibido') badgeColor = 'bg-primary';
            if (doc.estado === 'derivado') badgeColor = 'bg-warning text-dark';
            if (doc.estado === 'en_atencion') badgeColor = 'bg-info text-dark';
            if (doc.estado === 'finalizado') badgeColor = 'bg-success';

            tbody.innerHTML += `
                <tr>
                    <td class="fw-bold">${doc.codigo}</td>
                    <td>${fecha}</td>
                    <td>${doc.remitente}</td>
                    <td>${doc.asunto}</td>
                    <td><span class="badge ${badgeColor}">${doc.estado.toUpperCase()}</span></td>
                    <td>${doc.unidad_actual}</td>
                </tr>
            `;
        });
    } catch (error) {
        console.error("Error al cargar documentos:", error);
    }
}

// 5. Cargar Reporte de Pendientes
async function cargarReportes() {
    try {
        const response = await fetch(`${API_URL}/reportes/pendientes`);
        const reportes = await response.json();
        const lista = document.getElementById('listaReportes');
        lista.innerHTML = '';

        reportes.forEach(rep => {
            lista.innerHTML += `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    ${rep.unidad}
                    <span class="badge bg-primary rounded-pill">${rep.pendientes} doc.</span>
                </li>
            `;
        });
    } catch (error) {
        console.error("Error al cargar reportes:", error);
    }
}

// 6. Cargar Reporte de Tiempos
async function cargarTiempos() {
    try {
        const response = await fetch(`${API_URL}/reportes/tiempos`);
        const tiempos = await response.json();
        const lista = document.getElementById('listaTiempos');
        lista.innerHTML = '';

        if (tiempos.length === 0) {
            lista.innerHTML = '<li class="list-group-item text-muted">No hay datos disponibles.</li>';
            return;
        }

        tiempos.forEach(t => {
            lista.innerHTML += `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    ${t.unidad}
                    <span class="badge bg-success rounded-pill">${t.dias_promedio} días</span>
                </li>
            `;
        });
    } catch (error) {
        console.error("Error al cargar tiempos:", error);
    }
}