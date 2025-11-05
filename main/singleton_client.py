import sys
import os

# Añadimos la carpeta core al path, para que imports internos funcionen
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'core')))

import json
import socket
import argparse
import logging
from threading import Lock


class _SingletonClient:
    """
    Cliente TCP Singleton para interactuar con el servidor SingleProxyObserverTPFI.
    """
    def __init__(self, host="localhost", port=8080):
        self.host = host
        self.port = port

    def send_request(self, request: dict) -> dict:
        """
        Envía un JSON al servidor y devuelve la respuesta como dict.
        Maneja JSON grandes o fragmentados.
        """
        try:
            with socket.create_connection((self.host, self.port), timeout=10) as s:
                data = json.dumps(request).encode("utf-8")
                s.sendall(data)

                # Recibimos hasta que termine la respuesta completa
                resp_data = b""
                s.settimeout(10)
                while True:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    resp_data += chunk
                    try:
                        return json.loads(resp_data.decode("utf-8"))
                    except json.JSONDecodeError:
                        continue  # seguimos leyendo hasta completar el JSON

                # Si llega hasta acá, no se pudo decodificar
                raise RuntimeError("Respuesta incompleta o mal formada del servidor.")

        except Exception as e:
            logging.exception("Error al comunicarse con el servidor:")
            return {"ok": False, "error": str(e)}


class SingletonClient:
    """
    Singleton público para el cliente.
    """
    _instance = None
    _lock = Lock()

    @classmethod
    def instance(cls, host="localhost", port=8080) -> _SingletonClient:
        with cls._lock:
            if cls._instance is None:
                cls._instance = _SingletonClient(host, port)
            return cls._instance


def build_argparser():
    ap = argparse.ArgumentParser(description="Cliente Singleton para CorporateData")
    ap.add_argument("-i", "--input", required=True, help="Archivo JSON de entrada")
    ap.add_argument("-o", "--output", help="Archivo JSON de salida (opcional)")
    ap.add_argument("-v", "--verbose", action="store_true", help="Muestra logs detallados")
    ap.add_argument("--host", default="localhost", help="Host del servidor (default localhost)")
    ap.add_argument("--port", type=int, default=8080, help="Puerto TCP (default 8080)")
    return ap


def setup_logging(verbose: bool):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(message)s")


def main():
    args = build_argparser().parse_args()
    setup_logging(args.verbose)

    # Cargar archivo de entrada
    try:
        with open(args.input, "r", encoding="utf-8") as f:
            request = json.load(f)
    except Exception as e:
        print(f"[ERROR] No se pudo leer el archivo de entrada: {e}")
        return

    # Obtener instancia singleton del cliente
    client = SingletonClient.instance(args.host, args.port)

    # Enviar petición y obtener respuesta
    logging.info(f"Enviando petición al servidor {args.host}:{args.port} ...")
    response = client.send_request(request)

    # Guardar o imprimir resultado
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(response, f, indent=2, ensure_ascii=False)
            print(f"Respuesta guardada en {args.output}")
        except Exception as e:
            print(f"[ERROR] No se pudo escribir el archivo de salida: {e}")
    else:
        print(json.dumps(response, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
