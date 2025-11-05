import unittest
import subprocess
import os

class TestMalformedArgs(unittest.TestCase):
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))  # core/testCore
    CLIENT_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', '..', 'main', 'singleton_client.py'))
    SERVER_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', '..', 'main', 'singletonproxyobserver.py'))

    def run_program(self, script_path, args):
        if not os.path.exists(script_path):
            self.fail(f"No se encontró {os.path.basename(script_path)} en: {script_path}")
        cmd = ["python", script_path] + args
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        return result.stdout, result.stderr, result.returncode

    def test_singleton_client_invalid_args(self):
        print("\n=== Probando singleton_client con argumentos malformados ===")
        stdout, stderr, rc = self.run_program(self.CLIENT_PATH, ["--invalid", "param"])
        print("Salida STDOUT:", stdout.strip())
        print("Salida STDERR:", stderr.strip())
        print("Código de salida:", rc)
        self.assertNotEqual(rc, 0, f"El cliente debería fallar con args inválidos.\nSTDOUT:\n{stdout}\nSTDERR:\n{stderr}")

    def test_server_invalid_args(self):
        print("\n=== Probando servidor con argumentos malformados ===")
        stdout, stderr, rc = self.run_program(self.SERVER_PATH, ["--badarg"])
        print("Salida STDOUT:", stdout.strip())
        print("Salida STDERR:", stderr.strip())
        print("Código de salida:", rc)
        self.assertNotEqual(rc, 0, f"El servidor debería fallar con args inválidos.\nSTDOUT:\n{stdout}\nSTDERR:\n{stderr}")

if __name__ == "__main__":
    unittest.main()
