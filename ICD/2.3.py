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

plt.figure(figsize=(10, 6))
for pais in filtro:
    df_temp = dados[dados["Country"] == pais].sort_values("Year")
    plt.plot(
        df_temp["Year"], df_temp["Life_expectancy"], marker="o", label=pais
    )

plt.xlabel("Ano")
plt.ylabel("Expectativa de Vida")
plt.title("Série Temporal da Expectativa de Vida")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.6)
plt.show()

maximo = dados["Life_expectancy"].max()
minimo = dados["Life_expectancy"].min()
print(f"Valor máximo total: {maximo:.2f}")
print(f"Valor mínimo total: {minimo:.2f}")

dados = dados[dados["Year"].isin([2014])]
maximo_filtro = dados["Life_expectancy"].max()
minimo_filtro = dados["Life_expectancy"].min()
print(f"Valor máximo no filtro: {maximo_filtro:.2f}")
print(f"Valor mínimo no filtro: {minimo_filtro:.2f}")

