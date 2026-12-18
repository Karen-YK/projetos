import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

lugar= "São Carlos, São Paulo, Brasil"

G_osm = ox.graph_from_place(lugar, network_type= "drive")
G_undirected = ox.convert.to_undirected(G_osm)
G = nx.Graph(G_undirected)
G.remove_edges_from(nx.selfloop_edges(G))

repeticoes = 100
h_resultados = []
max_resultados = []

def indice_h(sequencia_graus):
    graus_ordenados = sorted(sequencia_graus, reverse=True)
    h = 0

    for posicao, k in enumerate(graus_ordenados, start=1):
        if k >= posicao:
            h = posicao
        else:
            break

    return h

for i in range(repeticoes):

    G_temp = G.copy()

    quantidade_remover = int(0.10 * G_temp.number_of_nodes())

    nos_remover = np.random.choice(
        list(G_temp.nodes()),
        quantidade_remover,
        replace=False
    )

    G_temp.remove_nodes_from(nos_remover)

    graus_temp = [grau for no, grau in G_temp.degree()]

    h_temp = indice_h(graus_temp)
    max_temp = max(graus_temp)

    h_resultados.append(h_temp)
    max_resultados.append(max_temp)


print("Índice h:")
print("Média:", np.mean(h_resultados))
print("Desvio padrão:", np.std(h_resultados))

print("\nGrau máximo:")
print("Média:", np.mean(max_resultados))
print("Desvio padrão:", np.std(max_resultados))


plt.figure(figsize=(8, 5))
sns.boxplot(x=h_resultados, y=max_resultados)
plt.xlabel("índice h")
plt.ylabel("grau máximo")
plt.title("Variabilidade após remoção aleatória de 10% dos nós")
plt.show()

print(
    """
    Depois de remover aleatoriamente 10% dos nós e repetir o processo várias vezes, o índice h apresenta menor variabilidade
    do que o grau máximo.
    Portanto, o índice h é uma medida mais estável.
    Isso porque o grau máximo depende exclusivamente do nó mais conectado da rede,
    sendo muito sensível à remoção desse nó.
    Já o índice h considera simultaneamente vários nós com grau elevado,
    sendo menos afetado pela remoção aleatória de uma pequena parcela da rede.
    """
)