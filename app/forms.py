from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    IntegerField,
    RadioField,
    SelectField,
    SelectMultipleField,
    StringField,
    widgets,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class MultiCheckboxField(SelectMultipleField):
    """Multiple checkboxes rendered as individual inputs."""

    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()


class PedidoForm(FlaskForm):
    nombre = StringField(
        "Nombre",
        validators=[DataRequired(message="El nombre es requerido"), Length(max=100)],
    )
    direccion = StringField(
        "Dirección",
        validators=[DataRequired(message="La dirección es requerida"), Length(max=200)],
    )
    telefono = StringField(
        "Teléfono",
        validators=[DataRequired(message="El teléfono es requerido"), Length(max=20)],
    )
    fecha = DateField(
        "Fecha de Compra", validators=[DataRequired(message="Selecciona la fecha")]
    )

    # ── Datos de la pizza ──────────────────────────────────────────
    tamano = RadioField(
        "Tamaño",
        choices=[
            ("Chica", "Chica  $40"),
            ("Mediana", "Mediana  $80"),
            ("Grande", "Grande  $120"),
        ],
        validators=[Optional()],
    )
    ingredientes = MultiCheckboxField(
        "Ingredientes",
        choices=[
            ("Jamon", "Jamón  $10"),
            ("Pina", "Piña  $10"),
            ("Champinones", "Champiñones  $10"),
        ],
        validators=[Optional()],
    )
    cantidad = IntegerField(
        "Num. de Pizzas",
        default=1,
        validators=[Optional(), NumberRange(min=1, message="Mínimo 1 pizza")],
    )


class VentasForm(FlaskForm):
    tipo_consulta = RadioField(
        "Consultar por",
        choices=[("dia", "Día de la semana"), ("mes", "Mes")],
        default="dia",
    )
    dia = SelectField(
        "Día",
        choices=[
            ("", "-- Seleccionar día --"),
            ("lunes", "Lunes"),
            ("martes", "Martes"),
            ("miercoles", "Miércoles"),
            ("jueves", "Jueves"),
            ("viernes", "Viernes"),
            ("sabado", "Sábado"),
            ("domingo", "Domingo"),
        ],
        validators=[Optional()],
    )
    mes = SelectField(
        "Mes",
        choices=[
            ("", "-- Seleccionar mes --"),
            ("enero", "Enero"),
            ("febrero", "Febrero"),
            ("marzo", "Marzo"),
            ("abril", "Abril"),
            ("mayo", "Mayo"),
            ("junio", "Junio"),
            ("julio", "Julio"),
            ("agosto", "Agosto"),
            ("septiembre", "Septiembre"),
            ("octubre", "Octubre"),
            ("noviembre", "Noviembre"),
            ("diciembre", "Diciembre"),
        ],
        validators=[Optional()],
    )
