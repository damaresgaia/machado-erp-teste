# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class EstoqueCombustivel(models.Model):
    _name = 'controle.combustivel.estoque'
    _description = 'Estoque de Combustível'
    _rec_name = 'nome_tanque'

    nome_tanque = fields.Char(string='Nome do Tanque', required=True, default='Tanque Principal', help='Identificação do tanque de combustível')
    capacidade_maxima = fields.Float(string='Capacidade Máxima (L)', required=True, default=6000.0, digits=(16, 2), help='Capacidade máxima do tanque em litros')
    saldo_atual = fields.Float(string='Saldo Atual (L)', required=True, default=0.0, digits=(16, 2), help='Saldo atual de combustível em litros')
    saldo_percentual = fields.Float(string='Saldo (%)', compute='_compute_saldo_percentual', digits=(16, 2), help='Percentual do tanque ocupado')
    fornecedor_id = fields.Many2one('res.partner', string='Fornecedor Principal', domain=[('is_company', '=', True)], help='Fornecedor principal de combustível')
    ultima_entrada_id = fields.Many2one('controle.combustivel.entrada', string='Última Entrada', readonly=True, help='Última entrada registrada')

    @api.depends('saldo_atual', 'capacidade_maxima')
    def _compute_saldo_percentual(self):
        """Calcula o percentual de ocupação do tanque"""
        for record in self:
            if record.capacidade_maxima > 0:
                record.saldo_percentual = (record.saldo_atual / record.capacidade_maxima) * 100
            else:
                record.saldo_percentual = 0.0

    @api.constrains('saldo_atual', 'capacidade_maxima')
    def _check_capacidade(self):
        """Valida que o saldo não ultrapasse a capacidade máxima"""
        for record in self:
            if record.saldo_atual < 0:
                raise ValidationError(_('O saldo não pode ser negativo!'))
            if record.saldo_atual > record.capacidade_maxima:
                raise ValidationError(_('O saldo não pode ultrapassar a capacidade máxima de %.2f L!') % record.capacidade_maxima)

    def action_registrar_entrada(self):
        """Abre wizard para registrar entrada de combustível"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Registrar Entrada'),
            'res_model': 'controle.combustivel.entrada',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_estoque_id': self.id},
        }

    def action_ajustar_saldo(self):
        """Permite ajuste manual do saldo"""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Ajustar Saldo'),
            'res_model': 'controle.combustivel.estoque',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }


class EntradaCombustivel(models.Model):
    _name = 'controle.combustivel.entrada'
    _description = 'Entrada de Combustível'
    _order = 'data desc'

    name = fields.Char(string='Código', required=True, default='Nova Entrada', readonly=True)
    estoque_id = fields.Many2one('controle.combustivel.estoque', string='Estoque', required=True)
    data = fields.Date(string='Data', required=True, default=fields.Date.today)
    litros = fields.Float(string='Litros', required=True, digits=(16, 3))
    valor_total = fields.Float(string='Valor Total', digits=(16, 2))
    nota_fiscal = fields.Char(string='Nota Fiscal', help='Número da nota fiscal')
    state = fields.Selection([
        ('rascunho', 'Rascunho'),
        ('confirmado', 'Confirmado'),
    ], string='Status', default='rascunho', required=True)

    def action_confirmar(self):
        """Confirma entrada e aumenta estoque"""
        for record in self:
            if record.state == 'rascunho':
                novo_saldo = record.estoque_id.saldo_atual + record.litros
                if novo_saldo > record.estoque_id.capacidade_maxima:
                    raise ValidationError(_('A entrada ultrapassaria a capacidade máxima!'))
                record.estoque_id.saldo_atual = novo_saldo
                record.state = 'confirmado'
