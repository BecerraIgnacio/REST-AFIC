import logging
import os
from typing import Any, Dict, Tuple

from flask import Flask, jsonify, request

# Configuración básica
DEFAULT_HOST = os.getenv("HOST", "0.0.0.0")
DEFAULT_PORT = int(os.getenv("PORT", "5000"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    """Permite llamadas desde navegadores abriendo el HTML local (CORS amplio)."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return response


@app.route("/", methods=["GET"])
def index():
    """Mensaje simple para evitar 404 al abrir la raiz en el navegador."""
    return jsonify(
        {
            "message": "Calculadora remota REST activa",
            "endpoints": {
                "ping": "/api/v1/ping",
                "calc": "/api/v1/calc",
            },
        }
    ), 200


def perform_operation(operation: str, a: float, b: float) -> float:
    """Ejecuta la operación solicitada y devuelve el resultado numérico."""
    if operation == "add":
        return a + b
    if operation == "sub":
        return a - b
    if operation == "mul":
        return a * b
    if operation == "div":
        if b == 0:
            raise ValueError("division_by_zero")
        return a / b
    raise ValueError("invalid_operation")


def validate_payload(payload: Dict[str, Any]) -> Tuple[str, float, float]:
    """Valida y normaliza el JSON de entrada."""
    expected_ops = {"add", "sub", "mul", "div"}
    operation = payload.get("operation")
    a = payload.get("a")
    b = payload.get("b")

    if operation not in expected_ops:
        raise ValueError("operacion invalida, use add | sub | mul | div")

    def is_number(value: Any) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    if not is_number(a) or not is_number(b):
        raise ValueError("a y b deben ser numericos")

    return operation, float(a), float(b)


@app.route("/api/v1/ping", methods=["GET"])
def ping():
    return jsonify({"status": "ok"}), 200


@app.route("/api/v1/calc", methods=["POST"])
def calc():
    client_ip = request.remote_addr or "unknown"
    try:
        payload = request.get_json(force=True, silent=False)
    except Exception:
        logger.warning("JSON invalido recibido de %s", client_ip)
        return jsonify({"result": None, "error": "json_invalido"}), 400

    if not isinstance(payload, dict):
        logger.warning("Cuerpo no es objeto JSON de %s", client_ip)
        return jsonify({"result": None, "error": "json_invalido"}), 400

    try:
        operation, a, b = validate_payload(payload)
        result = perform_operation(operation, a, b)
        logger.info(
            "Operacion=%s a=%s b=%s resultado=%s ip=%s",
            operation,
            a,
            b,
            result,
            client_ip,
        )
        return jsonify({"result": result, "error": None}), 200
    except ValueError as err:
        error_msg = str(err)
        logger.warning(
            "Error de validacion: %s | payload=%s ip=%s", error_msg, payload, client_ip
        )
        if error_msg == "division_by_zero":
            return jsonify({"result": None, "error": "division_por_cero"}), 400
        if error_msg == "invalid_operation":
            return jsonify({"result": None, "error": "operacion_invalida"}), 400
        return jsonify({"result": None, "error": error_msg}), 400
    except Exception as err:  # pragma: no cover - seguridad extra
        logger.error("Error interno: %s | payload=%s ip=%s", err, payload, client_ip)
        return jsonify({"result": None, "error": "internal_server_error"}), 500


if __name__ == "__main__":
    app.run(host=DEFAULT_HOST, port=DEFAULT_PORT)
