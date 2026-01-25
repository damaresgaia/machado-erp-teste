# -*- coding: utf-8 -*-

from odoo import models, fields


class ResGroups(models.Model):
    _inherit = 'res.groups'

    category_ids = fields.Many2many(
        'ir.module.category',
        'res_groups_module_category_rel',
        'group_id',
        'category_id',
        string='Categorias do Módulo',
        help='Categorias de módulo associadas a este grupo'
    )
