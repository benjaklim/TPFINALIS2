import sys, os
# Agregamos la carpeta 'core' al path para que los imports funcionen
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db_singleton_data import DataDB
from db_singleton_log import LogDB
from decimal import Decimal
import json

def clean_item(o):
    """
    Convierte los Decimals de DynamoDB a int o float para que json.dumps funcione.
    """
    if isinstance(o, dict):
        return {k: clean_item(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean_item(x) for x in o]
    if isinstance(o, Decimal):
        return int(o) if o % 1 == 0 else float(o)
    return o

def test_singletons():
    # --- Instancias Singleton ---
    data_db = DataDB.instance()
    log_db = LogDB.instance()

    # --- 1. Crear un registro de prueba ---
    test_item = {
        "id": "TEST-001345",
        "cp": "1034500",
        "CUIT": "30-12343455678-9",
        "domicilio": "Calle Fa435lsa 123",
        "telefono": "123345456789",
    }

    # --- 2. Guardarlo en la DB ---
    saved_item = data_db.set_item(test_item)
    print("Registro guardado en CorporateData:")
    print(json.dumps(clean_item(saved_item), indent=2))

    # --- 3. Registrar auditoría ---
    session_id = "TEST-SESSION-001"
    log_db.log(uuid="123456789012345", session=session_id, action="set", id=test_item["id"])
    print(f"Log registrado para acción 'set' con session {session_id}")

    # --- 4. Recuperar el registro ---
    retrieved_item = data_db.get("TEST-001")
    print("Registro recuperado de CorporateData:")
    print(json.dumps(clean_item(retrieved_item), indent=2))

    # --- 5. Listar todos los registros ---
    all_items = data_db.scan()
    print(f"Total de registros en CorporateData: {len(all_items)}")
    print(json.dumps(clean_item(all_items), indent=2))

if __name__ == "__main__":
    test_singletons()
