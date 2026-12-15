{
    'name': 'ENSIASD - Gestion de la scolarité',
    'version': '19.0.1.0.0',
    'category': 'Education',
    'summary': 'Filières, modules, étudiants, planning, évaluations et notes',
    'author': 'Equipe ERP ENSIASD',
    'depends': ['base', 'contacts', 'hr', 'calendar'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/menus.xml',
        'views/integration.xml',
    ],
    'application': True,
    'license': 'LGPL-3',
}