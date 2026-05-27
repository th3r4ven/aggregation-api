from marshmallow import Schema, fields



class ItemSchema(Schema):

    title = fields.String(required=True)
    price = fields.Decimal(required=True, as_string=True)
    currency = fields.String(required=True)
    photos = fields.List(fields.String(), required=True)
    category_name = fields.String(required=True)
    seller_id = fields.String(required=True)
    stock = fields.Integer(required=True)
    description = fields.String(required=True)
