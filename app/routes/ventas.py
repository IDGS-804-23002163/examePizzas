from flask import Blueprint, render_template, request
from sqlalchemy import func
from app import db
from app.models import Pedido, Cliente
from app.forms import VentasForm

ventas_bp = Blueprint("ventas", __name__)

DIAS_SEMANA = {
    "lunes": "1",
    "martes": "2",
    "miercoles": "3",
    "jueves": "4",
    "viernes": "5",
    "sabado": "6",
    "domingo": "0",
}

MESES = {
    "enero": "01",
    "febrero": "02",
    "marzo": "03",
    "abril": "04",
    "mayo": "05",
    "junio": "06",
    "julio": "07",
    "agosto": "08",
    "septiembre": "09",
    "octubre": "10",
    "noviembre": "11",
    "diciembre": "12",
}


@ventas_bp.route("/", methods=["GET", "POST"])
def ventas():
    form = VentasForm()
    resultados = []
    total_acumulado = 0.0
    buscado = False

    if form.validate_on_submit():
        tipo = form.tipo_consulta.data
        buscado = True

        if tipo == "dia":
            dia_key = form.dia.data
            if dia_key and dia_key in DIAS_SEMANA:
                num = DIAS_SEMANA[dia_key]
                rows = (
                    db.session.query(Pedido, Cliente)
                    .join(Cliente, Pedido.id_cliente == Cliente.id_cliente)
                    .filter(func.strftime("%w", Pedido.fecha) == num)
                    .order_by(Pedido.fecha.desc())
                    .all()
                )
                for p, c in rows:
                    resultados.append(
                        {
                            "id_pedido": p.id_pedido,
                            "nombre": c.nombre,
                            "telefono": c.telefono,
                            "fecha": p.fecha,
                            "total": float(p.total),
                        }
                    )
                total_acumulado = sum(r["total"] for r in resultados)

        elif tipo == "mes":
            mes_key = form.mes.data
            if mes_key and mes_key in MESES:
                num = MESES[mes_key]
                rows = (
                    db.session.query(Pedido, Cliente)
                    .join(Cliente, Pedido.id_cliente == Cliente.id_cliente)
                    .filter(func.strftime("%m", Pedido.fecha) == num)
                    .order_by(Pedido.fecha.desc())
                    .all()
                )
                for p, c in rows:
                    resultados.append(
                        {
                            "id_pedido": p.id_pedido,
                            "nombre": c.nombre,
                            "telefono": c.telefono,
                            "fecha": p.fecha,
                            "total": float(p.total),
                        }
                    )
                total_acumulado = sum(r["total"] for r in resultados)

    return render_template(
        "ventas/ventas.html",
        form=form,
        resultados=resultados,
        total_acumulado=total_acumulado,
        buscado=buscado,
    )
