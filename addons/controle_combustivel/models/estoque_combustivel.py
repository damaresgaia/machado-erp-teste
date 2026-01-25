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
    
    # Integration with Odoo's native stock module
    product_id = fields.Many2one('product.product', string='Produto Combustível', 
        domain=[('type', '=', 'product')],
        help='Produto que representa o combustível no estoque Odoo')
    location_id = fields.Many2one('stock.location', string='Localização do Tanque',
        domain=[('usage', '=', 'internal')],
        help='Localização física do tanque no estoque Odoo')
    stock_quant_qty = fields.Float(string='Qtd. Estoque Odoo', compute='_compute_stock_quant_qty',
        digits=(16, 2), help='Quantidade do produto na localização conforme estoque Odoo')

    @api.depends('saldo_atual', 'capacidade_maxima')
    def _compute_saldo_percentual(self):
        """Calcula o percentual de ocupação do tanque"""
        for record in self:
            if record.capacidade_maxima > 0:
                record.saldo_percentual = (record.saldo_atual / record.capacidade_maxima) * 100
            else:
                record.saldo_percentual = 0.0

    @api.depends('product_id', 'location_id')
    def _compute_stock_quant_qty(self):
        """Busca a quantidade do produto na localização do estoque Odoo"""
        for record in self:
            if record.product_id and record.location_id:
                quant = self.env['stock.quant'].search([
                    ('product_id', '=', record.product_id.id),
                    ('location_id', '=', record.location_id.id)
                ], limit=1)
                record.stock_quant_qty = quant.quantity if quant else 0.0
            else:
                record.stock_quant_qty = 0.0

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
    stock_move_id = fields.Many2one('stock.move', string='Movimento de Estoque', readonly=True, help='Movimento de estoque gerado para esta entrada')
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
                
                # Gerar movimento de entrada no estoque nativo do Odoo
                if record.estoque_id.product_id and record.estoque_id.location_id:
                    record._criar_movimento_entrada_estoque()
    
    def action_cancelar(self):
        """Cancela a entrada e reverte estoque"""
        for record in self:
            if record.state == 'confirmado':
                if record.estoque_id:
                    record.estoque_id.saldo_atual -= record.litros
                
                # Reverter movimento de estoque nativo
                if record.stock_move_id:
                    record._reverter_movimento_estoque()
                
                record.state = 'rascunho'
    
    def _reverter_movimento_estoque(self):
        """Reverte o movimento de estoque criado para esta entrada"""
        if not self.stock_move_id:
            return
        
        estoque = self.estoque_id
        if not estoque.product_id or not estoque.location_id:
            return
        
        try:
            # Buscar localização de origem do movimento original
            move_original = self.stock_move_id
            location_origem = move_original.location_dest_id
            location_destino = move_original.location_id
            
            # Criar movimento reverso (saída)
            move_vals = {
                'name': _('Reversão Entrada %s') % self.name,
                'product_id': estoque.product_id.id,
                'product_uom': estoque.product_id.uom_id.id,
                'location_id': location_origem.id,
                'location_dest_id': location_destino.id,
                'product_uom_qty': self.litros,
                'origin': _('Reversão Entrada %s') % self.name,
            }
            
            move_reverso = self.env['stock.move'].create(move_vals)
            move_reverso._action_confirm()
            move_reverso._action_assign()
            move_reverso._action_done()
        except Exception as e:
            # Se falhar, apenas loga o erro mas não impede o cancelamento
            import logging
            _logger = logging.getLogger(__name__)
            _logger.warning(_('Erro ao reverter movimento de estoque: %s') % str(e))
    
    def _criar_movimento_entrada_estoque(self):
        """Cria movimento de entrada no estoque nativo do Odoo"""
        estoque = self.estoque_id
        if not estoque.product_id or not estoque.location_id:
            return
        
        # Buscar localização de fornecedor ou usar a localização padrão de entrada
        location_supplier = self.env.ref('stock.stock_location_suppliers', raise_if_not_found=False)
        if not location_supplier:
            # Se não existir, usar a própria localização (ajuste manual)
            location_supplier = estoque.location_id
        
        # Criar movimento de entrada
        try:
            move_vals = {
                'name': _('Entrada Combustível %s') % self.name,
                'product_id': estoque.product_id.id,
                'product_uom': estoque.product_id.uom_id.id,
                'location_id': location_supplier.id,
                'location_dest_id': estoque.location_id.id,
                'product_uom_qty': self.litros,
                'origin': _('Entrada %s') % self.name,
            }
            
            move = self.env['stock.move'].create(move_vals)
            move._action_confirm()
            move._action_assign()
            move._action_done()
            
            # Salvar referência do movimento para poder reverter depois
            self.stock_move_id = move.id
        except Exception as e:
            # Se falhar, apenas loga o erro mas não impede a entrada
            import logging
            _logger = logging.getLogger(__name__)
            _logger.warning(_('Erro ao criar movimento de estoque: %s') % str(e))
