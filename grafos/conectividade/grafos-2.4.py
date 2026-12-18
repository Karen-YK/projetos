import networkx as nx
import numpy as np
from scipy.stats import entropy as entropia_scipy


def distribuicao_graus(G):
    return np.array([grau for _, grau in G.degree()])


def calcular_entropia(G):
    graus = distribuicao_graus(G)
    if len(graus) == 0:
        return 0.0
    historico = np.bincount(graus)
    probabilidade = historico[historico > 0] / np.sum(historico)
    return entropia_scipy(probabilidade, base=np.e)


def coeficiente_de_variacao(G):
    graus = distribuicao_graus(G)
    media = np.mean(graus)
    if media == 0:
        return 0.0
    return np.std(graus) / media


def coeficiente_gini(G):
    graus = distribuicao_graus(G)
    graus_ordenados = np.sort(graus)
    n = len(graus_ordenados)
    if n == 0:
        return 0.0
    soma_cumulativa = np.cumsum(graus_ordenados)
    numerador = np.sum(
        (2 * np.arange(1, n + 1) - n - 1) * graus_ordenados
    )
    denominador = n * np.sum(graus_ordenados)
    return numerador / denominador if denominador != 0 else 0.0


# Carregamento e modelos de grafos
G_viaria = nx.read_edgelist("road_network.edges")
n = G_viaria.number_of_nodes()
m = G_viaria.number_of_edges()

G_er = nx.gnm_random_graph(n, m, seed=42)

m_aproximado = int(m / n)
for m_ba in range(max(1, m_aproximado - 5), m_aproximado + 6):
    arestas_ba = m_ba * (n - m_ba) + m_ba * (m_ba - 1) // 2
    if arestas_ba >= m:
        break
else:
    m_ba = max(1, m_aproximado)

G_ba = nx.barabasi_albert_graph(n, m_ba, seed=42)

# Exibição dos resultados
print("Entropia:")
print("Rede viária:", calcular_entropia(G_viaria))
print("Erdős–Rényi:", calcular_entropia(G_er))
print("Livre de escala:", calcular_entropia(G_ba))

print("\nCoeficiente de Variação:")
print("Rede viária:", coeficiente_de_variacao(G_viaria))
print("Erdős–Rényi:", coeficiente_de_variacao(G_er))
print("Livre de escala:", coeficiente_de_variacao(G_ba))

print("\nCoeficiente de Gini:")
print("Rede viária:", coeficiente_gini(G_viaria))
print("Erdős–Rényi:", coeficiente_gini(G_er))
print("Livre de escala:", coeficiente_gini(G_ba))