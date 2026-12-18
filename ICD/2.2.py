import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from collections import Counter
from scipy.stats import iqr, pearsonr, spearmanr

url = "https://gist.github.com/aishwarya8615/89d9f36fc014dea62487f7347864d16a"
dados = pd.read_html(url)[0] 

dados = dados[dados["Year"].isin([2010, 2015])]
dados = dados[["Life_expectancy"]]

plt.figure(figsize=(7, 5))
plt.hist(dados, bins=10, density=False, edgecolor="black", alpha=0.7)
plt.xlabel("Expectativa de vida")
plt.ylabel("Frequência")
plt.title("Gráfico de frequência")
plt.show()

print(f"Média: {dados.mean().values[0]:.2f}")
print(f"Variância: {dados.var().values[0]:.2f}")