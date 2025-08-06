from src.database import db
from datetime import datetime

class MovimentacaoEstoque:
    def __init__(self, produto_id, tipo_movimentacao, quantidade, origem_destino=None, observacoes=None, usuario_id=None):
        self.produto_id = produto_id
        self.tipo_movimentacao = tipo_movimentacao
        self.quantidade = quantidade
        self.origem_destino = origem_destino
        self.observacoes = observacoes
        self.usuario_id = usuario_id
    
    @staticmethod
    def create(produto_id, tipo_movimentacao, quantidade, origem_destino=None, observacoes=None, usuario_id=None):
        """Cria uma nova movimentação de estoque"""
        query = """
            INSERT INTO movimentacoes_estoque (produto_id, tipo_movimentacao, quantidade, origem_destino, observacoes, usuario_id)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, produto_id, tipo_movimentacao, quantidade, data_movimentacao, origem_destino, observacoes, usuario_id
        """
        result = db.execute_query(query, (produto_id, tipo_movimentacao, quantidade, origem_destino, observacoes, usuario_id), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_by_produto(produto_id, limit=50):
        """Retorna movimentações de um produto específico"""
        query = """
            SELECT m.*, p.codigo, p.aplicacao 
            FROM movimentacoes_estoque m
            JOIN produtos p ON m.produto_id = p.id
            WHERE m.produto_id = %s
            ORDER BY m.data_movimentacao DESC
            LIMIT %s
        """
        return db.execute_query(query, (produto_id, limit), fetch=True)
    
    @staticmethod
    def get_all(limit=100, offset=0):
        """Retorna todas as movimentações"""
        query = """
            SELECT m.*, p.codigo, p.aplicacao 
            FROM movimentacoes_estoque m
            JOIN produtos p ON m.produto_id = p.id
            ORDER BY m.data_movimentacao DESC
            LIMIT %s OFFSET %s
        """
        return db.execute_query(query, (limit, offset), fetch=True)
    
    @staticmethod
    def get_by_periodo(data_inicio, data_fim, tipo_movimentacao=None):
        """Retorna movimentações por período"""
        if tipo_movimentacao:
            query = """
                SELECT m.*, p.codigo, p.aplicacao 
                FROM movimentacoes_estoque m
                JOIN produtos p ON m.produto_id = p.id
                WHERE m.data_movimentacao BETWEEN %s AND %s
                AND m.tipo_movimentacao = %s
                ORDER BY m.data_movimentacao DESC
            """
            return db.execute_query(query, (data_inicio, data_fim, tipo_movimentacao), fetch=True)
        else:
            query = """
                SELECT m.*, p.codigo, p.aplicacao 
                FROM movimentacoes_estoque m
                JOIN produtos p ON m.produto_id = p.id
                WHERE m.data_movimentacao BETWEEN %s AND %s
                ORDER BY m.data_movimentacao DESC
            """
            return db.execute_query(query, (data_inicio, data_fim), fetch=True)
    
    @staticmethod
    def get_resumo_movimentacoes(data_inicio=None, data_fim=None):
        """Retorna resumo das movimentações por tipo"""
        if data_inicio and data_fim:
            query = """
                SELECT 
                    tipo_movimentacao,
                    COUNT(*) as total_movimentacoes,
                    SUM(quantidade) as quantidade_total
                FROM movimentacoes_estoque
                WHERE data_movimentacao BETWEEN %s AND %s
                GROUP BY tipo_movimentacao
                ORDER BY tipo_movimentacao
            """
            return db.execute_query(query, (data_inicio, data_fim), fetch=True)
        else:
            query = """
                SELECT 
                    tipo_movimentacao,
                    COUNT(*) as total_movimentacoes,
                    SUM(quantidade) as quantidade_total
                FROM movimentacoes_estoque
                GROUP BY tipo_movimentacao
                ORDER BY tipo_movimentacao
            """
            return db.execute_query(query, fetch=True)

