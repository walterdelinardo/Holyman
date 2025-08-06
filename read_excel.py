import pandas as pd

excel_file = '/home/ubuntu/upload/TABELADEPREÇOABRIL-2024.xlsx'
df = pd.read_excel(excel_file, header=3)
df = df.dropna(subset=["HOLYMAN"])
df = df[pd.to_numeric(df["HOLYMAN"], errors='coerce').notna()]
print(df.head().to_markdown(index=False))

