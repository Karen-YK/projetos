import pandas as pd
import numpy as np
import osmnx as ox
import networkx as nx

arestas = [ (1,4), (4,6), (2,3), (5,1), (6,3), (2,5), (0,3), (0,5), (4,1), (6,5) ]
G = nx.Graph(arestas)
G = nx.to_undirected(G)

nao_conectados = list(nx.non_edges(G))
#print(nao_conectados)

CN_dict = {}
for u, v in nao_conectados:
    CN = nx.common_neighbors(G, u, v)
    CN_dict[(u, v)] = len(CN)

print(CN_dict)

for i in range(5):
    maior = max(CN_dict, key=CN_dict.get)
    print(maior, CN_dict[maior])
    del CN_dict[maior]