from flask import Blueprint, request, jsonify
from src.models.cliente import Cliente

clientes_bp = Blueprint('clientes', __name__)

@clientes_bp.route('/clientes', methods=['GET'])
def get_clientes():
    """Lista todos os clientes"""
    try:
        clientes = Cliente.get_all()
        return jsonify({
            'success': True,
            'data': clientes,
            'total': len(clientes)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar clientes: {str(e)}'
        }), 500

@clientes_bp.route('/clientes/<int:cliente_id>', methods=['GET'])
def get_cliente(cliente_id):
    """Busca um cliente específico"""
    try:
        cliente = Cliente.get_by_id(cliente_id)
        if not cliente:
            return jsonify({
                'success': False,
                'message': 'Cliente não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': cliente
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar cliente: {str(e)}'
        }), 500

@clientes_bp.route('/clientes', methods=['POST'])
def create_cliente():
    """Cria um novo cliente"""
    try:
        data = request.get_json()
        
        # Validação dos campos obrigatórios
        if 'nome' not in data:
            return jsonify({
                'success': False,
                'message': 'Campo obrigatório: nome'
            }), 400
        
        cliente = Cliente.create(
            nome=data['nome'],
            documento=data.get('documento'),
            telefone=data.get('telefone'),
            email=data.get('email'),
            endereco=data.get('endereco'),
            condicoes_pagamento=data.get('condicoes_pagamento')
        )
        
        return jsonify({
            'success': True,
            'data': cliente,
            'message': 'Cliente criado com sucesso'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao criar cliente: {str(e)}'
        }), 500

@clientes_bp.route('/clientes/<int:cliente_id>', methods=['PUT'])
def update_cliente(cliente_id):
    """Atualiza um cliente"""
    try:
        data = request.get_json()
        
        cliente = Cliente.update(cliente_id, **data)
        if not cliente:
            return jsonify({
                'success': False,
                'message': 'Cliente não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': cliente,
            'message': 'Cliente atualizado com sucesso'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar cliente: {str(e)}'
        }), 500

@clientes_bp.route('/clientes/<int:cliente_id>', methods=['DELETE'])
def delete_cliente(cliente_id):
    """Remove um cliente (soft delete)"""
    try:
        result = Cliente.delete(cliente_id)
        if result == 0:
            return jsonify({
                'success': False,
                'message': 'Cliente não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Cliente removido com sucesso'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao remover cliente: {str(e)}'
        }), 500

@clientes_bp.route('/clientes/search', methods=['GET'])
def search_clientes():
    """Busca clientes por termo"""
    try:
        termo = request.args.get('q', '')
        if not termo:
            return jsonify({
                'success': False,
                'message': 'Termo de busca é obrigatório'
            }), 400
        
        clientes = Cliente.search(termo)
        return jsonify({
            'success': True,
            'data': clientes,
            'total': len(clientes)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro na busca: {str(e)}'
        }), 500

