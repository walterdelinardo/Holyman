import pandas as pd

excel_file = '/home/ubuntu/upload/TABELADEPREÇOABRIL-2024(1).xlsx'
df = pd.read_excel(excel_file, header=2)
df.columns = ['CODIGO', 'APLICACAO', 'PRECO']
df = df.dropna(subset=["CODIGO"])
df = df[pd.to_numeric(df["CODIGO"], errors='coerce').notna()]
print(df.head().to_markdown(index=False))

