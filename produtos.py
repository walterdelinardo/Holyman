from flask import Blueprint, request, jsonify
from src.models.produto import Produto
from src.models.movimentacao_estoque import MovimentacaoEstoque

produtos_bp = Blueprint('produtos', __name__)

@produtos_bp.route('/produtos', methods=['GET'])
def get_produtos():
    """Lista todos os produtos"""
    try:
        produtos = Produto.get_all()
        return jsonify({
            'success': True,
            'data': produtos,
            'total': len(produtos)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar produtos: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['GET'])
def get_produto(produto_id):
    """Busca um produto específico"""
    try:
        produto = Produto.get_by_id(produto_id)
        if not produto:
            return jsonify({
                'success': False,
                'message': 'Produto não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': produto
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar produto: {str(e)}'
        }), 500

@produtos_bp.route('/produtos', methods=['POST'])
def create_produto():
    """Cria um novo produto"""
    try:
        data = request.get_json()
        
        # Validação dos campos obrigatórios
        required_fields = ['codigo', 'aplicacao', 'preco']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo obrigatório: {field}'
                }), 400
        
        # Verificar se o código já existe
        produto_existente = Produto.get_by_codigo(data['codigo'])
        if produto_existente:
            return jsonify({
                'success': False,
                'message': 'Código do produto já existe'
            }), 400
        
        produto = Produto.create(
            codigo=data['codigo'],
            aplicacao=data['aplicacao'],
            preco=data['preco'],
            unidade_medida=data.get('unidade_medida', 'peça'),
            estoque_atual=data.get('estoque_atual', 0),
            estoque_minimo=data.get('estoque_minimo', 0)
        )
        
        return jsonify({
            'success': True,
            'data': produto,
            'message': 'Produto criado com sucesso'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao criar produto: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['PUT'])
def update_produto(produto_id):
    """Atualiza um produto"""
    try:
        data = request.get_json()
        
        produto = Produto.update(produto_id, **data)
        if not produto:
            return jsonify({
                'success': False,
                'message': 'Produto não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'data': produto,
            'message': 'Produto atualizado com sucesso'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar produto: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['DELETE'])
def delete_produto(produto_id):
    """Remove um produto (soft delete)"""
    try:
        result = Produto.delete(produto_id)
        if result == 0:
            return jsonify({
                'success': False,
                'message': 'Produto não encontrado'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Produto removido com sucesso'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao remover produto: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/search', methods=['GET'])
def search_produtos():
    """Busca produtos por termo"""
    try:
        termo = request.args.get('q', '')
        if not termo:
            return jsonify({
                'success': False,
                'message': 'Termo de busca é obrigatório'
            }), 400
        
        produtos = Produto.search(termo)
        return jsonify({
            'success': True,
            'data': produtos,
            'total': len(produtos)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro na busca: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/estoque-baixo', methods=['GET'])
def get_estoque_baixo():
    """Lista produtos com estoque baixo"""
    try:
        produtos = Produto.get_estoque_baixo()
        return jsonify({
            'success': True,
            'data': produtos,
            'total': len(produtos)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar produtos com estoque baixo: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/<int:produto_id>/movimentacoes', methods=['GET'])
def get_movimentacoes_produto(produto_id):
    """Lista movimentações de um produto"""
    try:
        limit = int(request.args.get('limit', 50))
        movimentacoes = MovimentacaoEstoque.get_by_produto(produto_id, limit)
        
        return jsonify({
            'success': True,
            'data': movimentacoes,
            'total': len(movimentacoes)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao buscar movimentações: {str(e)}'
        }), 500

@produtos_bp.route('/produtos/<int:produto_id>/movimentar', methods=['POST'])
def movimentar_estoque(produto_id):
    """Movimenta estoque de um produto"""
    try:
        data = request.get_json()
        
        # Validação dos campos obrigatórios
        required_fields = ['tipo_movimentacao', 'quantidade']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo obrigatório: {field}'
                }), 400
        
        # Verificar se o produto existe
        produto = Produto.get_by_id(produto_id)
        if not produto:
            return jsonify({
                'success': False,
                'message': 'Produto não encontrado'
            }), 404
        
        # Criar movimentação
        movimentacao = MovimentacaoEstoque.create(
            produto_id=produto_id,
            tipo_movimentacao=data['tipo_movimentacao'],
            quantidade=data['quantidade'],
            origem_destino=data.get('origem_destino'),
            observacoes=data.get('observacoes'),
            usuario_id=data.get('usuario_id')
        )
        
        # Atualizar estoque do produto
        Produto.atualizar_estoque(produto_id, data['quantidade'], data['tipo_movimentacao'])
        
        return jsonify({
            'success': True,
            'data': movimentacao,
            'message': 'Movimentação realizada com sucesso'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao movimentar estoque: {str(e)}'
        }), 500

