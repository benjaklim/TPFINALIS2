import sys, os
# Agregamos la carpeta 'core' al path para que los imports funcionen
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from db_singleton_log import LogDB
from utils import new_session_id, cpu_uuid
import json

def test_logs():
    log_db = LogDB.instance()

    # 1️⃣ Generamos datos de prueba
    test_uuid = cpu_uuid()          # 15 dígitos
    test_session = new_session_id() # uuid4
    test_action = "test_log"
    extra = {"id": "TEST-001"}     # ejemplo de campo extra

    # 2️⃣ Guardamos log
    log_db.log(test_uuid, test_session, test_action, **extra)
    print("Log de prueba insertado.")

    # 3️⃣ Leemos todos los logs
    logs = log_db.get_all_logs()
    print(f"\nTotal de logs en la tabla: {len(logs)}")
    
    # 4️⃣ Mostramos los últimos 5 logs (o todos si pocos)
    for log in logs[-5:]:
        print(json.dumps(log, indent=2))

if __name__ == "__main__":
    test_logs()
