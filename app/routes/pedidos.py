import json
import os
from datetime import date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import db
from app.forms import PedidoForm
from app.models import Cliente, DetallePedido, Pedido, Pizza

pedidos_bp = Blueprint("pedidos", __name__)

PRECIOS_TAMANO = {"Chica": 40, "Mediana": 80, "Grande": 120}
PRECIO_INGREDIENTE = 10

CARRITO_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "carrito.txt")


def _leer_carrito():
    if not os.path.exists(CARRITO_FILE):
        return {}
    with open(CARRITO_FILE, "r") as f:
        return json.loads(f.read())


def _guardar_carrito(datos):
    with open(CARRITO_FILE, "w") as f:
        f.write(json.dumps(datos))


def _ventas_del_dia(fecha_str: str):
    try:
        fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return [], 0

    pedidos = Pedido.query.filter_by(fecha=fecha_obj).all()
    items = [{"nombre": p.cliente.nombre, "total": float(p.total)} for p in pedidos]
    total = sum(i["total"] for i in items)
    return items, total


@pedidos_bp.route("/", methods=["GET"])
def nuevo():
    carrito = _leer_carrito()

    form = PedidoForm()
    form.nombre.data = carrito.get("nombre", "")
    form.direccion.data = carrito.get("direccion", "")
    form.telefono.data = carrito.get("telefono", "")
    if carrito.get("fecha"):
        try:
            form.fecha.data = datetime.strptime(carrito["fecha"], "%Y-%m-%d").date()
        except ValueError:
            pass

    pizzas_temp = carrito.get("pizzas", [])
    total_temp = sum(p["subtotal"] for p in pizzas_temp)

    fecha_consulta = carrito.get("fecha") or date.today().strftime("%Y-%m-%d")
    ventas_dia, total_dia = _ventas_del_dia(fecha_consulta)
    try:
        fecha_panel = datetime.strptime(fecha_consulta, "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        fecha_panel = fecha_consulta

    return render_template(
        "pedidos/nuevo.html",
        form=form,
        pizzas_temp=pizzas_temp,
        total_temp=total_temp,
        ventas_dia=ventas_dia,
        total_dia=total_dia,
        fecha_consulta=fecha_consulta,
        fecha_panel=fecha_panel,
    )


@pedidos_bp.route("/agregar", methods=["POST"])
def agregar():
    carrito = _leer_carrito()

    carrito["nombre"] = request.form.get("nombre", "").strip()
    carrito["direccion"] = request.form.get("direccion", "").strip()
    carrito["telefono"] = request.form.get("telefono", "").strip()
    carrito["fecha"] = request.form.get("fecha", "").strip()

    tamano = request.form.get("tamano", "").strip()
    ingredientes_sel = request.form.getlist("ingredientes")
    cantidad_str = request.form.get("cantidad", "1").strip()

    if not tamano or tamano not in PRECIOS_TAMANO:
        _guardar_carrito(carrito)
        flash("Selecciona un tamaño de pizza válido.", "warning")
        return redirect(url_for("pedidos.nuevo"))

    try:
        cantidad = int(cantidad_str)
        if cantidad < 1:
            raise ValueError
    except ValueError:
        _guardar_carrito(carrito)
        flash("La cantidad debe ser un número entero mayor a 0.", "warning")
        return redirect(url_for("pedidos.nuevo"))

    if not carrito["fecha"]:
        _guardar_carrito(carrito)
        flash("Selecciona la fecha del pedido antes de agregar pizzas.", "warning")
        return redirect(url_for("pedidos.nuevo"))

    precio_base = PRECIOS_TAMANO[tamano]
    precio_extras = len(ingredientes_sel) * PRECIO_INGREDIENTE
    precio_unitario = precio_base + precio_extras
    subtotal = precio_unitario * cantidad
    ingredientes_str = ", ".join(ingredientes_sel) if ingredientes_sel else "Sin extras"

    pizzas = carrito.get("pizzas", [])
    pizzas.append({
        "tamano": tamano,
        "ingredientes": ingredientes_str,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "subtotal": subtotal,
    })
    carrito["pizzas"] = pizzas
    _guardar_carrito(carrito)

    return redirect(url_for("pedidos.nuevo"))


@pedidos_bp.route("/quitar/<int:index>", methods=["POST"])
def quitar(index):
    carrito = _leer_carrito()
    pizzas = carrito.get("pizzas", [])
    if 0 <= index < len(pizzas):
        pizzas.pop(index)
        carrito["pizzas"] = pizzas
        _guardar_carrito(carrito)
    return redirect(url_for("pedidos.nuevo"))


@pedidos_bp.route("/terminar", methods=["POST"])
def terminar():
    carrito = _leer_carrito()
    pizzas_temp = carrito.get("pizzas", [])

    if not pizzas_temp:
        flash("Agrega al menos una pizza antes de terminar el pedido.", "warning")
        return redirect(url_for("pedidos.nuevo"))

    if not carrito.get("nombre"):
        flash("El nombre del cliente es requerido.", "warning")
        return redirect(url_for("pedidos.nuevo"))

    if not carrito.get("fecha"):
        flash("Selecciona la fecha del pedido.", "warning")
        return redirect(url_for("pedidos.nuevo"))

    try:
        fecha_obj = datetime.strptime(carrito["fecha"], "%Y-%m-%d").date()
    except ValueError:
        flash("Fecha inválida.", "danger")
        return redirect(url_for("pedidos.nuevo"))

    try:
        cliente = Cliente(
            nombre=carrito["nombre"],
            direccion=carrito.get("direccion", ""),
            telefono=carrito.get("telefono", ""),
        )
        db.session.add(cliente)
        db.session.flush()

        total = sum(p["subtotal"] for p in pizzas_temp)
        pedido = Pedido(id_cliente=cliente.id_cliente, fecha=fecha_obj, total=total)
        db.session.add(pedido)
        db.session.flush()

        for item in pizzas_temp:
            pizza = Pizza(
                tamano=item["tamano"],
                ingredientes=item["ingredientes"],
                precio=item["precio_unitario"],
            )
            db.session.add(pizza)
            db.session.flush()

            detalle = DetallePedido(
                id_pedido=pedido.id_pedido,
                id_pizza=pizza.id_pizza,
                cantidad=item["cantidad"],
                subtotal=item["subtotal"],
            )
            db.session.add(detalle)

        db.session.commit()

        os.remove(CARRITO_FILE)

        flash(
            f"¡Pedido #{pedido.id_pedido} registrado! Total a pagar: ${total:.2f}",
            "success",
        )

    except Exception as e:
        db.session.rollback()
        flash(f"Error al guardar el pedido: {str(e)}", "danger")

    return redirect(url_for("pedidos.nuevo"))


@pedidos_bp.route("/detalle/<int:id_pedido>")
def detalle(id_pedido):
    pedido = db.get_or_404(
        Pedido, id_pedido, description=f"Pedido #{id_pedido} no encontrado."
    )
    return render_template("pedidos/detalle.html", pedido=pedido)
