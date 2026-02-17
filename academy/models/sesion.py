from odoo import models, fields, api
from datetime import timedelta


class AcademySesion(models.Model):
    _name = 'academy.sesion'
    _description = 'Sesión de Curso'

    name = fields.Char(string='Nombre', required=True)
    fecha_inicio = fields.Datetime(string='Fecha de Inicio', required=True)
    duracion_horas = fields.Float(string='Duración (horas)', required=True)
    num_asientos = fields.Integer(string='Número de Asientos', required=True, default=20)
    
    # Many2one: Una sesión pertenece a un curso
    curso_id = fields.Many2one('academy.curso', string='Curso', required=True, ondelete='cascade')
    
    # Many2many: Alumnos inscritos en la sesión
    alumno_ids = fields.Many2many('academy.alumno', 'academy_sesion_alumno_rel', 'sesion_id', 'alumno_id', string='Alumnos Inscritos')
    
    num_alumnos = fields.Integer(string='Número de Alumnos', compute='_compute_num_alumnos', store=False)
    
    porcentaje_ocupacion = fields.Float(string='% Ocupación', compute='_compute_porcentaje_ocupacion', store=False)
    
    @api.depends('alumno_ids')
    def _compute_num_alumnos(self):
        for record in self:
            record.num_alumnos = len(record.alumno_ids)
    
    @api.depends('alumno_ids', 'num_asientos')
    def _compute_porcentaje_ocupacion(self):
        for record in self:
            if record.num_asientos > 0:
                record.porcentaje_ocupacion = (len(record.alumno_ids) / record.num_asientos) * 100
            else:
                record.porcentaje_ocupacion = 0
    
    @api.constrains('alumno_ids', 'num_asientos')
    def _check_capacidad_asientos(self):
        for record in self:
            if len(record.alumno_ids) > record.num_asientos:
                raise models.ValidationError(
                    f'No se pueden inscribir más de {record.num_asientos} alumnos en la sesión. '
                    f'Actualmente hay {len(record.alumno_ids)} inscritos.'
                )
    
    @api.constrains('curso_id', 'fecha_inicio', 'duracion_horas')
    def _check_profesor_sesion_conflicto(self):
        for record in self:
            if record.curso_id and record.curso_id.profesor_id and record.fecha_inicio:
                profesor = record.curso_id.profesor_id
                fecha_fin = record.fecha_inicio + timedelta(hours=record.duracion_horas)
                
                sesiones_conflictivas = self.search([
                    ('id', '!=', record.id),
                    ('curso_id.profesor_id', '=', profesor.id),
                    ('fecha_inicio', '<', fecha_fin),
                    ('fecha_inicio', '!=', False),
                ])
                
                for sesion_conflictiva in sesiones_conflictivas:
                    fecha_fin_conflictiva = sesion_conflictiva.fecha_inicio + timedelta(hours=sesion_conflictiva.duracion_horas)
                    if record.fecha_inicio < fecha_fin_conflictiva and fecha_fin > sesion_conflictiva.fecha_inicio:
                        raise models.ValidationError(
                            f'El profesor {profesor.name} ya tiene una sesión programada '
                            f'del {sesion_conflictiva.fecha_inicio.strftime("%d/%m/%Y %H:%M")} '
                            f'al {fecha_fin_conflictiva.strftime("%d/%m/%Y %H:%M")}. '
                            f'No se puede crear una sesión en horario superpuesto.'
                        )
