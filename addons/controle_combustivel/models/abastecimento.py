# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class Abastecimento(models.Model):
    _name = 'controle.combustivel.abastecimento'
    _description = 'Abastecimento de Combustível'
    _order = 'data_hora desc'

    name = fields.Char(string='Código', required=True, default=lambda self: _('Novo'), readonly=True)
    equipamento_id = fields.Many2one('maintenance.equipment', string='Equipamento', required=True, help='Equipamento ou veículo a ser abastecido')
    data_hora = fields.Datetime(string='Data e Hora', required=True, default=fields.Datetime.now)
    horimetro_odometro = fields.Float(string='Horímetro/Odômetro', required=True, digits=(16, 2), help='Horímetro para equipamentos ou odômetro para veículos')
    litros = fields.Float(string='Litros', required=True, digits=(16, 3), help='Quantidade de litros abastecidos')
    valor_litro = fields.Float(string='Valor por Litro', required=True, digits=(16, 2), help='Valor unitário do litro')
    total = fields.Float(string='Total', compute='_compute_total', store=True, digits=(16, 2), readonly=True)
    usuario_responsavel_id = fields.Many2one('res.users', string='Usuário Responsável', required=True, default=lambda self: self.env.user)
    motorista_id = fields.Many2one('res.partner', string='Motorista', domain=[('is_company', '=', False)], help='Motorista responsável pelo abastecimento')
    estoque_id = fields.Many2one('controle.combustivel.estoque', string='Estoque', required=True, default=lambda self: self._get_default_estoque())
    stock_move_id = fields.Many2one('stock.move', string='Movimento de Estoque', readonly=True, help='Movimento de estoque gerado para este abastecimento')
    state = fields.Selection([
        ('rascunho', 'Rascunho'),
        ('confirmado', 'Confirmado'),
    ], string='Status', default='rascunho', required=True)

    @api.model
    def _get_default_estoque(self):
        """Retorna o estoque padrão (primeiro registro)"""
        estoque = self.env['controle.combustivel.estoque'].search([], limit=1)
        return estoque.id if estoque else False

    @api.depends('litros', 'valor_litro')
    def _compute_total(self):
        """Calcula o total automaticamente"""
        for record in self:
            record.total = record.litros * record.valor_litro

    @api.model_create_multi
    def create(self, vals_list):
        """Gera código sequencial e atualiza estoque ao confirmar"""
        if not isinstance(vals_list, list):
            vals_list = [vals_list]
        
        for vals in vals_list:
            if vals.get('name', _('Novo')) == _('Novo'):
                vals['name'] = self.env['ir.sequence'].next_by_code('controle.combustivel.abastecimento') or _('Novo')
        
        abastecimentos = super(Abastecimento, self).create(vals_list)
        
        for abastecimento in abastecimentos:
            if abastecimento.state == 'confirmado':
                abastecimento._atualizar_estoque()
        
        return abastecimentos

    def write(self, vals):
        """Atualiza estoque quando muda de rascunho para confirmado"""
        estados_anteriores = {r.id: r.state for r in self}
        result = super(Abastecimento, self).write(vals)
        
        for record in self:
            estado_anterior = estados_anteriores.get(record.id, 'rascunho')
            if vals.get('state') == 'confirmado' and estado_anterior == 'rascunho':
                record._atualizar_estoque()
            elif vals.get('state') == 'rascunho' and estado_anterior == 'confirmado':
                if record.estoque_id:
                    record.estoque_id.saldo_atual += record.litros
                # Reverter movimento de estoque nativo
                if record.stock_move_id:
                    record._reverter_movimento_estoque()
        
        return result

    def _atualizar_estoque(self):
        """Reduz o estoque quando abastecimento é confirmado"""
        for record in self:
            if record.estoque_id and record.litros > 0:
                if record.estoque_id.saldo_atual < record.litros:
                    raise ValidationError(_('Estoque insuficiente! Saldo atual: %.2f L') % record.estoque_id.saldo_atual)
                record.estoque_id.saldo_atual -= record.litros
                
                # Gerar movimento de saída no estoque nativo do Odoo
                if record.estoque_id.product_id and record.estoque_id.location_id:
                    record._criar_movimento_saida_estoque()
    
    def _criar_movimento_saida_estoque(self):
        """Cria movimento de saída no estoque nativo do Odoo"""
        estoque = self.estoque_id
        if not estoque.product_id or not estoque.location_id:
            return
        
        # Buscar localização de consumo (clientes) ou usar ajuste interno
        location_dest = self.env.ref('stock.stock_location_customers', raise_if_not_found=False)
        if not location_dest:
            # Se não existir, usar a própria localização (ajuste interno)
            location_dest = estoque.location_id
        
        # Criar movimento de saída
        try:
            move_vals = {
                'name': _('Abastecimento %s - %s') % (self.name, self.equipamento_id.name or ''),
                'product_id': estoque.product_id.id,
                'product_uom': estoque.product_id.uom_id.id,
                'location_id': estoque.location_id.id,
                'location_dest_id': location_dest.id,
                'product_uom_qty': self.litros,
                'origin': _('Abastecimento %s') % self.name,
            }
            
            move = self.env['stock.move'].create(move_vals)
            move._action_confirm()
            move._action_assign()
            move._action_done()
            
            # Salvar referência do movimento para poder reverter depois
            self.stock_move_id = move.id
        except Exception as e:
            # Se falhar, apenas loga o erro mas não impede o abastecimento
            import logging
            _logger = logging.getLogger(__name__)
            _logger.warning(_('Erro ao criar movimento de estoque: %s') % str(e))

    def action_confirmar(self):
        """Confirma o abastecimento"""
        for record in self:
            if record.state == 'rascunho':
                record.state = 'confirmado'

    def action_cancelar(self):
        """Cancela o abastecimento e reverte estoque"""
        for record in self:
            if record.state == 'confirmado':
                if record.estoque_id:
                    record.estoque_id.saldo_atual += record.litros
                
                # Reverter movimento de estoque nativo
                if record.stock_move_id:
                    record._reverter_movimento_estoque()
                
                record.state = 'rascunho'
    
    def _reverter_movimento_estoque(self):
        """Reverte o movimento de estoque criado para este abastecimento"""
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
            
            # Criar movimento reverso (entrada)
            move_vals = {
                'name': _('Reversão Abastecimento %s - %s') % (self.name, self.equipamento_id.name or ''),
                'product_id': estoque.product_id.id,
                'product_uom': estoque.product_id.uom_id.id,
                'location_id': location_origem.id,
                'location_dest_id': location_destino.id,
                'product_uom_qty': self.litros,
                'origin': _('Reversão Abastecimento %s') % self.name,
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

    @api.constrains('litros', 'valor_litro')
    def _check_valores_positivos(self):
        """Valida que litros e valor_litro sejam positivos"""
        for record in self:
            if record.litros <= 0:
                raise ValidationError(_('A quantidade de litros deve ser maior que zero!'))
            if record.valor_litro <= 0:
                raise ValidationError(_('O valor por litro deve ser maior que zero!'))
