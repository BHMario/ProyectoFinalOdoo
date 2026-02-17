from odoo import models, fields


class AcademyProfesor(models.Model):
    _name = 'academy.profesor'
    _description = 'Profesor de la Academia'

    name = fields.Char(string='Nombre', required=True)
    titulacion = fields.Char(string='Titulación', required=True)
    
    # One2many: Un profesor puede impartir varios cursos
    curso_ids = fields.One2many('academy.curso', 'profesor_id', string='Cursos')
