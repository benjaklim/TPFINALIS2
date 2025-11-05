import sys
import os

# Añadimos la carpeta core al path, para que imports internos funcionen
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'core')))


import argparse
import json
import socket
import time
import uuid
import logging

# ==============================
# CONFIGURACIÓN DE LOGGING
# ==============================
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# ==============================
# PARÁMETROS Y ARGUMENTOS
# ==============================
parser = argparse.ArgumentParser(description="Cliente observador del servidor SingleProxyObserverTPFI")
parser.add_argument("-s", "--server", default="localhost", help="Host del servidor (por defecto localhost)")
parser.add_argument("-p", "--port", type=int, default=8080, help="Puerto del servidor (por defecto 8080)")
parser.add_argument("-o", "--output", help="Archivo de salida para guardar las notificaciones")
parser.add_argument("-i", "--input", help="Archivo JSON con los datos de suscripción")
parser.add_argument("-v", "--verbose", action="store_true", help="Modo verboso (muestra detalles adicionales)")
parser.add_argument("--retry", type=int, default=30, help="Tiempo de reintento en segundos (por defecto 30s)")
args = parser.parse_args()

# ==============================
# LECTURA DE ARCHIVO DE SUSCRIPCIÓN
# ==============================
if args.input:
    try:
        with open(args.input, "r", encoding="utf-8") as f:
            subscribe_data = json.load(f)
    except Exception as e:
        logging.error(f"Error al leer el archivo de entrada: {e}")
        exit(1)
else:
    # Si no se pasa archivo, se genera automáticamente
    subscribe_data = {
        "uuid": str(uuid.uuid4()),
        "action": "subscribe"
    }

if args.verbose:
    logging.info(f"Datos de suscripción: {json.dumps(subscribe_data, indent=2)}")

# ==============================
# FUNCIÓN PRINCIPAL DE CONEXIÓN
# ==============================
def connect_and_listen():
    while True:
        try:
            logging.info(f"Conectando a {args.server}:{args.port} ...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((args.server, args.port))

            # Enviar suscripción inicial
            sock.sendall(json.dumps(subscribe_data).encode("utf-8"))
            logging.info("Suscripción enviada. Esperando notificaciones...")

            while True:
                data = sock.recv(4096)
                if not data:
                    raise ConnectionError("Conexión cerrada por el servidor.")

                try:
                    msg = json.loads(data.decode("utf-8"))
                except json.JSONDecodeError:
                    logging.warning(f"Datos no válidos recibidos: {data}")
                    continue

                # Mostrar notificación
                logging.info("Notificación recibida:\n" + json.dumps(msg, indent=2))

                # Guardar notificación en archivo si se pidió
                if args.output:
                    with open(args.output, "w", encoding="utf-8") as f:
                        json.dump(msg, f, indent=2)

        except (ConnectionError, OSError) as e:
            logging.warning(f"Conexión perdida o fallida: {e}")
            logging.info(f"Reintentando en {args.retry} segundos...")
            time.sleep(args.retry)
        finally:
            try:
                sock.close()
            except:
                pass

# ==============================
# EJECUCIÓN PRINCIPAL
# ==============================
if __name__ == "__main__":
    connect_and_listen()
