from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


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

    def action_accept(self):
        for record in self:
            if record.property_id.state == "canceled":
                raise UserError(
                    "No se puede aceptar una oferta de una propiedad cancelada."
                )
            if "accepted" in (record.property_id.offer_ids - record).mapped("status"):
                raise UserError("Ya existe una oferta aceptada para esta propiedad.")
            record.status = "accepted"
            record.property_id.selling_price = record.price
            record.property_id.buyer_id = record.partner_id
        return True

    def action_refuse(self):
        for record in self:
            if record.status == "accepted":
                record.property_id.selling_price = 0.0
                record.property_id.buyer_id = False
            record.status = "refused"
        return True
