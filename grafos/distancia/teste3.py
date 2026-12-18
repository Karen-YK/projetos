import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
import scipy
from scipy.sparse.csgraph import shortest_path as sp_shortest_path
from scipy.linalg import eigh
import matplotlib.pyplot as plt
import matplotlib as mpl


raios_m = [500, 1000, 1500, 2000]
resultados_raio = []


endereco_referencia = "Campus da USP, São Carlos, SP"

for raio in raios_m:
    G_osm_r = ox.graph_from_address(endereco_referencia, dist=raio, network_type="drive")
    G_red = nx.Graph(ox.convert.to_undirected(G_osm_r))
    G_red.remove_edges_from(nx.selfloop_edges(G_red))
    
    if not nx.is_empty(G_red):
        G_red = G_red.subgraph(max(nx.connected_components(G_red), key=len)).copy()
        nos_red = list(G_red.nodes())
        n_red = len(nos_red)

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

        
        if n_r > 2:
            A_r = nx.to_scipy_sparse_array(G_r, nodelist=nos_r, weight="length")
            D_r = sp_shortest_path(A_r, method="D", directed=False)
            
            L_r = nx.laplacian_matrix(G_r, nodelist=nos_r).toarray().astype(float)
            autovalores_r, autovetores_r = eigh(L_r)
            lambdas_r = autovalores_r[1:]
            U_r = autovetores_r[:, 1:]
            
            D_spec_r = distancia_espectral(U_r, np.ones_like(lambdas_r))
            D_resist_r = distancia_espectral(U_r, 1.0 / lambdas_r) ** 2
            
            iu_r = np.triu_indices(n_r, k=1)
            
            resultados_raio.append({
                "Raio (m)": raio,
                "N": n_r,
                "Arestas": G_r.number_of_edges(),
                "Dist. espectral média": D_spec_r[iu_r].mean(),
                "Resistance distance média": D_resist_r[iu_r].mean(),
                "Densidade": 2 * G_r.number_of_edges() / (n_r * (n_r - 1))
            })

df_raios = pd.DataFrame(resultados_raio)

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle("Efeito do raio da sub-rede sobre medidas de distância", fontsize=12, fontweight="bold")

axes[0, 0].plot(df_raios["Raio (m)"], df_raios["Dist. espectral média"], "o-", linewidth=2, markersize=6)
axes[0, 0].set_xlabel("Raio (m)")
axes[0, 0].set_ylabel("Distância espectral média")
axes[0, 0].grid(True, alpha=0.3)

axes[0, 1].plot(df_raios["Raio (m)"], df_raios["Resistance distance média"], "o-", linewidth=2, markersize=6, color="red")
axes[0, 1].set_xlabel("Raio (m)")
axes[0, 1].set_ylabel("Resistance distance média")
axes[0, 1].grid(True, alpha=0.3)

axes[1, 0].plot(df_raios["Raio (m)"], df_raios["N"], "o-", label="Nós", linewidth=2, markersize=6)
ax_ar = axes[1, 0].twinx()
ax_ar.plot(df_raios["Raio (m)"], df_raios["Arestas"], "s--", label="Arestas", color="orange", linewidth=2, markersize=6)
axes[1, 0].set_xlabel("Raio (m)")
axes[1, 0].set_ylabel("Nós")
ax_ar.set_ylabel("Arestas", color="orange")
axes[1, 0].grid(True, alpha=0.3)
axes[1, 0].legend(loc="upper left")
ax_ar.legend(loc="upper right")

axes[1, 1].plot(df_raios["Raio (m)"], df_raios["Densidade"], "o-", linewidth=2, markersize=6, color="green")
axes[1, 1].set_xlabel("Raio (m)")
axes[1, 1].set_ylabel("Densidade do grafo")
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

print(df_raios)