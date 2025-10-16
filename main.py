from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
import sqlite3
import os
import io
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
import xlsxwriter

app = Flask(__name__)
app.secret_key = "supersecreto"

DB_PATH = "tienda.db"
ADMIN_EMAIL = "admin@admin.com"

# ==============================
#   INIT DB (usuarios)
# ==============================

def init_db() -> None:
    """Create minimal schema if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            "contraseña" TEXT NOT NULL,
            nacimiento TEXT,
            genero TEXT,
            telefono TEXT
        )
        """
    )
    conn.commit()
    conn.close()

# Ensure DB exists on startup/import
init_db()

# ==============================
#   RUTAS GENERALES
# ==============================

@app.route("/")
def home():
    return redirect(url_for("iniciar_sesion"))

@app.route("/iniciar_sesion", methods=["GET", "POST"])
def iniciar_sesion():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, email FROM usuario WHERE email=? AND contraseña=?", (email, password))
        usuario = cursor.fetchone()
        conn.close()

        if usuario:
            session["usuario"] = usuario[1]
            session["usuario_id"] = usuario[0]
            return redirect(url_for("inicio"))
        else:
            return render_template("iniciar_sesion.html", error="❌ Credenciales incorrectas")

    return render_template("iniciar_sesion.html")


@app.route("/register", methods=["POST"])
def register():
    """Registro vía JSON para el formulario AJAX de iniciar_sesion.html."""
    data = request.get_json(silent=True) or {}

    nombre = data.get("nombre", "").strip()
    apellido = data.get("apellido", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    nacimiento = data.get("nacimiento")
    genero = data.get("genero")
    telefono = data.get("telefono")

    if not nombre or not apellido or not email or not password:
        return jsonify(error="Faltan datos obligatorios"), 400

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Verificar si ya existe el email
    cursor.execute("SELECT id FROM usuario WHERE email=?", (email,))
    if cursor.fetchone():
        conn.close()
        return jsonify(error="El email ya está registrado"), 409

    cursor.execute(
        'INSERT INTO usuario (nombre, apellido, email, "contraseña", nacimiento, genero, telefono) VALUES (?, ?, ?, ?, ?, ?, ?)',
        (nombre, apellido, email, password, nacimiento, genero, telefono),
    )
    conn.commit()
    conn.close()

    return jsonify(msg="Registro exitoso. Ahora puedes iniciar sesión.", email=email), 201

@app.route("/inicio")
def inicio():
    if "usuario" not in session:
        return redirect(url_for("iniciar_sesion"))
    return render_template("inicio.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("iniciar_sesion"))


# ==============================
#   CARRITO
# ==============================

@app.route("/carrito")
def ver_carrito():
    if "usuario" not in session:
        return redirect(url_for("iniciar_sesion"))

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.nombre, c.cantidad, p.precio, p.imagen
        FROM carrito c
        JOIN productos p ON c.producto_id = p.id
        WHERE c.usuario_id=?
    """, (session["usuario_id"],))
    productos = cursor.fetchall()
    conn.close()

    return render_template("carrito.html", productos=productos, cantidad_carrito=len(productos))


# ==============================
#   PÁGINAS BÁSICAS
# ==============================

@app.route("/hombre")
def hombre():
    return render_template("Hombre.html")


@app.route("/mujer")
def mujer():
    return render_template("Mujer.html")


@app.route("/contacto")
def contacto():
    return render_template("contacto.html")


@app.route("/ajustes")
def ajustes():
    if "usuario" not in session:
        return redirect(url_for("iniciar_sesion"))
    # Nota: el archivo tiene espacio en el nombre
    return render_template("ajuste de cuenta.html")


# ==============================
#   ADMIN: HISTORIAL DE COMPRAS
# ==============================

@app.route("/admin/compras")
def admin_compras():
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado. Solo administradores.", 403

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, u.nombre || ' ' || u.apellido AS cliente, u.email, c.fecha, c.total,
               COALESCE(SUM(cd.cantidad), 0) as cantidad_productos
        FROM compras c
        JOIN usuario u ON c.usuario_id = u.id
        LEFT JOIN compras_detalle cd ON c.id = cd.compra_id
        GROUP BY c.id
        ORDER BY c.fecha DESC
    """)
    compras = cursor.fetchall()
    conn.close()

    return render_template("admin_compras.html", compras=compras, cantidad_carrito=0)


@app.route("/admin/compras/<int:compra_id>")
def admin_detalle_compra(compra_id):
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado. Solo administradores.", 403

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, u.nombre || ' ' || u.apellido, u.email, c.fecha, c.total
        FROM compras c
        JOIN usuario u ON c.usuario_id = u.id
        WHERE c.id = ?
    """, (compra_id,))
    compra = cursor.fetchone()

    cursor.execute("""
        SELECT p.nombre, cd.cantidad, cd.precio_unitario, p.imagen
        FROM compras_detalle cd
        JOIN productos p ON cd.producto_id = p.id
        WHERE cd.compra_id = ?
    """, (compra_id,))
    detalle = cursor.fetchall()

    cursor.execute("SELECT SUM(cantidad) FROM compras_detalle WHERE compra_id=?", (compra_id,))
    total_productos = cursor.fetchone()[0] or 0

    conn.close()
    return render_template("admin_detalle_compra.html", compra=compra, detalle=detalle, total_productos=total_productos, cantidad_carrito=0)


# ==============================
#   EXPORTAR A PDF / EXCEL
# ==============================

@app.route("/admin/compras/<int:compra_id>/pdf")
def exportar_compra_pdf(compra_id):
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado.", 403

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, u.nombre || ' ' || u.apellido, u.email, c.fecha, c.total
        FROM compras c
        JOIN usuario u ON c.usuario_id = u.id
        WHERE c.id=?
    """, (compra_id,))
    compra = cursor.fetchone()

    cursor.execute("""
        SELECT p.nombre, cd.cantidad, cd.precio_unitario
        FROM compras_detalle cd
        JOIN productos p ON cd.producto_id = p.id
        WHERE cd.compra_id=?
    """, (compra_id,))
    detalle = cursor.fetchall()
    conn.close()

    elements.append(Paragraph(f"Factura de Compra #{compra[0]}", styles["Title"]))
    elements.append(Paragraph(f"Cliente: {compra[1]} ({compra[2]})", styles["Normal"]))
    elements.append(Paragraph(f"Fecha: {compra[3]}", styles["Normal"]))
    elements.append(Paragraph(f"Total: ${compra[4]:.2f}", styles["Normal"]))

    data = [["Producto", "Cantidad", "Precio Unitario", "Subtotal"]]
    for d in detalle:
        subtotal = d[1] * d[2]
        data.append([d[0], d[1], f"${d[2]:.2f}", f"${subtotal:.2f}"])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.gray),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"compra_{compra_id}.pdf", mimetype="application/pdf")


