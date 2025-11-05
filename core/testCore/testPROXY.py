import sys, os
# Agregamos la carpeta 'core' al path para que los imports funcionen
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


import json
from db_singleton_data import DataDB
from db_singleton_log import LogDB
from proxy_service import ProxyService

# MockObserver para capturar eventos
class MockObserver:
    def __init__(self):
        self.events = []

    def notify_all(self, event):
        print("MockObserver recibió evento:", event)
        self.events.append(event)

def test_proxy_service_complete():
    print("=== Inicializando singletons ===")
    data_db = DataDB.instance()
    log_db = LogDB.instance()
    observer = MockObserver()

    proxy = ProxyService(data_db, log_db, observer)

    # --- 1. Probar handle_set ---
    req_set = {
        "uuid": "TEST-UUID-001",
        "session": "TEST-SESSION-001",
        "id": "TEST-100",
        "cp": "1000",
        "CUIT": "30-12345678-9",
        "domicilio": "Calle Falsa 100"
    }
    print("\n--- SET ---")
    resp_set = proxy.handle_set(req_set)
    print(json.dumps(resp_set, indent=2))

    # Verificamos que el observer recibió el evento
    assert observer.events, "Observer no recibió eventos"
    print("Observer eventos capturados:", observer.events)

    # --- 2. Probar handle_get ---
    print("\n--- GET (existente) ---")
    req_get = {
        "uuid": "TEST-UUID-001",
        "session": "TEST-SESSION-001",
        "id": "TEST-100"
    }
    resp_get = proxy.handle_get(req_get)
    print(json.dumps(resp_get, indent=2))
    assert resp_get["ok"] is True

    # GET de un id que no existe
    print("\n--- GET (no existente) ---")
    req_get_fail = {
        "uuid": "TEST-UUID-001",
        "session": "TEST-SESSION-001",
        "id": "NO-EXISTE"
    }
    resp_get_fail = proxy.handle_get(req_get_fail)
    print(json.dumps(resp_get_fail, indent=2))
    assert resp_get_fail["ok"] is False

    # --- 3. Probar handle_list ---
    print("\n--- LIST ---")
    req_list = {
        "uuid": "TEST-UUID-001",
        "session": "TEST-SESSION-001"
    }
    resp_list = proxy.handle_list(req_list)
    print(f"Total items listados: {len(resp_list['items'])}")
    assert resp_list["ok"] is True

    print("\n=== Test completado correctamente ===")

if __name__ == "__main__":
    test_proxy_service_complete()
