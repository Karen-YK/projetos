import pandas as pd

dados = pd.read_csv("iris-with-errors.csv", na_values="?")
dados = dados.dropna()
dados = dados.drop_duplicates()
dados = dados.iloc[:, :-2]

print(dados.shape)