@app.route("/admin/compras/exportar_excel")
def exportar_informe_compras_excel():
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado.", 403

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {"in_memory": True})
    worksheet = workbook.add_worksheet()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, u.nombre || ' ' || u.apellido, u.email, c.fecha, c.total
        FROM compras c
        JOIN usuario u ON c.usuario_id = u.id
        ORDER BY c.fecha DESC
    """)
    compras = cursor.fetchall()
    conn.close()

    headers = ["ID", "Cliente", "Email", "Fecha", "Total"]
    for col, h in enumerate(headers):
        worksheet.write(0, col, h)

    for row, compra in enumerate(compras, start=1):
        for col, val in enumerate(compra):
            worksheet.write(row, col, val)

    workbook.close()
    output.seek(0)
    return send_file(output, as_attachment=True, download_name="informe_compras.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ==============================
#   ADMIN: GESTIÓN DE PRODUCTOS
# ==============================

@app.route("/admin/productos")
def admin_productos():
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado. Solo administradores.", 403

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, precio, categoria, imagen FROM productos ORDER BY id DESC")
    productos = cursor.fetchall()
    conn.close()

    return render_template("admin_productos.html", productos=productos)


@app.route("/admin/productos/agregar", methods=["POST"])
def agregar_producto():
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado.", 403

    nombre = request.form["nombre"]
    precio = request.form["precio"]
    categoria = request.form["categoria"]
    descripcion = request.form.get("descripcion", "")
    imagen = request.form.get("imagen", "")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO productos (nombre, precio, categoria, descripcion, imagen) VALUES (?, ?, ?, ?, ?)",
        (nombre, precio, categoria, descripcion, imagen)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("admin_productos"))


@app.route("/admin/productos/editar/<int:producto_id>", methods=["GET", "POST"])
def editar_producto(producto_id):
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado.", 403

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if request.method == "POST":
        nombre = request.form["nombre"]
        precio = request.form["precio"]
        categoria = request.form["categoria"]
        descripcion = request.form.get("descripcion", "")
        imagen = request.form.get("imagen", "")

        cursor.execute("""
            UPDATE productos
            SET nombre=?, precio=?, categoria=?, descripcion=?, imagen=?
            WHERE id=?
        """, (nombre, precio, categoria, descripcion, imagen, producto_id))
        conn.commit()
        conn.close()
        return redirect(url_for("admin_productos"))

    # GET → cargar datos del producto
    cursor.execute("SELECT id, nombre, precio, categoria, descripcion, imagen FROM productos WHERE id=?", (producto_id,))
    producto = cursor.fetchone()
    conn.close()

    return render_template("editar_producto.html", producto=producto)


@app.route("/admin/productos/eliminar/<int:producto_id>")
def eliminar_producto(producto_id):
    if "usuario" not in session or session["usuario"] != ADMIN_EMAIL:
        return "⛔ Acceso denegado.", 403

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id=?", (producto_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_productos"))


if __name__ == "__main__":
    app.run(debug=True)
