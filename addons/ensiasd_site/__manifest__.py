{
    'name': 'ENSIASD - Site web',
    'version': '19.0.1.0.0',
    'category': 'Website',
    'summary': 'Accueil de l’ENSIASD Taroudant et accès à la scolarité',
    'author': 'Equipe ERP ENSIASD',
    'depends': ['website'],
    'data': ['views/homepage.xml'],
    'assets': {
        'ensiasd_site.assets_homepage': ['ensiasd_site/static/src/scss/homepage.scss'],
    },
    'license': 'LGPL-3',
}
