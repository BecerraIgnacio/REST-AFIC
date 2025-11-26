# Calculadora remota REST (Flask + requests)

Solución simple cliente–servidor para prácticas de red y captura de tráfico HTTP. Incluye cliente de consola y cliente web en un único HTML.

## Requisitos

- Python 3.9 o superior.
- Dependencias en `requirements.txt` (Flask y requests).

## Instalación recomendada (entorno virtual)

```bash
cd <ruta_del_proyecto>
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> Nota para distros como Arch (PEP 668): usa el entorno virtual para evitar el error de “externally-managed-environment”.

## Ejecución del servidor

```bash
python server.py
```

Escucha en `0.0.0.0:5000` por defecto. Puedes cambiarlo con variables de entorno:
- `HOST` (ej.: `127.0.0.1`)
- `PORT` (ej.: `8000`)

## Cliente de consola

```bash
python client.py
```

- Menú interactivo (operaciones add/sub/mul/div y ping).
- Edita la constante `SERVER_URL` en `client.py` si el servidor está en otra IP/puerto.

## Cliente web (HTML único)

- Archivo: `web_client.html` con CSS y JS embebidos.
- Opción 1: doble clic y abrir en el navegador.
- Opción 2: servir la carpeta:
  ```bash
  python -m http.server 8000
  ```
  Luego abre `http://127.0.0.1:8000/web_client.html`.
- Asegúrate de que el servidor Flask esté en `http://127.0.0.1:5000` o ajusta la URL en el campo de la página.

## Pruebas rápidas con curl

```bash
curl http://127.0.0.1:5000/api/v1/ping
curl -X POST http://127.0.0.1:5000/api/v1/calc \
  -H "Content-Type: application/json" \
  -d '{"operation":"add","a":2,"b":3}'
```

## Endpoints

- `GET /api/v1/ping` → `{ "status": "ok" }`
- `POST /api/v1/calc` con JSON `{ "operation": "add|sub|mul|div", "a": num, "b": num }`

Respuestas:
- Éxito: `{ "result": <numero>, "error": null }`
- Error validación (400): `{ "result": null, "error": "<descripcion>" }`
- Error interno (500): `{ "result": null, "error": "internal_server_error" }`

Todo el tráfico es HTTP plano para facilitar observación con Wireshark u otras herramientas de red.
