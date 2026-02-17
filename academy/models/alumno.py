from odoo import models, fields


class AcademyAlumno(models.Model):
    _name = 'academy.alumno'
    _description = 'Alumno'

    name = fields.Char(string='Nombre', required=True)
    apellidos = fields.Char(string='Apellidos', required=True)
    email = fields.Char(string='Email', required=True)
    
    # Many2many: Varios alumnos pueden estar en varios cursos
    curso_ids = fields.Many2many('academy.curso', 'academy_curso_alumno_rel', 'alumno_id', 'curso_id', string='Cursos')
