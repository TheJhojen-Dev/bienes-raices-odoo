from datetime import timedelta

from odoo import api, fields, models


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Oferta de Propiedad Inmobiliaria"

    price = fields.Float(string="Precio Ofertado")
    status = fields.Selection(
        selection=[
            ("accepted", "Aceptada"),
            ("refused", "Rechazada"),
        ],
        string="Estado",
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Comprador", required=True)
    validity = fields.Integer(string="Validez (días)", default=7)
    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
        store=True,
    )

    # 🔗 EL CAMPO INVERSO OBLIGATORIO PARA EL ONE2MANY:
    property_id = fields.Many2one(
        "estate.property", string="Propiedad", required=True, ondelete="cascade"
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            base_date = (
                record.create_date.date() if record.create_date else fields.Date.today()
            )
            record.date_deadline = base_date + timedelta(days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            base_date = (
                record.create_date.date() if record.create_date else fields.Date.today()
            )
            if record.date_deadline:
                record.validity = (record.date_deadline - base_date).days
