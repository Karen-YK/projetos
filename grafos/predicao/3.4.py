import pandas as pd
import numpy as np
import osmnx as ox
import networkx as nx
import random

G_karate = nx.karate_club_graph()
G_karate = G_karate.copy()

#G_karate.remove_edge(32,33)

aresta_random = random.choice(list(G_karate.edges()))
G_karate.remove_edge(*aresta_random)

print(aresta_random)



pares_nao_conectados = list(nx.non_edges(G_karate))

CN_dict = {}

for u, v in pares_nao_conectados:
    CN = nx.common_neighbors(G_karate, u, v)
    CN_dict[(u, v)] = len(list(CN))


aa_dict = {
    (u, v): coef
    for u, v, coef in nx.adamic_adar_index(G_karate, pares_nao_conectados)
}

jaccard_dict = {
    (u, v): coef
    for u, v, coef in nx.jaccard_coefficient(G_karate, pares_nao_conectados)
}

ra_dict = {
    (u, v): coef
    for u, v, coef in nx.resource_allocation_index(G_karate, pares_nao_conectados)
}

pa_dict = {
    (u, v): coef
    for u, v, coef in nx.preferential_attachment(G_karate, pares_nao_conectados)
}




df_cn = pd.DataFrame(list(CN_dict.items()), columns=['pair', 'common_neighbors'])
df_cn = df_cn.sort_values(
    "common_neighbors",
    ascending=False
).reset_index(drop=True)

df_aa = pd.DataFrame(list(aa_dict.items()), columns=['pair', 'adamic_adar'])
df_aa = df_aa.sort_values(
    "adamic_adar",
    ascending=False
).reset_index(drop=True)

df_jaccard = pd.DataFrame(list(jaccard_dict.items()), columns=['pair', 'jaccard'])
df_jaccard = df_jaccard.sort_values(
    "jaccard",
    ascending=False
).reset_index(drop=True)

df_ra = pd.DataFrame(list(ra_dict.items()), columns=['pair', 'resource_allocation'])
df_ra = df_ra.sort_values(
    "resource_allocation",
    ascending=False
).reset_index(drop=True)

df_pa = pd.DataFrame(list(pa_dict.items()), columns=['pair', 'preferential_attachment'])
df_pa = df_pa.sort_values(
    "preferential_attachment",
    ascending=False
).reset_index(drop=True)



metodos = [ df_cn, df_aa, df_jaccard, df_ra, df_pa]
final ={}

for df in metodos:
    final[df.columns[1]] = df["pair"].head(10).tolist()

df_final = pd.DataFrame(final)

df_final.index = range(1, 11)

print(df_final)

