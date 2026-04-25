from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SelectField, DateField
from wtforms.validators import DataRequired, NumberRange, Length


class ExpenseForm(FlaskForm):
    date = DateField("Date", validators=[DataRequired()])
    cost_gbp = FloatField(
        "Cost (GBP)",
        validators=[DataRequired(), NumberRange(min=0, message="Cost must be 0 or more")],
    )
    description = StringField(
        "Description",
        validators=[DataRequired(), Length(max=500)],
    )
    expense_type = SelectField(
        "Type",
        choices=[("travel", "Travel"), ("food", "Food"), ("other", "Other")],
        validators=[DataRequired()],
    )
