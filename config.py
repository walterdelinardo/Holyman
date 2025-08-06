import os

class Config:
    # Configuração do banco de dados PostgreSQL
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'postgresql://holyman_user:holyman123@localhost/holyman_db'
    
    # Configuração do Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'holy-man-secret-key-2024'
    
    # Configuração CORS
    CORS_ORIGINS = ['*']  # Permitir todas as origens para desenvolvimento
    
    # Configuração JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'holy-man-jwt-secret-2024'
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 hora
    
    # Configuração de upload de arquivos
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Configuração de logs
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'

