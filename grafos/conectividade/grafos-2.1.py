import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

lugares = ["Tupã, São Paulo, Brasil", "São Carlos, São Paulo, Brasil"]

resultados = []

def indice_h(sequencia_graus):
    graus_ordenados = sorted(sequencia_graus, reverse=True)
    h = 0

    for posicao, k in enumerate(graus_ordenados, start=1):
        if k >= posicao:
            h = posicao
        else:
            break

    return h


def coeficiente_gini(sequencia):
    x = np.sort(np.array(sequencia, dtype=float))
    n = len(x)
    soma_cumulativa = np.cumsum(x)

    return (n + 1 - 2 * np.sum(soma_cumulativa) /
            soma_cumulativa[-1]) / n
            

for lugar in lugares:

    G_osm = ox.graph_from_place(lugar, network_type="drive")
    G_undirected = ox.convert.to_undirected(G_osm)
    G = nx.Graph(G_undirected)
    G.remove_edges_from(nx.selfloop_edges(G))

    N = G.number_of_nodes()
    E = G.number_of_edges()

    graus = np.array([grau for vertice, grau in G.degree()])

    grau_medio = 2 * E / N if N > 0 else 0

    m2 = np.mean(graus**2)
    m3 = np.mean(graus**3)

    var_k = np.var(graus)
    std_k = np.std(graus)
    cv_k = std_k / grau_medio

    valores_k, contagens = np.unique(graus, return_counts=True)
    P_k = contagens / contagens.sum()

    H = -np.sum(P_k * np.log2(P_k))

    n_valores_possiveis = graus.max() - graus.min() + 1
    H_max = np.log2(n_valores_possiveis)
    H_norm = H / H_max

    q1, q2, q3 = np.percentile(graus, [25, 50, 75])
    iqr = q3 - q1

    knn_dict = nx.average_neighbor_degree(G)
    knn_vals = np.array(list(knn_dict.values()))
    knn_medio_geral = knn_vals.mean()

    assortatividade = nx.degree_assortativity_coefficient(G)

    h = indice_h(graus)
    gini_k = coeficiente_gini(graus)

    resultados.append({
        "Lugar": lugar,
        "Nós": N,
        "Arestas": E,
        "Grau médio": grau_medio,
        "Segundo momento": m2,
        "Terceiro momento": m3,
        "Variância": var_k,
        "Desvio padrão": std_k,
        "CV": cv_k,
        "Entropia": H,
        "Entropia normalizada": H_norm,
        "Grau mínimo": graus.min(),
        "Grau máximo": graus.max(),
        "Q1": q1,
        "Mediana": q2,
        "Q3": q3,
        "IQR": iqr,
        "Grau médio dos vizinhos": knn_medio_geral,
        "Assortatividade": assortatividade,
        "Índice h": h,
        "Gini": gini_k
    })

comparacao = pd.DataFrame(resultados)

print(comparacao.T)

print(
    """
Comparando as métricas entre os lugares percebemos que São Carlos possui um número maior de nós e arestas, indicando uma rede mais complexa.
Além disso, o grau médio em São Carlos é maior, sugerindo que os nós estão mais conectados em média.
A entropia normalizada também é maior em São Carlos, indicando uma distribuição de graus mais uniforme.
O índice h e o coeficiente de Gini também são maiores em São Carlos, sugerindo uma maior desigualdade na distribuição dos graus dos nós.
Em resumo, São Carlos apresenta uma rede mais complexa e desigual em termos de conectividade em comparação com Tupã.
Mesmo com São Carlos tendo 3x o tamanho da rede de Tupã, o grau médio das duas redes permanece muito próximo, indicando que o aumento do tamanho da rede não é acompanhado por um aumento proporcional no número médio de conexões por nó.
"""
)


