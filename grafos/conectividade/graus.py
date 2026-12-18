import pandas as pd
import numpy as np
import osmnx as ox
import networkx as nx

lugar = "São Carlos, São Paulo, Brasil"
G_osm = ox.graph_from_place(lugar, network_type="drive")
G_undirected = ox.convert.to_undirected(G_osm)
G = nx.Graph(G_undirected)   # remove multi-arestas paralelas

# G.degree() retorna pares da forma:
# (nó, grau)
# Exemplo:
# (0, 3)  -> o vértice 0 possui grau 3
# (1, 5)  -> o vértice 1 possui grau 5

# Extraímos apenas o grau de cada nó.
graus = np.array([grau for vertice, grau in G.degree()])

# Mostramos os graus dos primeiros 10 nós.
print("Graus dos primeiros 10 nós:")
print(graus[:10])

# Como existe um valor de grau para cada nó,
# o tamanho desse vetor corresponde ao número de nós da rede.
print(f"\nNúmero total de nós da rede: {len(graus)}")

valores_k, contagens = np.unique(graus, return_counts=True)
P_k = contagens / contagens.sum()

tabela_dist = pd.DataFrame({"grau (k)": valores_k, "n_k (contagem)": contagens, "P(k)": P_k})
print(tabela_dist)