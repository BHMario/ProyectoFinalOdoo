from odoo import models, fields


class AcademyMatricula(models.Model):
    _name = 'academy.matricula'
    _description = 'Matrícula de Alumno'

    name = fields.Char(string='Matrícula', required=True, default='Nuevo', readonly=True)
    
    # Many2one: Alumno que se matricula
    alumno_id = fields.Many2one('academy.alumno', string='Alumno', required=True, ondelete='cascade')
    
    # Many2one: Curso en el que se matricula
    curso_id = fields.Many2one('academy.curso', string='Curso', required=True, ondelete='cascade')
    
    estado = fields.Selection([
        ('borrador', 'Borrador'),
        ('confirmada', 'Confirmada'),
        ('pagada', 'Pagada'),
    ], string='Estado', default='borrador', required=True)
    
    fecha_creacion = fields.Date(string='Fecha de Creación', default=fields.Date.today, readonly=True)
    fecha_confirmacion = fields.Date(string='Fecha de Confirmación')
    fecha_pago = fields.Date(string='Fecha de Pago')
