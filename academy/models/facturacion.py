from odoo import models, fields


class AcademyFacturacion(models.Model):
    _name = 'academy.facturacion'
    _description = 'Facturación'

    cantidad = fields.Float(string='Cantidad/Monto', required=True, digits=(10, 2))
    fecha_pago = fields.Date(string='Fecha de Pago')
    concepto = fields.Text(string='Concepto', required=True)
