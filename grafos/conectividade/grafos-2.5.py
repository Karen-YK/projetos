import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

lugar= "São Carlos, São Paulo, Brasil"

G_osm = ox.graph_from_place(lugar, network_type= "drive")
G_undirected = ox.convert.to_undirected(G_osm)
G = nx.Graph(G_undirected)
G.remove_edges_from(nx.selfloop_edges(G))
graus = np.array([grau for no, grau in G.degree()])

knn = nx.average_neighbor_degree(G)

knn_valores = np.array([knn[no] for no in G.nodes()])

correlacao = np.corrcoef(graus, knn_valores)[0, 1]

print("Correlação entre grau e knn:", round(correlacao, 4))
print("Assortatividade da rede:", round(nx.degree_assortativity_coefficient(G), 4))

plt.figure(figsize=(6, 5))
plt.scatter(graus, knn_valores, alpha=0.5)

plt.xlabel("Grau do nó")
plt.ylabel("Grau médio dos vizinhos (knn)")
plt.title("Grau x Grau médio dos vizinhos")

plt.show()

print(
    """
    O scatter plot reforça o resultado obtido pelo coeficiente de assortatividade.
    A tendência positiva indica que nós com maior grau tendem a possuir vizinhos também mais conectados.
    Então, isso confirma que a assertividade da rede viária é positiva
    """
)