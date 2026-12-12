from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

VERSION = "1.1.0"
DB = os.getenv("DB_PATH", "alimentos.db")


def conectar():
    return sqlite3.connect(DB)


def inicializar():
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS alimentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                cantidad INTEGER NOT NULL
            )
        """)


@app.route("/")
def inicio():
    return jsonify({
        "proyecto": "Aprovecha",
        "version": VERSION,
        "estado": "Activo",
        "descripcion": "Reduccion del desperdicio de alimentos"
    })


@app.route("/health")
def health():
    with conectar() as con:
        con.execute("SELECT 1")
    return jsonify({"status": "UP"})


@app.route("/alimentos", methods=["GET"])
def consultar():
    with conectar() as con:
        datos = con.execute(
            "SELECT * FROM alimentos"
        ).fetchall()

    return jsonify([
        {"id": d[0], "nombre": d[1], "cantidad": d[2]}
        for d in datos
    ])


@app.route("/alimentos", methods=["POST"])
def registrar():
    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({"error": "Datos invalidos"}), 400

    nombre = datos.get("nombre")
    cantidad = datos.get("cantidad")

    if not isinstance(nombre, str) or not nombre.strip():
        return jsonify({"error": "Nombre invalido"}), 400

    if type(cantidad) is not int or cantidad <= 0:
        return jsonify({"error": "Cantidad invalida"}), 400

    with conectar() as con:
        cursor = con.execute(
            "INSERT INTO alimentos (nombre, cantidad) VALUES (?, ?)",
            (nombre, cantidad)
        )
        identificador = cursor.lastrowid

    return jsonify({
        "mensaje": "Alimento registrado",
        "id": identificador
    }), 201


@app.route("/reservar/<int:id>", methods=["POST"])
def reservar(id):
    with conectar() as con:
        cursor = con.execute(
            "UPDATE alimentos SET cantidad = cantidad - 1 "
            "WHERE id = ? AND cantidad > 0",
            (id,)
        )

        if cursor.rowcount == 0:
            return jsonify({
                "error": "Alimento no disponible"
            }), 409

    return jsonify({"mensaje": "Reserva realizada"})



@app.route("/resumen")
def resumen():
    with conectar() as con:
        productos, unidades = con.execute(
            "SELECT COUNT(*), COALESCE(SUM(cantidad), 0) "
            "FROM alimentos"
        ).fetchone()

    return jsonify({
        "productos_registrados": productos,
        "unidades_disponibles": unidades
    })


inicializar()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
