{
    'name': "Academia de Idiomas",

    'summary': "Gestión de cursos, alumnos, profesores y facturación",

    'description': """
Sistema integral de gestión para academias de idiomas.
Permite administrar cursos, sesiones, alumnos, profesores, clases y facturación.
    """,

    'author': "Mario",
    'website': "https://www.academy.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Education',
    'version': '1.0',
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/profesor_views.xml',
        'views/curso_views.xml',
        'views/sesion_views.xml',
        'views/alumno_views.xml',
        'views/clases_views.xml',
        'views/facturacion_views.xml',
        'views/matricula_views.xml',
        'views/menu.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

