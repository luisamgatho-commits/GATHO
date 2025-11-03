from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pymodbus.client.sync import ModbusTcpClient
import uvicorn

app = FastAPI(title="Dashboard PLC PM5072")

# Configuración del PLC
PLC_IP = "192.168.5.29"  # Cambia a tu IP
PLC_PORT = 502
client = ModbusTcpClient(PLC_IP, port=PLC_PORT)

# Página principal (HTML embebido con diseño profesional)
@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    html_content = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard PLC PM5072</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #0d1117 40%, #1a1f25 100%);
                color: #e6e6e6;
                margin: 0;
                padding: 0;
                height: 100vh;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: flex-start;
            }

            h1 {
                text-align: center;
                color: #00c2ff;
                margin-top: 25px;
                font-size: 2em;
                letter-spacing: 1px;
            }

            .container {
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 30px;
                margin-top: 20px;
            }

            .card {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(0, 194, 255, 0.4);
                border-radius: 15px;
                padding: 25px;
                width: 90%;
                max-width: 600px;
                box-shadow: 0 0 20px rgba(0, 194, 255, 0.1);
                transition: all 0.3s ease;
            }

            .card:hover {
                box-shadow: 0 0 25px rgba(0, 194, 255, 0.4);
                transform: scale(1.02);
            }

            h2 {
                color: #00c2ff;
                text-align: center;
                margin-bottom: 15px;
                border-bottom: 1px solid rgba(0, 194, 255, 0.4);
                padding-bottom: 5px;
            }

            #motorStatus {
                font-size: 2em;
                font-weight: bold;
                text-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
            }

            canvas {
                background-color: #1e252b;
                border-radius: 10px;
                padding: 10px;
            }

            footer {
                position: absolute;
                bottom: 10px;
                font-size: 0.85em;
                color: #aaa;
                text-align: center;
            }

            .status-led {
                width: 15px;
                height: 15px;
                border-radius: 50%;
                display: inline-block;
                margin-right: 8px;
                box-shadow: 0 0 10px;
            }

            .led-on { background-color: #00ff6a; box-shadow: 0 0 15px #00ff6a; }
            .led-off { background-color: #ff0033; box-shadow: 0 0 15px #ff0033; }

            .header-bar {
                width: 100%;
                background: #11161c;
                padding: 15px 0;
                box-shadow: 0 3px 10px rgba(0,0,0,0.4);
                border-bottom: 2px solid #00c2ff;
                text-align: center;
            }
        </style>
    </head>

    <body>
        <div class="header-bar">
            <h1>⚙️ Panel de Control — PLC PM5072</h1>
        </div>

        <div class="container">
            <div class="card">
                <h2>Presión del Sistema</h2>
                <canvas id="presionChart" width="400" height="200"></canvas>
            </div>

            <div class="card">
                <h2>Estado del Motor</h2>
                <div id="motorStatus">Cargando...</div>
                <div style="margin-top:10px;">
                    <span id="ledMotor" class="status-led led-off"></span>
                    <span id="estadoTexto">Sin conexión</span>
                </div>
            </div>
        </div>

        <footer>
            Desarrollado por <b>Luigui</b> — Ingeniería Mecatrónica | 2025
        </footer>

        <script>
            const presionCtx = document.getElementById('presionChart').getContext('2d');
            const presionChart = new Chart(presionCtx, {
                type: 'line',
                data: { 
                    labels: [], 
                    datasets: [{
                        label: 'Presión (bar)',
                        data: [],
                        borderColor: '#00c2ff',
                        backgroundColor: 'rgba(0,194,255,0.2)',
                        fill: true,
                        tension: 0.3
                    }]
                },
                options: { 
                    responsive: true, 
                    animation: false,
                    scales: { 
                        x: { display: true, ticks:{color:'#aaa'} },
                        y: { display: true, min: 0, ticks:{color:'#aaa'} }
                    },
                    plugins:{ legend:{ labels:{ color:'#e6e6e6' } } }
                }
            });

            function actualizarDatos() {
                fetch('/datos')
                    .then(response => response.json())
                    .then(data => {
                        if(data.error) { console.error(data.error); return; }

                        const now = new Date().toLocaleTimeString();
                        presionChart.data.labels.push(now);
                        presionChart.data.datasets[0].data.push(data.PRESION);

                        if(presionChart.data.labels.length > 20) {
                            presionChart.data.labels.shift();
                            presionChart.data.datasets[0].data.shift();
                        }
                        presionChart.update();

                        const motorDiv = document.getElementById('motorStatus');
                        const ledMotor = document.getElementById('ledMotor');
                        const estadoTexto = document.getElementById('estadoTexto');

                        motorDiv.textContent = data.MOTOR;
                        if (data.MOTOR === "Encendido") {
                            motorDiv.style.color = "#00ff6a";
                            ledMotor.className = "status-led led-on";
                            estadoTexto.textContent = "Motor activo";
                        } else {
                            motorDiv.style.color = "#ff0033";
                            ledMotor.className = "status-led led-off";
                            estadoTexto.textContent = "Motor detenido";
                        }
                    })
                    .catch(err => console.error(err));
            }

            setInterval(actualizarDatos, 1000);
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# Endpoint para datos del PLC
@app.get("/datos")
def leer_datos():
    try:
        presion_result = client.read_holding_registers(0, 1)
        motor_result = client.read_holding_registers(2, 1)

        if presion_result.isError() or motor_result.isError():
            return {"error": "Error leyendo registros"}

        presion = presion_result.registers[0]
        motor = motor_result.registers[0]

        return {"PRESION": presion, "MOTOR": "Encendido" if motor else "Apagado"}
    except Exception as e:
        return {"error": str(e)}

# Ejecutar servidor FastAPI
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)