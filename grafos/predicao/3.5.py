import pandas as pd
import numpy as np
import networkx as nx
import random

random.seed(42)
'''
df = pd.read_csv("edges.csv", usecols=[0, 1])
df.columns = ["source", "target"]
G = nx.Graph()

for u,v in df.values:
    G.add_edge(u,v)
'''

G_karate = nx.karate_club_graph()
G = G_karate.copy()

G_red= G.copy()

removidos = []
num_remover = int(G.number_of_edges() * 0.1)
removidos = random.sample(list(G.edges()), num_remover)


for aresta in removidos:
    G_red.remove_edge(*aresta)

pares_nao_conectados = list(nx.non_edges(G_red))

CN_dict = {}
for u, v in pares_nao_conectados:
    CN = nx.common_neighbors(G_red, u, v)
    CN_dict[(u, v)] = len(list(CN))

aa_dict = {(u, v): coef for u, v, coef in nx.adamic_adar_index(G_red, pares_nao_conectados)}
jaccard_dict = {(u, v): coef for u, v, coef in nx.jaccard_coefficient(G_red, pares_nao_conectados)}
ra_dict = {(u, v): coef for u, v, coef in nx.resource_allocation_index(G_red, pares_nao_conectados)}
pa_dict = {(u, v): coef for u, v, coef in nx.preferential_attachment(G_red, pares_nao_conectados)}


df_cn = pd.DataFrame(list(CN_dict.items()), columns=['pair', 'common_neighbors'])
df_cn = df_cn.sort_values("common_neighbors",ascending=False).reset_index(drop=True)

df_aa = pd.DataFrame(list(aa_dict.items()), columns=['pair', 'adamic_adar'])
df_aa = df_aa.sort_values("adamic_adar",ascending=False).reset_index(drop=True)

df_jaccard = pd.DataFrame(list(jaccard_dict.items()), columns=['pair', 'jaccard'])
df_jaccard = df_jaccard.sort_values("jaccard",ascending=False).reset_index(drop=True)

df_ra = pd.DataFrame(list(ra_dict.items()), columns=['pair', 'resource_allocation'])
df_ra = df_ra.sort_values("resource_allocation",ascending=False).reset_index(drop=True)

df_pa = pd.DataFrame(list(pa_dict.items()), columns=['pair', 'preferential_attachment'])
df_pa = df_pa.sort_values("preferential_attachment",ascending=False).reset_index(drop=True)


removidos_set = set(removidos) | set((v, u) for u, v in removidos)

medidas = {
    "common_neighbors": df_cn,
    "adamic_adar": df_aa,
    "jaccard": df_jaccard,
    "resource_allocation": df_ra,
    "preferential_attachment": df_pa,
}

resultados = []
for nome_metodo, df_metodo in medidas.items():
    top_k = df_metodo.head(num_remover)  # as num_remover arestas de maior coeficiente = predição
    preditos_set = set(top_k['pair'])

    verdadeiros_positivos = len(preditos_set & removidos_set)
    falsos_positivos = num_remover - verdadeiros_positivos

    pct_vp = verdadeiros_positivos / num_remover * 100
    pct_fp = falsos_positivos / num_remover * 100

    resultados.append({
        "metodo": nome_metodo,
        "verdadeiros_positivos": verdadeiros_positivos,
        "falsos_positivos": falsos_positivos,
        "pct_verdadeiros_positivos": pct_vp,
        "pct_falsos_positivos": pct_fp,
    })

df_final = pd.DataFrame(resultados)
print(df_final)