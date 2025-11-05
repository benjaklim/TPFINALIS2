import unittest
import subprocess
import os
import json

class TestMissingData(unittest.TestCase):
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    CLIENT_PATH = os.path.join(BASE_DIR, "main", "singleton_client.py")

    def run_client(self, args):
        """Ejecuta el cliente con argumentos y devuelve stdout, stderr, y código de salida"""
        print(f"\n[INFO] Ejecutando cliente con args: {args}")
        proc = subprocess.Popen(
            ["python", self.CLIENT_PATH] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = proc.communicate(timeout=5)
        print(f"[INFO] STDOUT:\n{stdout}")
        print(f"[INFO] STDERR:\n{stderr}")
        print(f"[INFO] Código de salida: {proc.returncode}\n")
        return stdout, stderr, proc.returncode

    def test_missing_minimum_data(self):
        print("=== TEST: Datos mínimos faltantes ===")
        # Intentamos hacer un 'set' sin enviar los datos mínimos (por ejemplo, sin id)
        args = ["set", "--data", '{"telefono":"123456"}']  # faltaría 'id'
        stdout, stderr, rc = self.run_client(args)

        # Comprobamos que el servidor o cliente devuelva un error
        combined_output = stdout + stderr
        self.assertIn("error", combined_output.lower(), 
                      f"El servidor debería devolver un error por datos faltantes:\n{stdout}\n{stderr}")
        print("=== TEST COMPLETADO: datos faltantes detectados correctamente ===\n")

if __name__ == "__main__":
    unittest.main()
