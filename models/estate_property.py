from odoo import api, fields, models
from odoo.exceptions import UserError


class EstateProperty(models.Model):
    _name = "estate.property"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Propiedad Inmobiliaria"

    # --- Campos existentes ---
    name = fields.Char(required=True, tracking=True)
    state = fields.Selection(
        selection=[
            ("new", "Nuevo"),
            ("sold", "Vendido"),
            ("canceled", "Cancelado"),
        ],
        string="Estado",
        required=True,
        copy=False,
        default="new",
        tracking=True,
    )
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date()
    expected_price = fields.Float(required=True, tracking=True)
    best_price = fields.Float(
        string="Best Offer",
        compute="_compute_best_price",
        store=True,
    )
    selling_price = fields.Float(tracking=True)
    bedrooms = fields.Integer()
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection(
        selection=[
            ("north", "Norte"),
            ("south", "Sur"),
            ("east", "Este"),
            ("west", "Oeste"),
        ]
    )

    # Campo calculado automáticamente
    terreno = fields.Integer(
        string="Terreno",
        compute="_compute_terreno",
        store=True,
    )

    # 🔗 NUEVOS CAMPOS RELACIONALES (Capítulo 7)
    # 1. Many2one: Categoría / Tipo de propiedad
    property_type_id = fields.Many2one(
        "estate.property.type", string="Tipo de Propiedad", tracking=True
    )

    # 2. Many2one: Conexión con módulos nativos de Odoo (Usuarios y Contactos)
    buyer_id = fields.Many2one(
        "res.partner", string="Comprador", copy=False, tracking=True
    )
    salesperson_id = fields.Many2one(
        "res.users",
        string="Vendedor",
        default=lambda self: self.env.user,
        tracking=True,
    )

    # 3. Many2many: Etiquetas (Tags)
    tag_ids = fields.Many2many("estate.property.tag", string="Etiquetas")

    # 4. One2many: Lista de Ofertas recibidas
    offer_ids = fields.One2many(
        "estate.property.offer", "property_id", string="Ofertas"
    )

    @api.depends("living_area", "garden_area")
    def _compute_terreno(self):
        for record in self:
            record.terreno = record.living_area * record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            prices = record.offer_ids.mapped("price")
            record.best_price = max(prices) if prices else 0.0

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
        else:
            self.garden_area = 0
            self.garden_orientation = False

    def action_sold(self):
        for record in self:
            if record.state == "canceled":
                raise UserError("Una propiedad cancelada no se puede vender.")
            record.state = "sold"
        return True

    def action_cancel(self):
        for record in self:
            if record.state == "sold":
                raise UserError("Una propiedad vendida no se puede cancelar.")
            record.state = "canceled"
        return True
