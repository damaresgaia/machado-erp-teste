{
    'name': 'Controle de Combustível',
    'version': '19.0.1.0.0',
    'category': 'Operations',
    'summary': 'Módulo para controle de abastecimentos e estoque de combustível',
    'description': """
        Módulo de Controle de Combustível
        ==================================
        
        Este módulo permite:
        * Registrar abastecimentos de equipamentos/veículos
        * Controlar estoque de combustível (tanque de 6.000L)
        * Gerenciar permissões por grupo de usuários
    """,
    'author': 'Damares Gaia',
    'depends': ['base', 'maintenance', 'stock'],
    'data': [
        'data/ir_sequence_data.xml',
        'security/grupos.xml',
        'security/ir.model.access.csv',
        'views/abastecimento_views.xml',
        'views/estoque_combustivel_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'post_init_hook': 'post_init_update_groups',
}
