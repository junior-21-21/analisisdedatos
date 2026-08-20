// Cargar Google Charts
google.charts.load('current', {
  'packages':['geochart'],
});
google.charts.setOnLoadCallback(initMapas);

// Configuración general Chart.js
Chart.defaults.animation.duration = 1000;
Chart.defaults.font.family = "'Segoe UI', 'Roboto', 'Helvetica Neue', sans-serif";

let datosMapasGlobal = null;

let chartConectividad = null;
let chartSeguridad = null;
let chartInfraestructura = null;

// Gráficos de Machine Learning
let mlChartConectividad = null;
let mlChartSeguridad = null;
let mlChartInfraestructura = null;

// Graficos de Analisis Global
let chartTopInt = null;
let chartBrecha = null;
let chartTopSec = null;
let chartCorr = null;
let analisisCargado = false;

document.addEventListener("DOMContentLoaded", function() {
    cargarListaPaises();
    cargarModelosPredictivos('GLOBAL', '🌍 Todo el Mundo (Global)'); // Carga default

    // Event listeners para redibujar el mapa cuando se cambia de pestaña
    document.querySelectorAll('button[data-bs-toggle="tab"]').forEach(tab => {
        tab.addEventListener('shown.bs.tab', function (event) {
            const tabId = event.target.id;
            if (tabId === 'tab-conectividad') dibujarMapa('conectividad', 'mapa_conectividad', ['#e0f3db', '#43a2ca', '#0868ac']);
            else if (tabId === 'tab-seguridad') dibujarMapa('ciberseguridad', 'mapa_seguridad', ['#fee0d2', '#fc9272', '#de2d26']);
            else if (tabId === 'tab-infraestructura') dibujarMapa('infraestructura', 'mapa_infraestructura', ['#fff3e0', '#ffb74d', '#e65100']);
        });
    });
});

// 1. CARGAR DATOS GLOBALES PARA LOS MAPAS
function initMapas() {
    fetch('/api/mapa_mundi')
        .then(response => response.json())
        .then(datosApi => {
            datosMapasGlobal = datosApi;
            dibujarMapa('conectividad', 'mapa_conectividad', ['#e0f3db', '#43a2ca', '#0868ac']);
        })
        .catch(error => console.error("Error cargando mapas:", error));
}

function dibujarMapa(categoria, contenedorId, colores) {
    if (!datosMapasGlobal) return;
    const container = document.getElementById(contenedorId);
    if (!container || container.offsetWidth === 0) return;
    
    var data = google.visualization.arrayToDataTable(datosMapasGlobal[categoria]);
    var options = {
        colorAxis: {colors: colores},
        backgroundColor: '#ffffff',
        datalessRegionColor: '#f5f5f5',
        defaultColor: '#f5f5f5',
        tooltip: {textStyle: {color: '#444'}, showColorCode: true}
    };
    var chart = new google.visualization.GeoChart(container);
    chart.draw(data, options);
}

window.addEventListener('resize', function() {
    if(document.getElementById('panel-conectividad').classList.contains('active')) dibujarMapa('conectividad', 'mapa_conectividad', ['#e0f3db', '#43a2ca', '#0868ac']);
    if(document.getElementById('panel-seguridad').classList.contains('active')) dibujarMapa('ciberseguridad', 'mapa_seguridad', ['#fee0d2', '#fc9272', '#de2d26']);
    if(document.getElementById('panel-infraestructura').classList.contains('active')) dibujarMapa('infraestructura', 'mapa_infraestructura', ['#fff3e0', '#ffb74d', '#e65100']);
});


// 2. CARGAR SELECTOR DE PAISES
function cargarListaPaises() {
    fetch('/api/paises')
        .then(response => response.json())
        .then(paises => {
            const select = document.getElementById('countrySelect');
            paises.forEach(p => {
                const option = document.createElement('option');
                option.value = p.id;
                option.textContent = p.nombre;
                select.appendChild(option);
            });
        });
}

