import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
import sys

# Configuração da conexão com o banco
DATABASE_URL = 'postgresql://holyman_user:holyman123@localhost/holyman_db'

def conectar_banco():
    """Conecta ao banco de dados PostgreSQL"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        print(f"Erro ao conectar ao banco: {e}")
        return None

def limpar_dados_produto(df):
    """Limpa e padroniza os dados dos produtos"""
    # Remover linhas com código vazio ou NaN
    df = df.dropna(subset=['CODIGO'])
    
    # Converter código para string e remover espaços
    df['CODIGO'] = df['CODIGO'].astype(str).str.strip()
    
    # Filtrar apenas códigos numéricos (produtos válidos)
    df = df[df['CODIGO'].str.isnumeric()]
    
    # Limpar aplicação
    df['APLICACAO'] = df['APLICACAO'].fillna('').astype(str).str.strip()
    
    # Converter preço para float
    df['PRECO'] = pd.to_numeric(df['PRECO'], errors='coerce')
    
    # Remover produtos com preço inválido
    df = df.dropna(subset=['PRECO'])
    
    # Remover duplicatas baseado no código
    df = df.drop_duplicates(subset=['CODIGO'], keep='first')
    
    return df

def importar_arquivo_excel(arquivo_path, header_row=3):
    """Importa dados de um arquivo Excel"""
    try:
        print(f"Lendo arquivo: {arquivo_path}")
        
        # Ler o arquivo Excel
        df = pd.read_excel(arquivo_path, header=header_row)
        
        # Verificar se as colunas esperadas existem
        if len(df.columns) >= 3:
            # Renomear colunas para padronizar
            df.columns = ['CODIGO', 'APLICACAO', 'PRECO'] + list(df.columns[3:])
        else:
            print(f"Arquivo {arquivo_path} não possui o formato esperado")
            return pd.DataFrame()
        
        # Limpar dados
        df = limpar_dados_produto(df)
        
        print(f"Produtos válidos encontrados: {len(df)}")
        return df
        
    except Exception as e:
        print(f"Erro ao ler arquivo {arquivo_path}: {e}")
        return pd.DataFrame()

def inserir_produtos_banco(df, conn):
    """Insere produtos no banco de dados"""
    cursor = conn.cursor()
    produtos_inseridos = 0
    produtos_atualizados = 0
    
    try:
        for _, row in df.iterrows():
            codigo = row['CODIGO']
            aplicacao = row['APLICACAO']
            preco = float(row['PRECO'])
            
            # Verificar se o produto já existe
            cursor.execute("SELECT id FROM produtos WHERE codigo = %s", (codigo,))
            produto_existente = cursor.fetchone()
            
            if produto_existente:
                # Atualizar produto existente
                cursor.execute("""
                    UPDATE produtos 
                    SET aplicacao = %s, preco = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE codigo = %s
                """, (aplicacao, preco, codigo))
                produtos_atualizados += 1
                print(f"Produto atualizado: {codigo} - {aplicacao[:50]}...")
            else:
                # Inserir novo produto
                cursor.execute("""
                    INSERT INTO produtos (codigo, aplicacao, preco, unidade_medida, estoque_atual, estoque_minimo)
                    VALUES (%s, %s, %s, 'peça', 0, 0)
                """, (codigo, aplicacao, preco))
                produtos_inseridos += 1
                print(f"Produto inserido: {codigo} - {aplicacao[:50]}...")
        
        conn.commit()
        print(f"\nResumo da importação:")
        print(f"Produtos inseridos: {produtos_inseridos}")
        print(f"Produtos atualizados: {produtos_atualizados}")
        print(f"Total processado: {produtos_inseridos + produtos_atualizados}")
        
    except Exception as e:
        conn.rollback()
        print(f"Erro ao inserir produtos: {e}")
    finally:
        cursor.close()

def main():
    print("=== Importação de Produtos Holy Man ===\n")
    
    # Conectar ao banco
    conn = conectar_banco()
    if not conn:
        print("Não foi possível conectar ao banco de dados")
        return
    
    # Arquivos para importar
    arquivos = [
        '/home/ubuntu/upload/TABELADEPREÇOABRIL-2024.xlsx',
        '/home/ubuntu/upload/TABELADEPREÇOABRIL-2024(1).xlsx'
    ]
    
    # DataFrame para consolidar todos os produtos
    df_consolidado = pd.DataFrame()
    
    # Importar cada arquivo
    for arquivo in arquivos:
        df_arquivo = importar_arquivo_excel(arquivo)
        if not df_arquivo.empty:
            df_consolidado = pd.concat([df_consolidado, df_arquivo], ignore_index=True)
    
    if df_consolidado.empty:
        print("Nenhum produto válido encontrado nos arquivos")
        conn.close()
        return
    
    # Remover duplicatas finais
    df_consolidado = df_consolidado.drop_duplicates(subset=['CODIGO'], keep='first')
    
    print(f"\nTotal de produtos únicos para importar: {len(df_consolidado)}")
    print("\nExemplos de produtos:")
    print(df_consolidado.head().to_string(index=False))
    
    # Confirmar importação
    resposta = input("\nDeseja prosseguir com a importação? (s/n): ")
    if resposta.lower() != 's':
        print("Importação cancelada")
        conn.close()
        return
    
    # Inserir produtos no banco
    inserir_produtos_banco(df_consolidado, conn)
    
    # Fechar conexão
    conn.close()
    print("\nImportação concluída!")

if __name__ == "__main__":
    main()

