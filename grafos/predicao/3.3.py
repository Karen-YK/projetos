import pandas as pd
import networkx as nx

G = nx.Graph()

arestas = [
    (0, 1), (0, 2), (0, 3), (0, 4), (0, 5),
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

for u, v in pares_nao_conectados:
    CN = nx.common_neighbors(G, u, v)
    CN_dict[(u, v)] = len(list(CN))


aa_dict = {
    (u, v): coef
    for u, v, coef in nx.adamic_adar_index(G, pares_nao_conectados)
}


aa_diferentes = []

for i in range(len(pares_nao_conectados)):
    for j in range(i + 1, len(pares_nao_conectados)):

        u, v = pares_nao_conectados[i]
        z, w = pares_nao_conectados[j]

        if CN_dict[(u, v)] == CN_dict[(z, w)]:

            aa_uv = aa_dict[(u, v)]
            aa_zw = aa_dict[(z, w)]

            aa_diferentes.append({
                "pair_1": (u, v),
                "pair_2": (z, w),
                "grau_1": (G.degree(u), G.degree(v)),
                "grau_2": (G.degree(z), G.degree(w)),
                "common_neighbors": CN_dict[(u, v)],
                "adamic_adar_pair": (aa_uv, aa_zw),
                "difference": abs(aa_uv - aa_zw)
            })


df_diferentes = pd.DataFrame(
    aa_diferentes,
    columns=[
        "pair_1",
        "pair_2",
        "grau_1",
        "grau_2",
        "common_neighbors",
        "adamic_adar_pair",
        "difference"
    ]
)

df_diferentes = df_diferentes.sort_values(
    "difference",
    ascending=False
).reset_index(drop=True)

print(df_diferentes.head(10))