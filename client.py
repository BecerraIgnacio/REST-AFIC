import sys
from typing import Optional, Tuple

import requests

# Cambia esta URL según la IP/puerto del servidor Flask
SERVER_URL = "http://127.0.0.1:5000"


def prompt_number(label: str) -> float:
    """Solicita un número al usuario y valida la entrada."""
    while True:
        value = input(f"Ingrese {label}: ").strip()
        try:
            return float(value)
        except ValueError:
            print("Entrada invalida, debe ser un numero.")


def menu() -> str:
    print(
        "\nMenu\n"
        "1) Suma\n"
        "2) Resta\n"
        "3) Multiplicacion\n"
        "4) Division\n"
        "5) Probar conexion (ping)\n"
        "0) Salir"
    )
    return input("Elija una opcion: ").strip()


def send_calc(operation: str, a: float, b: float) -> Tuple[Optional[float], Optional[str]]:
    """Envía la petición de cálculo al servidor."""
    url = f"{SERVER_URL}/api/v1/calc"
    payload = {"operation": operation, "a": a, "b": b}
    try:
        response = requests.post(url, json=payload, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("result"), data.get("error")
    except requests.exceptions.RequestException:
        return None, "No se pudo conectar al servidor. Verifique que este en ejecucion y la URL sea correcta."
    except ValueError:
        return None, "Respuesta inesperada del servidor."


def send_ping() -> bool:
    """Verifica si el servidor responde al ping."""
    url = f"{SERVER_URL}/api/v1/ping"
    try:
        response = requests.get(url, timeout=5)
        return response.status_code == 200 and response.json().get("status") == "ok"
    except requests.exceptions.RequestException:
        return False
    except ValueError:
        return False


def main():
    operations = {
        "1": "add",
        "2": "sub",
        "3": "mul",
        "4": "div",
    }

    print(f"Cliente REST de calculadora. Servidor objetivo: {SERVER_URL}")

    while True:
        choice = menu()

        if choice == "0":
            print("Saliendo...")
            sys.exit(0)

        if choice == "5":
            if send_ping():
                print("Servidor operativo.")
            else:
                print("No se recibio respuesta del servidor.")
            continue

        if choice in operations:
            a = prompt_number("el primer numero (a)")
            b = prompt_number("el segundo numero (b)")
            result, error = send_calc(operations[choice], a, b)
            if error is None:
                print(f"Resultado: {result}")
            else:
                print(f"Error: {error}")
            continue

        print("Opcion invalida, intente nuevamente.")


if __name__ == "__main__":
    main()
