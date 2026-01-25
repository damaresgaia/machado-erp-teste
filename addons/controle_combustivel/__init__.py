from . import models


def post_init_update_groups(env):
    """Atualiza category_ids dos grupos após instalação do módulo"""
    try:
        category = env.ref('controle_combustivel.module_category_controle_combustivel', raise_if_not_found=False)
        if category:
            groups = env['res.groups'].search([
                ('id', 'in', [
                    env.ref('controle_combustivel.group_motorista', raise_if_not_found=False).id or 0,
                    env.ref('controle_combustivel.group_analista', raise_if_not_found=False).id or 0,
                    env.ref('controle_combustivel.group_administrador', raise_if_not_found=False).id or 0,
                ])
            ])
            if groups:
                groups.write({'category_ids': [(4, category.id)]})
    except Exception:
        pass  # Ignora erros durante atualização
