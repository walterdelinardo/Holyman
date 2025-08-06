from flask import Blueprint, request, jsonify
from src.models.venda import Venda, ItemVenda
from src.models.produto import Produto
from datetime import datetime

vendas_bp = Blueprint('vendas', __name__)

@vendas_bp.route('/vendas', methods=['GET'])
def get_vendas():
    """Lista todas as vendas"""
    try:
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        vendas = Venda.get_all(limit, offset)
        return jsonify({
            'success': True,
            'data': vendas,
            'total': len(vendas)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar vendas: {str(e)}'
        }), 500

@vendas_bp.route('/vendas/<int:venda_id>', methods=['GET'])
def get_venda(venda_id):
    """Busca uma venda específica com seus itens"""
    try:
        venda = Venda.get_by_id(venda_id)
        if not venda:
            return jsonify({
                'success': False,
                'message': 'Venda não encontrada'
            }), 404
        
        # Buscar itens da venda
        itens = ItemVenda.get_by_venda(venda_id)
        venda['itens'] = itens
        
        return jsonify({
            'success': True,
            'data': venda
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar venda: {str(e)}'
        }), 500

@vendas_bp.route('/vendas', methods=['POST'])
def create_venda():
    """Cria uma nova venda"""
    try:
        data = request.get_json()
        
        # Validação dos campos obrigatórios
        required_fields = ['numero_venda', 'cliente_id', 'itens']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo obrigatório: {field}'
                }), 400
        
        if not data['itens']:
            return jsonify({
                'success': False,
                'message': 'A venda deve ter pelo menos um item'
            }), 400
        
        # Calcular valor total
        valor_total = 0
        for item in data['itens']:
            if 'produto_id' not in item or 'quantidade' not in item or 'preco_unitario' not in item:
                return jsonify({
                    'success': False,
                    'message': 'Cada item deve ter produto_id, quantidade e preco_unitario'
                }), 400
            
            # Verificar se o produto existe
            produto = Produto.get_by_id(item['produto_id'])
            if not produto:
                return jsonify({
                    'success': False,
                    'message': f'Produto {item["produto_id"]} não encontrado'
                }), 400
            
            valor_total += item['quantidade'] * item['preco_unitario']
        
        # Aplicar desconto se houver
        desconto = data.get('desconto', 0)
        
        # Criar venda
        venda = Venda.create(
            numero_venda=data['numero_venda'],
            cliente_id=data['cliente_id'],
            valor_total=valor_total,
            desconto=desconto,
            observacoes=data.get('observacoes')
        )
        
        if not venda:
            return jsonify({
                'success': False,
                'message': 'Erro ao criar venda'
            }), 500
        
        # Criar itens da venda
        itens_criados = []
        for item in data['itens']:
            item_venda = ItemVenda.create(
                venda_id=venda['id'],
                produto_id=item['produto_id'],
                quantidade=item['quantidade'],
                preco_unitario=item['preco_unitario']
            )
            if item_venda:
                itens_criados.append(item_venda)
                
                # Baixar estoque do produto
                Produto.atualizar_estoque(item['produto_id'], item['quantidade'], 'saida')
        
        venda['itens'] = itens_criados
        
        return jsonify({
            'success': True,
            'data': venda,
            'message': 'Venda criada com sucesso'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao criar venda: {str(e)}'
        }), 500

@vendas_bp.route('/vendas/<int:venda_id>/status', methods=['PUT'])
def update_status_venda(venda_id):
    """Atualiza o status de pagamento de uma venda"""
    try:
        data = request.get_json()
        
        if 'status_pagamento' not in data:
            return jsonify({
                'success': False,
                'message': 'Campo obrigatório: status_pagamento'
            }), 400
        
        venda = Venda.update_status_pagamento(venda_id, data['status_pagamento'])
        if not venda:
            return jsonify({
                'success': False,
                'message': 'Venda não encontrada'
            }), 404
        
        return jsonify({
            'success': True,
            'data': venda,
            'message': 'Status atualizado com sucesso'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar status: {str(e)}'
        }), 500

@vendas_bp.route('/vendas/cliente/<int:cliente_id>', methods=['GET'])
def get_vendas_cliente(cliente_id):
    """Lista vendas de um cliente específico"""
    try:
        vendas = Venda.get_by_cliente(cliente_id)
        return jsonify({
            'success': True,
            'data': vendas,
            'total': len(vendas)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar vendas do cliente: {str(e)}'
        }), 500

@vendas_bp.route('/vendas/periodo', methods=['GET'])
def get_vendas_periodo():
    """Lista vendas por período"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        if not data_inicio or not data_fim:
            return jsonify({
                'success': False,
                'message': 'Parâmetros obrigatórios: data_inicio e data_fim'
            }), 400
        
        vendas = Venda.get_vendas_periodo(data_inicio, data_fim)
        return jsonify({
            'success': True,
            'data': vendas,
            'total': len(vendas)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar vendas por período: {str(e)}'
        }), 500

@vendas_bp.route('/vendas/resumo', methods=['GET'])
def get_resumo_vendas():
    """Retorna resumo das vendas"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        resumo = Venda.get_resumo_vendas(data_inicio, data_fim)
        return jsonify({
            'success': True,
            'data': resumo
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao gerar resumo: {str(e)}'
        }), 500

