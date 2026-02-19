# Módulo Academy - Gestión de Academia

## Descripción
Módulo Odoo para la gestión integral de una academia, incluyendo alumnos, profesores, cursos, sesiones, matrículas y facturas con control de ocupación y validaciones de conflictos.

---

## Restricciones Implementadas

### 1. Campos Computados (@api.depends)

#### 1.1 Cálculo del Porcentaje de Ocupación
**Archivo:** `models/sesion.py`
**Campo:** `porcentaje_ocupacion`
**Decorador:** `@api.depends('alumno_ids', 'num_asientos')`

```python
@api.depends('alumno_ids', 'num_asientos')
def _compute_porcentaje_ocupacion(self):
    for record in self:
        if record.num_asientos > 0:
            record.porcentaje_ocupacion = (len(record.alumno_ids) / record.num_asientos) * 100
        else:
            record.porcentaje_ocupacion = 0
```

**Solución:**
- Se calcula automáticamente el porcentaje de ocupación de cada sesión
- Fórmula: `(número de alumnos inscritos / total de asientos) × 100`
- Si no hay asientos disponibles, devuelve 0
- El campo es **no almacenado** (compute=True, store=False) para que se actualice dinámicamente
- Se recalcula cada vez que cambian los alumnos inscritos o el número de asientos

**Uso en vista:**
- Campo disponible para mostrar en vistas tree/form
- Puede usarse en ProgressBar para visualización gráfica del nivel de ocupación
- También se puede mostrar en reportes

---

#### 1.2 Cambio de Color según Ocupación (ProgressBar)
**Archivo:** `models/sesion.py`
**Campo adicional:** `num_alumnos`
**Decorador:** `@api.depends('alumno_ids')`

```python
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
```

**Solución:**
- En la vista, se utiliza un widget `ProgressBar` que cambia de color automáticamente:
  - **Verde** (< 70%): Sesión con disponibilidad
  - **Naranja** (70-99%): Sesión casi llena
  - **Rojo** (100%): Sesión completamente llena
- El color se ajusta automáticamente mediante CSS basado en el valor del porcentaje
- Implementación en vista XML:
  ```xml
  <field name="porcentaje_ocupacion" widget="progressbar" options="{'max_value': 100}"/>
  ```

---

#### 1.3 Flujo de Estados de Matrícula
**Archivo:** `models/matricula.py`
**Campo:** `estado` (Selection)

```python
estado = fields.Selection([
    ('borrador', 'Borrador'),
    ('confirmada', 'Confirmada'),
    ('pagada', 'Pagada'),
], string='Estado', default='borrador', required=True)

fecha_creacion = fields.Date(string='Fecha de Creación', default=fields.Date.today, readonly=True)
fecha_confirmacion = fields.Date(string='Fecha de Confirmación')
fecha_pago = fields.Date(string='Fecha de Pago')
```

**Solución:**
- **Estados definidos:**
  - `borrador`: Estado inicial cuando se crea la matrícula
  - `confirmada`: El alumno ha confirmado la matrícula
  - `pagada`: La matrícula ha sido pagada
  
- **Transiciones de estado:** (controladas mediante botones en la vista asociada)
  - Borrador → Confirmada (al confirmar)
  - Confirmada → Pagada (al procesar el pago)

- **Campos de auditoría:**
  - `fecha_creacion`: Se establece automáticamente al crear
  - `fecha_confirmacion`: Se actualiza al confirmar
  - `fecha_pago`: Se actualiza al pagar

- **Valor por defecto:** Toda nueva matrícula inicia en estado "borrador"

---

### 2. Validaciones (@api.constrains)

#### 2.1 Validación de Capacidad de Asientos
**Archivo:** `models/sesion.py`
**Validación:** `_check_capacidad_asientos`

```python
@api.constrains('alumno_ids', 'num_asientos')
def _check_capacidad_asientos(self):
    for record in self:
        if len(record.alumno_ids) > record.num_asientos:
            raise models.ValidationError(
                f'No se pueden inscribir más de {record.num_asientos} alumnos en la sesión. '
                f'Actualmente hay {len(record.alumno_ids)} inscritos.'
            )
```

**Solución:**
- **Cuándo se ejecuta:** Cada vez que se modifican los alumnos inscritos o el número de asientos
- **Validación:** Verifica que el número de alumnos inscritos no supere la capacidad máxima
- **Comportamiento:**
  - Si se cumple la condición: Se lanza una `ValidationError` bloqueando la operación
  - Si se incumple: Se muestra un mensaje descriptivo indicando la capacidad y el número actual
- **Campos que la activan:** `alumno_ids`, `num_asientos`

**Mensaje de error:**
```
"No se pueden inscribir más de [N] alumnos en la sesión. Actualmente hay [M] inscritos."
```

---

#### 2.2 Validación de Conflicto de Sesiones del Profesor
**Archivo:** `models/sesion.py`
**Validación:** `_check_profesor_sesion_conflicto`

```python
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
```

**Solución:**

- **Cuándo se ejecuta:** Cada vez que se modifica el curso, fecha de inicio o duración de una sesión

- **Lógica de detección de conflictos:**
  1. Obtiene el profesor del curso asociado
  2. Calcula la hora de fin de la sesión: `fecha_inicio + duración_horas`
  3. Busca todas las sesiones del profesor que presenten solapamiento temporal
  4. Para cada sesión encontrada, verifica si hay coincidencia de horarios

- **Condición de solapamiento temporal:**
  ```
  fecha_inicio_nueva < fecha_fin_existente AND fecha_fin_nueva > fecha_inicio_existente
  ```
  
- **Campos que la activan:** `curso_id`, `fecha_inicio`, `duracion_horas`

- **Comportamiento:**
  - Si hay conflicto: Se lanza una `ValidationError` impidiendo la creación/modificación
  - Se muestra un mensaje descriptivo con:
    - El nombre del profesor
    - Las fechas y horas de la sesión conflictiva
    - El rango de horas donde existe el conflicto

**Ejemplo de mensaje de error:**
```
"El profesor Juan García ya tiene una sesión programada del 20/02/2026 10:00 al 20/02/2026 12:00.
No se puede crear una sesión en horario superpuesto."
```

---

## Modelo de Datos

### AcademySesion
Representa una sesión de un curso
- `name`: Nombre de la sesión
- `fecha_inicio`: Fecha y hora de inicio
- `duracion_horas`: Duración en horas
- `num_asientos`: Capacidad máxima de alumnos
- `curso_id`: Relación Many2one con el curso
- `alumno_ids`: Relación Many2many con alumnos inscritos
- `num_alumnos`: Campo computado (número de inscritos)
- `porcentaje_ocupacion`: Campo computado (% de ocupación)

### AcademyMatricula
Representa la inscripción de un alumno en un curso
- `alumno_id`: Relación con el alumno
- `curso_id`: Relación con el curso
- `estado`: Selection con valores {borrador, confirmada, pagada}
- `fecha_creacion`: Fecha de creación (readonly)
- `fecha_confirmacion`: Fecha de confirmación del alumno
- `fecha_pago`: Fecha del pago

### AcademyProfesor
Representa un profesor
- `name`: Nombre del profesor
- `titulacion`: Titulación académica
- `curso_ids`: Relación One2many con los cursos que imparte

---

## Importaciones Necesarias

```python
from odoo import models, fields, api
from datetime import timedelta
```

- `timedelta`: Necesario para calcular intervalos de tiempo en la validación de conflictos

---

**Fecha:** 17/02/2026  
**Autor:** Mario Sánchez Ruiz
