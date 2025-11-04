from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()  # Opcional para desarrollo local .env

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/construyendo_db")
FLASK_SECRET = os.getenv("FLASK_SECRET", "cambiame_a_un_valor_seguro")

app = Flask(__name__)
app.secret_key = FLASK_SECRET

# Conexión a MongoDB
client = MongoClient(MONGO_URI)
db = client.get_default_database()  # si MONGO_URI tiene DB, usa esa; si no, usa name por defecto
# Recomendado: usar la colección "proyectos"
proyectos = db.proyectos

# Página principal: lista de proyectos (vista tipo tabla/ tarjetas)
@app.route("/")
def index():
    docs = list(proyectos.find().sort("_id", -1))
    return render_template("index.html", proyectos=docs, titulo="construyendo el futuro")

# Formulario para crear un proyecto
@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        imagen = request.form.get("imagen", "").strip()  # puede ser URL o ruta en static/img
        categoria = request.form.get("categoria", "").strip()

        if not titulo:
            flash("El título es obligatorio", "danger")
            return redirect(url_for("create"))

        proyecto = {
            "titulo": titulo,
            "descripcion": descripcion,
            "imagen": imagen,
            "categoria": categoria
        }
        proyectos.insert_one(proyecto)
        flash("Proyecto creado con éxito. ¡Gracias por construir el futuro!", "success")
        return redirect(url_for("index"))

    return render_template("create.html", titulo="construyendo el futuro - crear")

# Ver y editar
@app.route("/edit/<id>", methods=["GET", "POST"])
def edit(id):
    try:
        obj_id = ObjectId(id)
    except:
        flash("ID inválido", "danger")
        return redirect(url_for("index"))

    proyecto = proyectos.find_one({"_id": obj_id})
    if not proyecto:
        flash("Proyecto no encontrado", "warning")
        return redirect(url_for("index"))

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        imagen = request.form.get("imagen", "").strip()
        categoria = request.form.get("categoria", "").strip()

        if not titulo:
            flash("El título es obligatorio", "danger")
            return redirect(url_for("edit", id=id))

        proyectos.update_one({"_id": obj_id}, {"$set": {
            "titulo": titulo,
            "descripcion": descripcion,
            "imagen": imagen,
            "categoria": categoria
        }})
        flash("Proyecto actualizado", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", proyecto=proyecto, titulo="construyendo el futuro - editar")

# Borrar proyecto
@app.route("/delete/<id>", methods=["POST"])
def delete(id):
    try:
        obj_id = ObjectId(id)
    except:
        flash("ID inválido", "danger")
        return redirect(url_for("index"))
    proyectos.delete_one({"_id": obj_id})
    flash("Proyecto eliminado", "info")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.getenv("PORT", 5000)))

