import pandas as pd
import numpy as np
import osmnx as ox
import networkx as nx

G = nx.Graph()

arestas = [
    (0, 1), (0, 2), (0, 3), (0, 4), (0, 5),   # 0 é um hub, conectado a vários vértices
    (1, 2), (1, 3),
    (3, 4),
    (5, 6), (5, 7), (5, 8),
    (6, 7),
    (2, 6),
    (4, 8),
    (8, 9),
]

G.add_edges_from(arestas)
pares_nao_conectados = list(nx.non_edges(G))

CN_dict = {}
for u,v in pares_nao_conectados:
    CN = nx.common_neighbors(G, u, v)
    CN_dict[(u, v)] = len(list(CN))

df_cn = pd.DataFrame(list(CN_dict.items()), columns=['pair', 'common_neighbors'])
df_cn = df_cn.sort_values('common_neighbors', ascending=False).reset_index(drop=True)


jaccard_dict = {
    (u, v): coef
    for u, v, coef in nx.jaccard_coefficient(G, pares_nao_conectados)
}

df_jaccard = pd.DataFrame(list(jaccard_dict.items()), columns=['pair', 'jaccard'])
df_jaccard = df_jaccard.sort_values('jaccard', ascending=False).reset_index(drop=True)

print(df_cn.head(10))
print(df_jaccard.head(10))

df_comp_cn_jac = df_cn.merge(df_jaccard, on=['pair'])
df_comp_cn_jac['rank_cn'] = df_comp_cn_jac['common_neighbors'].rank(ascending=False, method='min')
df_comp_cn_jac['rank_jaccard'] = df_comp_cn_jac['jaccard'].rank(ascending=False, method='min')
df_comp_cn_jac['diferenca_rank'] = (df_comp_cn_jac['rank_cn'] - df_comp_cn_jac['rank_jaccard']).abs()

print(df_comp_cn_jac.sort_values('diferenca_rank', ascending=False).head(8))