// 3. CARGAR GRAFICOS POR PAIS SELECCIONADO Y KPIs
function cargarDatosPais() {
    const codigo = document.getElementById('countrySelect').value;
    const selectEl = document.getElementById('countrySelect');
    const nombre = selectEl.options[selectEl.selectedIndex].text;
    
    // Ahora mostraremos todo para GLOBAL o para país
    document.querySelectorAll('.country-chart-container').forEach(el => el.style.display = 'block');
    document.querySelectorAll('.country-kpi-container').forEach(el => el.style.display = 'block');
    document.querySelectorAll('.country-name-label').forEach(el => el.textContent = nombre);

    fetch(`/api/datos_pais/${codigo}`)
        .then(response => response.json())
        .then(data => {
            if (chartConectividad) chartConectividad.destroy();
            if (chartSeguridad) chartSeguridad.destroy();
            if (chartInfraestructura) chartInfraestructura.destroy();

            // Calcular KPIs (10 años atras aprox)
            let actualInt = "--", crecInt = "--";
            let actualSeg = "--", crecSeg = "--";
            let actualInf = "--", crecInf = "--";
            
            if(data.anios.length > 0) {
                let lastIdx = data.anios.length - 1;
                let pastIdx = Math.max(0, lastIdx - 10);
                
                // Conectividad KPI
                if(data.internet[lastIdx] !== null) {
                    actualInt = data.internet[lastIdx] + "%";
                    if(data.internet[pastIdx] !== null) {
                        let diff = (data.internet[lastIdx] - data.internet[pastIdx]).toFixed(2);
                        crecInt = diff > 0 ? "+" + diff + "%" : diff + "%";
                    }
                }
                
                // Ciberseguridad KPI
                let maxS = null, pastS = null;
                for(let i=lastIdx; i>=0; i--) { if(data.ciberseguridad[i] !== null && maxS===null) {maxS = data.ciberseguridad[i]; pastIdx = Math.max(0, i-10); pastS = data.ciberseguridad[pastIdx]; break;} }
                if(maxS !== null) {
                    actualSeg = maxS;
                    if(pastS !== null) {
                        let diff = (maxS - pastS).toFixed(2);
                        crecSeg = diff > 0 ? "+" + diff : diff;
                    }
                }
                
                // Infraestructura KPI
                let maxI = null, pastI = null;
                for(let i=lastIdx; i>=0; i--) { if(data.banda_ancha[i] !== null && maxI===null) {maxI = data.banda_ancha[i]; pastIdx = Math.max(0, i-10); pastI = data.banda_ancha[pastIdx]; break;} }
                if(maxI !== null) {
                    actualInf = maxI;
                    if(pastI !== null) {
                        let diff = (maxI - pastI).toFixed(2);
                        crecInf = diff > 0 ? "+" + diff : diff;
                    }
                }
            }
            
            document.getElementById('kpi-con-actual').textContent = actualInt;
            document.getElementById('kpi-con-crecimiento').textContent = crecInt;
            
            document.getElementById('kpi-seg-actual').textContent = actualSeg;
            document.getElementById('kpi-seg-crecimiento').textContent = crecSeg;
            
            document.getElementById('kpi-inf-actual').textContent = actualInf;
            document.getElementById('kpi-inf-crecimiento').textContent = crecInf;

            // Dibujar Históricos
            const ctxConectividad = document.getElementById('chartConectividadPais').getContext('2d');
            chartConectividad = new Chart(ctxConectividad, {
                type: 'line',
                data: {
                    labels: data.anios,
                    datasets: [
                        { label: '% Usuarios Internet', data: data.internet, borderColor: '#0d6efd', tension: 0.3, borderWidth: 3 },
                        { label: 'Celulares (por 100 habs.)', data: data.celular, borderColor: '#198754', borderDash: [5, 5], tension: 0.3, borderWidth: 2 }
                    ]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });

            const ctxSeguridad = document.getElementById('chartSeguridadPais').getContext('2d');
            chartSeguridad = new Chart(ctxSeguridad, {
                type: 'bar',
                data: {
                    labels: data.anios,
                    datasets: [{ label: 'Servidores Seguros (por 1M habs.)', data: data.ciberseguridad, backgroundColor: 'rgba(220, 53, 69, 0.8)' }]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });

            const ctxInfra = document.getElementById('chartInfraestructuraPais').getContext('2d');
            chartInfraestructura = new Chart(ctxInfra, {
                type: 'line',
                data: {
                    labels: data.anios,
                    datasets: [{ label: 'Banda Ancha Fija (Suscripciones)', data: data.banda_ancha, borderColor: '#ffc107', backgroundColor: 'rgba(255, 193, 7, 0.2)', fill: true, tension: 0.3, borderWidth: 3 }]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });
            
            // Actualizar los 3 modelos predictivos
            cargarModelosPredictivos(codigo, nombre);
        });
}

// 4. CARGAR MODELOS PREDICTIVOS
function cargarModelosPredictivos(pais, nombrePais) {
    let labelText = (pais === 'GLOBAL') ? 'Evolución del mundo en ese tema' : nombrePais;
    document.querySelectorAll('.mlContextLabel').forEach(el => el.textContent = labelText);

    renderizarModelo(pais, 'WB_WDI_IT_NET_USER_ZS', 'Conectividad');
    renderizarModelo(pais, 'WB_WDI_IT_NET_SECR_P6', 'Seguridad');
    renderizarModelo(pais, 'WB_WDI_IT_NET_BBND_P2', 'Infraestructura');
}

function renderizarModelo(pais, indicador, categoria) {
    fetch(`/api/prediccion?pais=${pais}&indicador=${indicador}`)
        .then(response => {
            if (!response.ok) throw new Error("Faltan datos");
            return response.json();
        })
        .then(data => {
            document.getElementById(`mlEq${categoria}`).textContent = data.modelo.ecuacion;
            
            document.getElementById(`mlTend${categoria}`).innerHTML = `<strong>Pendiente:</strong> ${data.modelo.pendiente} <br> <strong>Tendencia:</strong> <span class="badge bg-${data.modelo.tendencia === 'CRECIENTE' ? 'success' : 'danger'}">${data.modelo.tendencia}</span>`;
            document.getElementById(`mlInt${categoria}`).textContent = data.modelo.interpretacion;
            
            // Llenar KPI Proyeccion
            let lastProy = data.futuro.y_pred[data.futuro.y_pred.length - 1];
            if(categoria === 'Conectividad') document.getElementById('kpi-con-proyeccion').textContent = lastProy + "%";
            if(categoria === 'Seguridad') document.getElementById('kpi-seg-proyeccion').textContent = lastProy;
            if(categoria === 'Infraestructura') document.getElementById('kpi-inf-proyeccion').textContent = lastProy;

            let canvasId = `mlChart${categoria}`;
            let currentChart = (categoria === 'Conectividad') ? mlChartConectividad : 
                               (categoria === 'Seguridad') ? mlChartSeguridad : mlChartInfraestructura;

            if (currentChart) currentChart.destroy();

            const historicoReal = data.historico.x.map((x, i) => ({x: x, y: data.historico.y[i]}));
            const historicoLinea = data.historico.x.map((x, i) => ({x: x, y: data.historico.y_pred[i]}));
            const futuroLinea = data.futuro.x.map((x, i) => ({x: x, y: data.futuro.y_pred[i]}));

            let colorReal = 'rgba(13, 110, 253, 0.8)';
            if (categoria === 'Seguridad') colorReal = 'rgba(220, 53, 69, 0.8)';
            if (categoria === 'Infraestructura') colorReal = 'rgba(255, 193, 7, 0.8)';
            
            const ctxML = document.getElementById(canvasId).getContext('2d');
            const newChart = new Chart(ctxML, {
                type: 'scatter',
                data: {
                    datasets: [
                        { type: 'scatter', label: 'Datos Reales', data: historicoReal, backgroundColor: colorReal, pointRadius: 6 },
                        { type: 'line', label: 'Línea de Regresión', data: historicoLinea, borderColor: 'rgba(25, 135, 84, 1)', borderWidth: 3, pointRadius: 0, fill: false },
                        { type: 'line', label: 'Proyección 2026-2030', data: futuroLinea, borderColor: 'rgba(0, 0, 0, 0.7)', borderWidth: 3, borderDash: [5, 5], pointRadius: 5, pointBackgroundColor: 'white', fill: false }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { type: 'linear', position: 'bottom', title: {display: true, text: 'Año'} },
                        y: { title: {display: true, text: data.modelo.variable_y} }
                    }
                }
            });

            if (categoria === 'Conectividad') mlChartConectividad = newChart;
            if (categoria === 'Seguridad') mlChartSeguridad = newChart;
            if (categoria === 'Infraestructura') mlChartInfraestructura = newChart;
        })
        .catch(error => {
            document.getElementById(`mlEq${categoria}`).textContent = "ERROR";
            document.getElementById(`mlTend${categoria}`).innerHTML = `<span class="badge bg-secondary">Sin Datos</span>`;
            document.getElementById(`mlInt${categoria}`).textContent = "Este país no tiene suficientes datos históricos.";
            if(categoria === 'Conectividad') document.getElementById('kpi-con-proyeccion').textContent = "--";
            if(categoria === 'Seguridad') document.getElementById('kpi-seg-proyeccion').textContent = "--";
            if(categoria === 'Infraestructura') document.getElementById('kpi-inf-proyeccion').textContent = "--";
            
            let currentChart = (categoria === 'Conectividad') ? mlChartConectividad : 
                               (categoria === 'Seguridad') ? mlChartSeguridad : mlChartInfraestructura;
            if (currentChart) currentChart.destroy();
        });
}

// 5. CARGAR ANÁLISIS GLOBAL
function cargarAnalisisGlobal() {
    if(analisisCargado) return; // Solo cargar una vez
    
    // Top 10 Internet
    fetch('/api/analisis/ranking?indicador=WB_WDI_IT_NET_USER_ZS&orden=DESC')
        .then(res => res.json())
        .then(data => {
            if(chartTopInt) chartTopInt.destroy();
            chartTopInt = new Chart(document.getElementById('chartTopInternet').getContext('2d'), {
                type: 'bar',
                data: { labels: data.paises, datasets: [{ label: '% Internet', data: data.valores, backgroundColor: '#0d6efd' }] },
                options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y' }
            });
        });

    // Peores 10 Internet (Brecha Digital)
    fetch('/api/analisis/ranking?indicador=WB_WDI_IT_NET_USER_ZS&orden=ASC')
        .then(res => res.json())
        .then(data => {
            if(chartBrecha) chartBrecha.destroy();
            chartBrecha = new Chart(document.getElementById('chartBrechaDigital').getContext('2d'), {
                type: 'bar',
                data: { labels: data.paises, datasets: [{ label: '% Internet', data: data.valores, backgroundColor: '#dc3545' }] },
                options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y' }
            });
        });
        
    // Top 10 Servidores Seguros
    fetch('/api/analisis/ranking?indicador=WB_WDI_IT_NET_SECR_P6&orden=DESC')
        .then(res => res.json())
        .then(data => {
            if(chartTopSec) chartTopSec.destroy();
            chartTopSec = new Chart(document.getElementById('chartTopServidores').getContext('2d'), {
                type: 'bar',
                data: { labels: data.paises, datasets: [{ label: 'Servidores por 1M', data: data.valores, backgroundColor: '#212529' }] },
                options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y' }
            });
        });
        
    // Correlacion Banda Ancha vs Internet
    fetch('/api/analisis/correlacion')
        .then(res => res.json())
        .then(data => {
            if(chartCorr) chartCorr.destroy();
            chartCorr = new Chart(document.getElementById('chartCorrelacion').getContext('2d'), {
                type: 'scatter',
                data: {
                    datasets: [{
                        label: 'Países',
                        data: data.scatter_data,
                        backgroundColor: 'rgba(25, 135, 84, 0.6)',
                        pointRadius: 5
                    }]
                },
                options: {
                    responsive: true, maintainAspectRatio: false,
                    scales: {
                        x: { title: {display:true, text:'Banda Ancha Fija (por 100 habs)'} },
                        y: { title: {display:true, text:'Usuarios de Internet (%)'} }
                    }
                }
            });
            analisisCargado = true;
        });
}
