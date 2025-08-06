from src.database import db
from datetime import datetime

class Venda:
    def __init__(self, numero_venda, cliente_id, valor_total, desconto=0, observacoes=None):
        self.numero_venda = numero_venda
        self.cliente_id = cliente_id
        self.valor_total = valor_total
        self.desconto = desconto
        self.observacoes = observacoes
    
    @staticmethod
    def create(numero_venda, cliente_id, valor_total, desconto=0, observacoes=None):
        """Cria uma nova venda"""
        query = """
            INSERT INTO vendas (numero_venda, cliente_id, valor_total, desconto, observacoes)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, numero_venda, cliente_id, data_venda, valor_total, desconto, status_pagamento, observacoes
        """
        result = db.execute_query(query, (numero_venda, cliente_id, valor_total, desconto, observacoes), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_all(limit=100, offset=0):
        """Retorna todas as vendas"""
        query = """
            SELECT v.*, c.nome as cliente_nome 
            FROM vendas v
            LEFT JOIN clientes c ON v.cliente_id = c.id
            ORDER BY v.data_venda DESC
            LIMIT %s OFFSET %s
        """
        return db.execute_query(query, (limit, offset), fetch=True)
    
    @staticmethod
    def get_by_id(venda_id):
        """Retorna uma venda pelo ID"""
        query = """
            SELECT v.*, c.nome as cliente_nome 
            FROM vendas v
            LEFT JOIN clientes c ON v.cliente_id = c.id
            WHERE v.id = %s
        """
        result = db.execute_query(query, (venda_id,), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_by_cliente(cliente_id):
        """Retorna vendas de um cliente específico"""
        query = """
            SELECT v.*, c.nome as cliente_nome 
            FROM vendas v
            LEFT JOIN clientes c ON v.cliente_id = c.id
            WHERE v.cliente_id = %s
            ORDER BY v.data_venda DESC
        """
        return db.execute_query(query, (cliente_id,), fetch=True)
    
    @staticmethod
    def update_status_pagamento(venda_id, status):
        """Atualiza o status de pagamento de uma venda"""
        query = "UPDATE vendas SET status_pagamento = %s WHERE id = %s RETURNING *"
        result = db.execute_query(query, (status, venda_id), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_vendas_periodo(data_inicio, data_fim):
        """Retorna vendas por período"""
        query = """
            SELECT v.*, c.nome as cliente_nome 
            FROM vendas v
            LEFT JOIN clientes c ON v.cliente_id = c.id
            WHERE v.data_venda BETWEEN %s AND %s
            ORDER BY v.data_venda DESC
        """
        return db.execute_query(query, (data_inicio, data_fim), fetch=True)
    
    @staticmethod
    def get_resumo_vendas(data_inicio=None, data_fim=None):
        """Retorna resumo das vendas"""
        if data_inicio and data_fim:
            query = """
                SELECT 
                    COUNT(*) as total_vendas,
                    SUM(valor_total - desconto) as valor_total_vendas,
                    AVG(valor_total - desconto) as ticket_medio,
                    SUM(CASE WHEN status_pagamento = 'Pago' THEN valor_total - desconto ELSE 0 END) as valor_recebido,
                    SUM(CASE WHEN status_pagamento = 'Pendente' THEN valor_total - desconto ELSE 0 END) as valor_pendente
                FROM vendas
                WHERE data_venda BETWEEN %s AND %s
            """
            result = db.execute_query(query, (data_inicio, data_fim), fetch=True)
        else:
            query = """
                SELECT 
                    COUNT(*) as total_vendas,
                    SUM(valor_total - desconto) as valor_total_vendas,
                    AVG(valor_total - desconto) as ticket_medio,
                    SUM(CASE WHEN status_pagamento = 'Pago' THEN valor_total - desconto ELSE 0 END) as valor_recebido,
                    SUM(CASE WHEN status_pagamento = 'Pendente' THEN valor_total - desconto ELSE 0 END) as valor_pendente
                FROM vendas
            """
            result = db.execute_query(query, fetch=True)
        
        return result[0] if result else None

class ItemVenda:
    @staticmethod
    def create(venda_id, produto_id, quantidade, preco_unitario):
        """Cria um item de venda"""
        subtotal = quantidade * preco_unitario
        query = """
            INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco_unitario, subtotal)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, venda_id, produto_id, quantidade, preco_unitario, subtotal
        """
        result = db.execute_query(query, (venda_id, produto_id, quantidade, preco_unitario, subtotal), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_by_venda(venda_id):
        """Retorna itens de uma venda"""
        query = """
            SELECT iv.*, p.codigo, p.aplicacao 
            FROM itens_venda iv
            JOIN produtos p ON iv.produto_id = p.id
            WHERE iv.venda_id = %s
            ORDER BY iv.id
        """
        return db.execute_query(query, (venda_id,), fetch=True)
    
    @staticmethod
    def delete_by_venda(venda_id):
        """Remove todos os itens de uma venda"""
        query = "DELETE FROM itens_venda WHERE venda_id = %s"
        return db.execute_query(query, (venda_id,))

