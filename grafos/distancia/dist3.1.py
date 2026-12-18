import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
import scipy
from scipy.sparse.csgraph import shortest_path as sp_shortest_path
from scipy.linalg import eigh
import matplotlib.pyplot as plt
import matplotlib as mpl


#rede
lugar = "Marília, São Paulo, Brasil"
#lugar = "São Carlos, São Paulo, Brasil"
G_osm = ox.graph_from_place(lugar, network_type="drive")
G_full_dir = ox.convert.to_undirected(G_osm)
G_full_raw = nx.Graph(G_full_dir)
G_full_raw.remove_edges_from(nx.selfloop_edges(G_full_raw))
maior_componente = max(nx.connected_components(G_full_raw), key=len)
G_full = G_full_raw.subgraph(maior_componente).copy()
N_full =G_full.number_of_nodes()

#subrede
#endereco_referencia = "Universidade de São Paulo, São Carlos, SP, Brasil"
endereco_referencia = "Shopping Esmeralda, Marília, SP, Brasil"
raio_m = 1000
G_red_osm = ox.graph_from_address(endereco_referencia, dist=raio_m, network_type="drive")
G_red_dir = ox.convert.to_undirected(G_red_osm)
G_red_raw = nx.Graph(G_red_dir)
G_red_raw.remove_edges_from(nx.selfloop_edges(G_red_raw))
maior_componente_red = max(nx.connected_components(G_red_raw), key=len)
G_red = G_red_raw.subgraph(maior_componente_red).copy()
G_red_osm_conectado = G_red_osm.subgraph(maior_componente_red).copy()

n_red = G_red.number_of_nodes()
nos_lista = list(G_red_osm.nodes())
origem, destino = nos_lista[0], nos_lista[len(nos_lista)//2]


rota = nx.shortest_path(G_red_osm, origem, destino, weight="length")
nos_red = list(G_red_osm.nodes())
n = len(nos_red)
A_sparsa = nx.to_scipy_sparse_array(
    G_red_osm,
    nodelist=nos_red,
    weight="length"
)

D = sp_shortest_path(
    A_sparsa,
    method="D",
    directed=False
)


iu = np.triu_indices(n, k=1)
distancias = D[iu]

media_d = distancias.mean()
m2_d = np.mean(distancias**2)
m3_d = np.mean(distancias**3)
var_d = distancias.var()
std_d = distancias.std()
cv_d = std_d / media_d

#H_d
n_bins = 30
contagens_hist, bordas = np.histogram(distancias, bins=n_bins)
p_bins = contagens_hist / contagens_hist.sum()
p_bins_nz = p_bins[p_bins > 0]
H_d = -np.sum(p_bins_nz * np.log2(p_bins_nz))


#l_medio
LIMITE_EXATO = 5000 
if N_full <= LIMITE_EXATO:
    l_medio = nx.average_shortest_path_length(G_full)
    metodo = "exato (todos os pares)"
else:
    amostra = np.random.choice(list(G_full.nodes()), size=300, replace=False)
    somas, contagens_pares = 0, 0
    for no in amostra:
        comprimentos = nx.single_source_shortest_path_length(G_full, no)
        somas += sum(comprimentos.values())
        contagens_pares += len(comprimentos) - 1  # exclui o próprio nó
    l_medio = somas / contagens_pares

#raio,diametro,eficiencia
excentricidades_red = {nos_red[i]: D[i].max() for i in range(n)}
diametro_red = max(excentricidades_red.values())
raio_red = min(excentricidades_red.values())
if N_full <= LIMITE_EXATO:
    diametro_full = nx.diameter(G_full)
    raio_full = nx.radius(G_full)
else:
    diametro_full = nx.approximation.diameter(G_full, seed=42)  # heurística 2-sweep (limite inferior)
    raio_full = None

eficiencia_global_full = nx.global_efficiency(G_full)
eficiencia_global_red = nx.global_efficiency(G_red)
eficiencia_local_red = nx.local_efficiency(G_red)

L_red = (
    nx.laplacian_matrix(G_red, nodelist=nos_red)
    .toarray()
    .astype(float)
)
autovalores, autovetores = eigh(L_red)
lambdas = autovalores[1:]
U = autovetores[:, 1:]


def distancia_espectral(U, pesos):
    Up = U * np.sqrt(pesos)           
    G_gram = Up @ Up.T             
    normas2 = np.diag(G_gram) 
    D2 = normas2[:, None] + normas2[None, :] - 2 * G_gram 
    D2 = np.clip(D2, 0, None)
    return np.sqrt(D2)

D_spectral = distancia_espectral(U, np.ones_like(lambdas))
D_resistencia = distancia_espectral(U, 1.0 / lambdas) ** 2
resistencias = D_resistencia[iu]
m_red = G_red.number_of_edges()
D_commute = 2 * m_red * D_resistencia
commute_vals = D_commute[iu]
closeness_full = nx.closeness_centrality(G_full, distance="length")

if N_full <= 6000:
    betweenness_full = nx.betweenness_centrality(G_full, weight="length", seed=42)
else:
    k_amostra = 500
    betweenness_full = nx.betweenness_centrality(G_full, k=k_amostra, weight="length", seed=42)

lats = np.array([G_red.nodes[n_]['y'] for n_ in nos_red])
lons = np.array([G_red.nodes[n_]['x'] for n_ in nos_red])
lat1 = lats[iu[0]]; lon1 = lons[iu[0]]
lat2 = lats[iu[1]]; lon2 = lons[iu[1]]
dist_linha_reta = ox.distance.great_circle(lat1, lon1, lat2, lon2)
mascara_valida = dist_linha_reta > 10
circuidade = distancias[mascara_valida] / dist_linha_reta[mascara_valida]
harmonic_red = nx.harmonic_centrality(G_red, distance="length")
harmonic_vals = np.array(list(harmonic_red.values()))
harmonic_norm = harmonic_vals / (n - 1)

resumo = pd.DataFrame({
    "Medida": [
        "N (rede completa)", "N (sub-rede reduzida)",
        "Distância geodésica média <d> (m, sub-rede)",
        "2º momento <d^2>", "3º momento <d^3>", "Variância das distâncias",
        "Coeficiente de variação das distâncias", "Entropia das distâncias (bits)",
        "Comprimento médio de caminhos <l> (rede completa, topológico)",
        "Diâmetro (rede completa, topológico)",
        "Diâmetro (sub-rede, metros)", "Raio (sub-rede, metros)",
        "Eficiência global (rede completa)", "Eficiência global (sub-rede)",
        "Eficiência local (sub-rede)",
        "Distância espectral média", "Resistance distance média",
        "Commute distance média",
        "Closeness média (rede completa)", "Betweenness média (rede completa)",
        "Circuidade média (sub-rede)", "Centralidade harmônica média (normalizada)",
    ],
    "Valor": [
        N_full, n_red,
        media_d, m2_d, m3_d, var_d,
        cv_d, H_d,
        l_medio,
        diametro_full,
        diametro_red, raio_red,
        eficiencia_global_full, eficiencia_global_red,
        eficiencia_local_red,
        D_spectral[iu].mean(), resistencias.mean(),
        commute_vals.mean(),
        np.mean(list(closeness_full.values())), np.mean(list(betweenness_full.values())),
        circuidade.mean(), harmonic_norm.mean(),
    ]
})
resumo["Valor"] = resumo["Valor"].round(5)
print(resumo)