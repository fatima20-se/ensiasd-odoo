{
    'name': 'ENSIASD - Résumé de cours par IA',
    'version': '19.0.1.0.0',
    'category': 'Education',
    'summary': 'Le professeur dépose un PDF, l’étudiant consulte un résumé généré par IA',
    'author': 'Equipe ERP ENSIASD',
    'depends': ['ensiasd_gestion'],
    'data': [
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/cours_views.xml',
    ],
    'application': False,
    'license': 'LGPL-3',
}
