import unittest
import subprocess
import json
import os

class TestServerDown(unittest.TestCase):
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    CLIENT_PATH = os.path.join(BASE_DIR, "main", "singleton_client.py")

    def run_client(self, input_file, server_port=9999):
        """Ejecuta el cliente apuntando a un servidor que no existe."""
        cmd = ["python", self.CLIENT_PATH, "-i", input_file, "-p", str(server_port), "-v"]
        print(f"[INFO] Ejecutando cliente con archivo {input_file} apuntando al puerto {server_port}...")
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)

        # Filtramos líneas vacías
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        if not lines:
            print("[INFO] No se recibió respuesta del servidor (esperado, está caído).")
            return None, result.stderr

        try:
            data = json.loads(lines[-1])
            print(f"[INFO] Última línea JSON recibida del cliente: {lines[-1]}")
            return data, result.stderr
        except json.JSONDecodeError:
            print(f"[WARNING] No se pudo parsear la respuesta JSON:\n{result.stdout}")
            return None, result.stderr

    def test_client_server_down(self):
        print("\n=== TEST: Cliente intentando conectarse a servidor caído ===")
        input_get = os.path.join(self.BASE_DIR, "samples", "input_get.json")
        data, err = self.run_client(input_get)
        self.assertTrue(
            data is None or data.get("ok") is False,
            f"Cliente no maneja server caído correctamente:\nSTDERR:\n{err}"
        )
        print("=== TEST COMPLETADO: servidor caído manejado correctamente ===\n")

if __name__ == "__main__":
    unittest.main()
