import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from collections import Counter
from scipy.stats import iqr, pearsonr, spearmanr

url = "https://gist.github.com/aishwarya8615/89d9f36fc014dea62487f7347864d16a"
dados = pd.read_html(url)[0] 

filtro = ['Ireland', 'Finland',
'Netherlands', 'Zambia', 'Angola']
dados = dados[dados["Country"].isin(filtro)]
dados = dados[["Schooling", "Country"]]

maior = 0
for país in dados["Country"].unique():
    mediana = dados[dados["Country"] == país]["Schooling"].median()
    if mediana > maior:
        maior = mediana
        pais_maior_mediana = país

'''
medianas = df_paises.groupby("Country")["Schooling"].median()
pais_maior_mediana = medianas.idxmax()
maior_valor = medianas.max()

print(f"O país com a maior mediana de anos de escolaridade é {pais_maior_mediana} com {maior}")
#solução mais eficaz
'''

plt.figure(figsize=(8, 5))
sns.boxplot(data=dados, x="Country", y="Schooling")
plt.xlabel("País")
plt.ylabel("Escolaridade")
plt.title("Escolaridade por País")
plt.show()

