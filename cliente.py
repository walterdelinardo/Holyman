from src.database import db

class Cliente:
    def __init__(self, nome, documento=None, telefone=None, email=None, endereco=None, condicoes_pagamento=None):
        self.nome = nome
        self.documento = documento
        self.telefone = telefone
        self.email = email
        self.endereco = endereco
        self.condicoes_pagamento = condicoes_pagamento
    
    @staticmethod
    def create(nome, documento=None, telefone=None, email=None, endereco=None, condicoes_pagamento=None):
        """Cria um novo cliente"""
        query = """
            INSERT INTO clientes (nome, documento, telefone, email, endereco, condicoes_pagamento)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, nome, documento, telefone, email, endereco, condicoes_pagamento, ativo, created_at
        """
        result = db.execute_query(query, (nome, documento, telefone, email, endereco, condicoes_pagamento), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def get_all(ativo=True):
        """Retorna todos os clientes"""
        query = "SELECT * FROM clientes WHERE ativo = %s ORDER BY nome"
        return db.execute_query(query, (ativo,), fetch=True)
    
    @staticmethod
    def get_by_id(cliente_id):
        """Retorna um cliente pelo ID"""
        query = "SELECT * FROM clientes WHERE id = %s AND ativo = TRUE"
        result = db.execute_query(query, (cliente_id,), fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def update(cliente_id, **kwargs):
        """Atualiza um cliente"""
        allowed_fields = ['nome', 'documento', 'telefone', 'email', 'endereco', 'condicoes_pagamento']
        updates = []
        values = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = %s")
                values.append(value)
        
        if not updates:
            return None
        
        values.append(cliente_id)
        query = f"UPDATE clientes SET {', '.join(updates)} WHERE id = %s RETURNING *"
        result = db.execute_query(query, values, fetch=True)
        return result[0] if result else None
    
    @staticmethod
    def delete(cliente_id):
        """Desativa um cliente (soft delete)"""
        query = "UPDATE clientes SET ativo = FALSE WHERE id = %s"
        return db.execute_query(query, (cliente_id,))
    
    @staticmethod
    def search(termo):
        """Busca clientes por nome, documento ou telefone"""
        query = """
            SELECT * FROM clientes 
            WHERE ativo = TRUE AND (
                nome ILIKE %s OR 
                documento ILIKE %s OR
                telefone ILIKE %s
            )
            ORDER BY nome
        """
        termo_busca = f"%{termo}%"
        return db.execute_query(query, (termo_busca, termo_busca, termo_busca), fetch=True)

