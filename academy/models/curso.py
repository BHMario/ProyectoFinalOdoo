from odoo import models, fields


class AcademyCurso(models.Model):
    _name = 'academy.curso'
    _description = 'Curso de Idioma'

    name = fields.Char(string='Título', required=True)
    descripcion = fields.Text(string='Descripción')
    nivel = fields.Selection([
        ('A1', 'A1 - Principiante'),
        ('A2', 'A2 - Principiante Alto'),
        ('B1', 'B1 - Intermedio'),
        ('B2', 'B2 - Intermedio Alto'),
        ('C1', 'C1 - Avanzado'),
        ('C2', 'C2 - Dominio Completo'),
    ], string='Nivel', required=True)
    precio = fields.Float(string='Precio', required=True, digits=(10, 2))
    
    # Many2one: Un curso es impartido por un profesor
    profesor_id = fields.Many2one('academy.profesor', string='Profesor', required=True, ondelete='restrict')
    
    # Many2many: Varios alumnos pueden cursar varios cursos
    alumno_ids = fields.Many2many('academy.alumno', 'academy_curso_alumno_rel', 'curso_id', 'alumno_id', string='Alumnos')
    
    # One2many: Un curso puede tener varias sesiones
    sesion_ids = fields.One2many('academy.sesion', 'curso_id', string='Sesiones')
