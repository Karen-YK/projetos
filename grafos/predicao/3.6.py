import pandas as pd
import numpy as np
import networkx as nx
import random

random.seed(42)

G = nx.karate_club_graph()
G_red = G.copy()

num_remover = int(G.number_of_edges() * 0.1)
removidos = random.sample(list(G.edges()), num_remover)

for aresta in removidos:
    G_red.remove_edge(*aresta)

pares_nao_conectados = list(nx.non_edges(G_red))


def salton_index(G, u, v):
    vizinhos_u = set(G.neighbors(u))
    vizinhos_v = set(G.neighbors(v))
    inter = len(vizinhos_u & vizinhos_v)
    ku, kv = G.degree(u), G.degree(v)

    if ku == 0 or kv == 0:
        return 0.0

    return inter / np.sqrt(ku * kv)


def sorensen_index(G, u, v):
    vizinhos_u = set(G.neighbors(u))
    vizinhos_v = set(G.neighbors(v))
    inter = len(vizinhos_u & vizinhos_v)
    ku, kv = G.degree(u), G.degree(v)

    if ku + kv == 0:
        return 0.0

    return 2 * inter / (ku + kv)


def hub_promoted_index(G, u, v):
    vizinhos_u = set(G.neighbors(u))
    vizinhos_v = set(G.neighbors(v))
    inter = len(vizinhos_u & vizinhos_v)
    ku, kv = G.degree(u), G.degree(v)

    if min(ku, kv) == 0:
        return 0.0

    return inter / min(ku, kv)


def llhn_index(G, u, v):
    vizinhos_u = set(G.neighbors(u))
    vizinhos_v = set(G.neighbors(v))
    inter = len(vizinhos_u & vizinhos_v)
    ku, kv = G.degree(u), G.degree(v)

    if ku == 0 or kv == 0:
        return 0.0

    return inter / (ku * kv)


metodos = {
    'common_neighbors': {
        (u, v): len(list(nx.common_neighbors(G_red, u, v)))
        for u, v in pares_nao_conectados
    },

    'adamic_adar': {
        (u, v): coef
        for u, v, coef in nx.adamic_adar_index(G_red, pares_nao_conectados)
    },

    'jaccard': {
        (u, v): coef
        for u, v, coef in nx.jaccard_coefficient(G_red, pares_nao_conectados)
    },

    'resource_allocation': {
        (u, v): coef
        for u, v, coef in nx.resource_allocation_index(G_red, pares_nao_conectados)
    },

    'preferential_attachment': {
        (u, v): coef
        for u, v, coef in nx.preferential_attachment(G_red, pares_nao_conectados)
    },

    'salton': {
        (u, v): salton_index(G_red, u, v)
        for u, v in pares_nao_conectados
    },

    'sorensen': {
        (u, v): sorensen_index(G_red, u, v)
        for u, v in pares_nao_conectados
    },

    'hpi': {
        (u, v): hub_promoted_index(G_red, u, v)
        for u, v in pares_nao_conectados
    },

    'llhn': {
        (u, v): llhn_index(G_red, u, v)
        for u, v in pares_nao_conectados
    }
}


removidos_set = set(removidos) | {(v, u) for u, v in removidos}


resultados = []

for nome_metodo, valores in metodos.items():

    df_metodo = pd.DataFrame(
        list(valores.items()),
        columns=['pair', nome_metodo]
    ).sort_values(
        nome_metodo,
        ascending=False
    ).reset_index(drop=True)

    top_k = df_metodo.head(num_remover)
    preditos_set = set(top_k['pair'])

    verdadeiros_positivos = len(preditos_set & removidos_set)
    falsos_positivos = num_remover - verdadeiros_positivos

    resultados.append({
        'metodo': nome_metodo,
        'verdadeiros_positivos': verdadeiros_positivos,
        'falsos_positivos': falsos_positivos,
        'eficiencia': verdadeiros_positivos / num_remover * 100
    })


df_final = pd.DataFrame(resultados)
print(df_final)