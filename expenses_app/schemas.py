from marshmallow import Schema, fields, validate


class ExpenseSchema(Schema):
    id = fields.Integer(dump_only=True)
    date = fields.String(required=True, validate=validate.Length(min=1))
    cost_gbp = fields.Float(required=True, validate=validate.Range(min=0))
    description = fields.String(required=True, validate=validate.Length(min=1, max=500))
    expense_type = fields.String(
        required=True,
        validate=validate.OneOf(["travel", "food", "other"]),
    )


expense_schema = ExpenseSchema()
