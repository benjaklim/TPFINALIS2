import unittest
import subprocess
import json
import os
import re


class TestSingletonClient(unittest.TestCase):
    # Rutas base según la ubicación del test
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))  # core/
    CLIENT_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "main", "singleton_client.py"))
    SAMPLE_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "samples"))

    def run_client(self, input_file):
        """Ejecuta el cliente y devuelve su salida como dict."""
        if not os.path.isfile(self.CLIENT_PATH):
            self.fail(f"No se encuentra singleton_client.py en: {self.CLIENT_PATH}")

        cmd = ["python", self.CLIENT_PATH, "-i", input_file, "-v"]
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)

        print("===STDOUT===")
        print(result.stdout)
        print("===STDERR===")
        print(result.stderr)

        # Buscamos la primera estructura JSON completa usando regex
        match = re.search(r"\{.*\}", result.stdout, re.DOTALL)
        if not match:
            self.fail(f"No se encontró JSON válido en la salida:\n{result.stdout}\n{result.stderr}")

        json_text = match.group(0)

        try:
            return json.loads(json_text)
        except json.JSONDecodeError as e:
            self.fail(f"Salida JSON inválida:\n{json_text}\nError: {e}")


    def test_get_ok(self):
        print("\n=== Probando acción GET ===") 
        input_get = os.path.join(self.SAMPLE_DIR, "input_get.json")
        data = self.run_client(input_get)
        self.assertTrue(data["ok"])
        self.assertIn("item", data)

    def test_list_ok(self):
        print("\n=== Probando acción LIST ===") 
        input_list = os.path.join(self.SAMPLE_DIR, "input_list.json")
        data = self.run_client(input_list)
        self.assertTrue(data["ok"])
        self.assertIn("items", data)

    def test_set_ok(self):
        print("\n=== Probando acción SET ===") 
        input_set = os.path.join(self.SAMPLE_DIR, "input_set.json")
        data = self.run_client(input_set)
        self.assertTrue(data["ok"])

if __name__ == "__main__":
    unittest.main()
