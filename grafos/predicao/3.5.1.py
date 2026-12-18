import pandas as pd
import numpy as np
import osmnx as ox
import networkx as nx
import random

df = pd.read_csv("edges.csv", usecols=[0, 1])
df.columns = ["source", "target"]
G = nx.Graph()

for u,v in df.values:
    G.add_edge(u,v)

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


#Rankendo
medidas = [ df_cn, df_aa, df_jaccard, df_ra, df_pa]
def posicao_rank(df, u, v):
    mask = ((df['pair'].apply(lambda x: x[0]) == u) & (df['pair'].apply(lambda x: x[1]) == v)) | ((df['pair'].apply(lambda x: x[0]) == v) & (df['pair'].apply(lambda x: x[1]) == u))
    posicao = df.index[mask][0] + 1 #retorna posicao (comeca do 1)
    return posicao, len(df)

rank={}
for metodo in medidas:
    for u, v in removidos:
        posicao, total = posicao_rank(metodo, u, v)
        rank[(u,v)] = {}
        rank[(u,v)]["metodo"] = metodo
        rank[(u,v)]["posicao"] = posicao

df_final = pd.DataFrame(list(rank.items()), columns=['pair removido', 'metodo', 'posicao'])
print(df_final.head(10))
        