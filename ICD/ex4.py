import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

dados = pd.read_csv('Advertising.csv')
dados = dados.iloc[:, 1:]
matriz_correlacao = dados.corr()

print(matriz_correlacao)

plt.figure(figsize=(4, 2))
sns.heatmap(matriz_correlacao, annot=True, cmap='coolwarm', fmt=".2f")
plt.title("Matriz de correlação")
plt.show()