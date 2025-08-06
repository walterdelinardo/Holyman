from src.database import db
from datetime import datetime

class Produto:
    def __init__(self, codigo, aplicacao, preco, unidade_medida='peça', estoque_atual=0, estoque_minimo=0):
        self.codigo = codigo
        self.aplicacao = aplicacao
        self.preco = preco
        self.unidade_medida = unidade_medida
        self.estoque_atual = estoque_atual
        self.estoque_minimo = estoque_minimo
    
    @staticmethod
    def create(codigo, aplicacao, preco, unidade_medida='peça', estoque_atual=0, estoque_minimo=0):
        """Cria um novo produto"""
        query = """
            INSERT INTO produtos (codigo, aplicacao, preco, unidade_medida, estoque_atual, estoque_minimo)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, codigo, aplicacao, preco, unidade_medida, estoque_atual, estoque_minimo, ativo, created_at
        """
        result = db.execute_query(query, (codigo, aplicacao, preco, unidade_medida, estoque_atual, estoque_minimo), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_all(ativo=True):
        """Retorna todos os produtos"""
        query = "SELECT * FROM produtos WHERE ativo = %s ORDER BY codigo"
        return db.execute_query(query, (ativo,), fetch=True)
    
    @staticmethod
    def get_by_id(produto_id):
        """Retorna um produto pelo ID"""
        query = "SELECT * FROM produtos WHERE id = %s AND ativo = TRUE"
        result = db.execute_query(query, (produto_id,), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_by_codigo(codigo):
        """Retorna um produto pelo código"""
        query = "SELECT * FROM produtos WHERE codigo = %s AND ativo = TRUE"
        result = db.execute_query(query, (codigo,), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def update(produto_id, **kwargs):
        """Atualiza um produto"""
        allowed_fields = ['codigo', 'aplicacao', 'preco', 'unidade_medida', 'estoque_atual', 'estoque_minimo']
        updates = []
        values = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = %s")
                values.append(value)
        
        if not updates:
            return None
        
        values.append(produto_id)
        query = f"UPDATE produtos SET {', '.join(updates)} WHERE id = %s RETURNING *"
        result = db.execute_query(query, values, fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def delete(produto_id):
        """Desativa um produto (soft delete)"""
        query = "UPDATE produtos SET ativo = FALSE WHERE id = %s"
        return db.execute_query(query, (produto_id,))
    
    @staticmethod
    def search(termo):
        """Busca produtos por código ou aplicação"""
        query = """
            SELECT * FROM produtos 
            WHERE ativo = TRUE AND (
                codigo ILIKE %s OR 
                aplicacao ILIKE %s
            )
            ORDER BY codigo
        """
        termo_busca = f"%{termo}%"
        return db.execute_query(query, (termo_busca, termo_busca), fetch=True)
    
    @staticmethod
    def get_estoque_baixo():
        """Retorna produtos com estoque abaixo do mínimo"""
        query = """
            SELECT * FROM produtos 
            WHERE ativo = TRUE AND estoque_atual <= estoque_minimo
            ORDER BY codigo
        """
        return db.execute_query(query, fetch=True)
    
    @staticmethod
    def atualizar_estoque(produto_id, quantidade, tipo_movimentacao):
        """Atualiza o estoque de um produto"""
        if tipo_movimentacao == 'entrada':
            query = "UPDATE produtos SET estoque_atual = estoque_atual + %s WHERE id = %s"
        elif tipo_movimentacao == 'saida':
            query = "UPDATE produtos SET estoque_atual = estoque_atual - %s WHERE id = %s"
        else:
            return False
        
        return db.execute_query(query, (quantidade, produto_id)) > 0

