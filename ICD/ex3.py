import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

dados = pd.read_csv("iris.csv", na_values="?")
dados = dados.dropna().drop_duplicates()
cols_numericas = ["sepal_length", "sepal_width", "petal_length", "petal_width"]

for coluna in dados.columns:
    Q1 = dados[coluna].quantile(0.25)
    Q2 = dados[coluna].quantile(0.50)
    Q3 = dados[coluna].quantile(0.75)

    IQR = Q3 - Q1
    limite_inferior = Q1 - 1.5 * IQR
    limite_superior = Q3 + 1.5 * IQR

    outliers = dados[
        (dados[coluna] < limite_inferior) |
        (dados[coluna] > limite_superior)
    ]





plt.figure(figsize=(10, 6))
sns.boxplot(data=dados[cols_numericas])

plt.title("Boxplot de todas as variáveis do Iris")
plt.ylabel("Valores (cm)")
plt.xlabel("Atributos")
plt.show()



