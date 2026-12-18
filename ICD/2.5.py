import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import pandas as pd
import requests
from bs4 import BeautifulSoup
import io

url = "https://www.worldometers.info/world-population/population-by-country/"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.content, "html.parser")
table = soup.find('table')
# Convert the table to a Pandas DataFrame
dados = pd.read_html(io.StringIO(str(table)))[0]
# Print the DataFrame

dados=dados.iloc[:, 2:]
dados = dados.dropna()

for coluna in dados.columns:
    # 1. Converte a coluna para string para garantir a substituição dos caracteres
    serie_texto = dados[coluna].astype(str)

    # 2. Remove vírgulas, sinais de porcentagem, espaços e traços especiais/símbolos
    serie_limpa = (
        serie_texto.str.replace("–", "-", regex=False)  # Unicodes en-dash
        .str.replace("−", "-", regex=False)  # Unicodes em-dash
        .str.replace(",", "", regex=False)
        .str.replace("%", "", regex=False)
        .str.strip()
    )

    # 3. Tenta converter para número
    # O errors='ignore' evita apagar colunas de texto puro (como nome de países, se houver)
    try:
        dados[coluna] = pd.to_numeric(serie_limpa, errors="coerce")
    except Exception:
        pass
#print(dados.head(10))


matriz_correlacao = dados.corr()
print(matriz_correlacao)

menor = 1
for coluna in matriz_correlacao.columns:
    for linha in matriz_correlacao.index:
        if linha != coluna:  # Evita comparar a diagonal principal
            valor = abs(matriz_correlacao.loc[linha, coluna])
            if valor < menor:
                menor = valor
                par_menor_correlacao = (linha, coluna)

print(f"O par de colunas com a menor correlação é {par_menor_correlacao} com valor de {menor:.2f}")

plt.figure(figsize=(16, 14))
sns.heatmap(matriz_correlacao, annot=True, cmap='coolwarm', fmt=".2f")
plt.title("Matriz de correlação")
plt.show()

