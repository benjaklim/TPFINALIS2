import sys, os
# Agregamos la carpeta 'core' al path para que los imports funcionen
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from observer_manager import ObserverManager
from proxy_service import ProxyService
from db_singleton_data import DataDB
from db_singleton_log import LogDB
import json
import socket

# Mock de socket para pruebas
class MockSocket:
    def __init__(self):
        self.received = []

    def sendall(self, payload: bytes):
        self.received.append(payload)

# Test completo del ObserverManager
def test_observer_manager():
    print("=== Probando ObserverManager ===")
    
    observer = ObserverManager()

    # Crear clientes simulados
    client1 = MockSocket()
    client2 = MockSocket()

    # Suscribir clientes
    observer.add("uuid1", client1)
    observer.add("uuid2", client2)
    print("Clientes suscritos: uuid1, uuid2")

    # Enviar mensaje de prueba
    test_payload = b'{"event":"update","data":"test"}'
    observer.notify_all(test_payload)

    # Verificar que todos los clientes recibieron el mensaje
    print("client1 recibió:", client1.received)
    print("client2 recibió:", client2.received)

    # Desuscribir un cliente
    observer.remove("uuid1")
    print("uuid1 removido")

    # Enviar otro mensaje
    test_payload2 = b'{"event":"update","data":"test2"}'
    observer.notify_all(test_payload2)

    # Verificar que solo client2 recibe el mensaje
    print("client1 recibió después de remove:", client1.received)
    print("client2 recibió después de remove:", client2.received)

if __name__ == "__main__":
    test_observer_manager()
