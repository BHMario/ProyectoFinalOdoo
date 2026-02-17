from odoo import models, fields, api


class AcademyClases(models.Model):
    _name = 'academy.clases'
    _description = 'Clase/Grupo'

    name = fields.Char(string='Nombre del Grupo', required=True)
    hora_inicio = fields.Float(string='Hora de Inicio', required=True)
    hora_fin = fields.Float(string='Hora de Fin', required=True)
    dia_semana = fields.Selection([
        ('0', 'Lunes'),
        ('1', 'Martes'),
        ('2', 'Miércoles'),
        ('3', 'Jueves'),
        ('4', 'Viernes'),
        ('5', 'Sábado'),
        ('6', 'Domingo'),
    ], string='Día de la Semana', required=True)
    
    # Many2one: Profesor que imparte la clase (si es necesario)
    profesor_id = fields.Many2one('academy.profesor', string='Profesor', ondelete='set null')
    
    @api.constrains('profesor_id', 'hora_inicio', 'hora_fin', 'dia_semana')
    def _check_profesor_horario_conflicto(self):
        for record in self:
            if record.profesor_id:
                conflictivos = self.search([
                    ('profesor_id', '=', record.profesor_id.id),
                    ('dia_semana', '=', record.dia_semana),
                    ('id', '!=', record.id),
                    '|',
                    '&',
                    ('hora_inicio', '<', record.hora_fin),
                    ('hora_fin', '>', record.hora_inicio),
                ])
                if conflictivos:
                    raise models.ValidationError(
                        f'El profesor {record.profesor_id.name} ya tiene una clase programada '
                        f'en {dict(record._fields["dia_semana"].selection).get(record.dia_semana)} '
                        f'de {int(record.hora_inicio)}:{int((record.hora_inicio % 1) * 60):02d} '
                        f'a {int(record.hora_fin)}:{int((record.hora_fin % 1) * 60):02d}'
                    )
