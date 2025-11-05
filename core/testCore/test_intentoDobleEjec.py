import unittest
import subprocess
import os
import time

class TestDoubleServer(unittest.TestCase):
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    SERVER_PATH = os.path.join(BASE_DIR, "main", "singletonproxyobserver.py")

    def test_double_server_start(self):
        print("\n=== TEST: Intento de levantar doble servidor ===")
        env = os.environ.copy()
        env["PYTHONPATH"] = self.BASE_DIR  # <- agregamos la raíz del proyecto

        # Levantamos la primera instancia
        print("[INFO] Iniciando primera instancia del servidor...")
        proc1 = subprocess.Popen(
            ["python", self.SERVER_PATH, "-p", "8080"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env
        )
        time.sleep(1)  # esperamos que inicie
        print("[INFO] Primera instancia iniciada.")

        # Intentamos levantar la segunda instancia
        print("[INFO] Intentando iniciar segunda instancia del servidor en el mismo puerto...")
        proc2 = subprocess.Popen(
            ["python", self.SERVER_PATH, "-p", "8080"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env
        )
        stdout2, stderr2 = proc2.communicate(timeout=5)

        print(f"[INFO] STDOUT segunda instancia:\n{stdout2}")
        print(f"[INFO] STDERR segunda instancia:\n{stderr2}")

        combined_output = (stdout2 + stderr2).lower()
        self.assertTrue(
            "address already in use" in combined_output
            or "cannot assign requested address" in combined_output
            or "solo se permite un uso de cada dirección de socket" in combined_output,
            f"La segunda instancia del servidor debería fallar:\n{stdout2}\n{stderr2}"
        )

        # Cerramos la primera instancia
        print("[INFO] Cerrando primera instancia del servidor...")
        proc1.terminate()
        proc1.wait()
        print("=== TEST COMPLETADO: doble ejecución detectada correctamente ===\n")

if __name__ == "__main__":
    unittest.main()
