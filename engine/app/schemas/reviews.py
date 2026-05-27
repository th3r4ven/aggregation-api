from marshmallow import Schema, fields, validate


class ReviewSchema(Schema):

    author = fields.String(required=True)
    comment = fields.String(required=False, allow_none=True)
    rating = fields.Decimal(
        required=True,
        as_string=True,
        validate=validate.Range(min=0, max=5)
    )
