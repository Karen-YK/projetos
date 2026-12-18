import pandas as pd

dados = pd.read_csv("iris-with-errors.csv", na_values="?")
dados = dados.iloc[:, :-1]
dados = dados.drop_duplicates()
medias = dados.mean()
print(medias)

for i in range(dados.shape[1]):
    for j in range(dados.shape[0]):
        if pd.isna(dados.iloc[j, i]):
            dados.iloc[j, i] = medias.iloc[i]

medianas = dados.median(numeric_only=True)
print(medianas)