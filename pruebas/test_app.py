import unittest
import tempfile
import os
import sys

temporal = tempfile.TemporaryDirectory()
os.environ["DB_PATH"] = os.path.join(
    temporal.name, "pruebas.db"
)

sys.path.insert(0, "app")

from app import app, conectar


class PruebasAprovecha(unittest.TestCase):

    def setUp(self):
        self.cliente = app.test_client()

        with conectar() as con:
            con.execute("DELETE FROM alimentos")

    def test_estado(self):
        respuesta = self.cliente.get("/health")
        self.assertEqual(respuesta.status_code, 200)

    def test_registrar(self):
        respuesta = self.cliente.post(
            "/alimentos",
            json={"nombre": "Manzanas", "cantidad": 10}
        )
        self.assertEqual(respuesta.status_code, 201)

    def test_consultar(self):
        respuesta = self.cliente.get("/alimentos")
        self.assertEqual(respuesta.status_code, 200)

    def test_reservar(self):
        respuesta = self.cliente.post(
            "/alimentos",
            json={"nombre": "Pan", "cantidad": 1}
        )
        id = respuesta.get_json()["id"]

        respuesta = self.cliente.post(f"/reservar/{id}")
        self.assertEqual(respuesta.status_code, 200)

        respuesta = self.cliente.get("/alimentos")
        self.assertEqual(
            respuesta.get_json()[0]["cantidad"], 0
        )

    def test_sin_existencias(self):
        respuesta = self.cliente.post(
            "/alimentos",
            json={"nombre": "Leche", "cantidad": 1}
        )
        id = respuesta.get_json()["id"]

        self.cliente.post(f"/reservar/{id}")

        respuesta = self.cliente.post(f"/reservar/{id}")
        self.assertEqual(respuesta.status_code, 409)

    def test_cantidad_invalida(self):
        respuesta = self.cliente.post(
            "/alimentos",
            json={"nombre": "Arroz", "cantidad": -5}
        )
        self.assertEqual(respuesta.status_code, 400)



    def test_resumen(self):
        self.cliente.post(
            "/alimentos",
            json={"nombre": "Fruta", "cantidad": 4}
        )

        respuesta = self.cliente.get("/resumen")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.get_json()["unidades_disponibles"], 4
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
