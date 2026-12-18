import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
import osmnx as ox

lugar = "São Carlos, São Paulo, Brasil"
tipos_rede = ["drive", "bike", "walk"]
resultados = {}

for network_type in tipos_rede:
    try:
        print(f"Baixando e processando rede: {network_type}...")
        G_osm = ox.graph_from_place(lugar, network_type=network_type)
        G_undirected = ox.convert.to_undirected(G_osm)
        G = nx.Graph(G_undirected)
        G.remove_edges_from(nx.selfloop_edges(G))

        N, E = G.number_of_nodes(), G.number_of_edges()
        graus = np.array([grau for _, grau in G.degree()])

        grau_medio = graus.mean()
        std_k = np.std(graus)
        cv_k = std_k / grau_medio if grau_medio > 0 else 0
        k_min, k_max = graus.min(), graus.max()

        valores_k, contagens = np.unique(graus, return_counts=True)
        P_k = contagens / contagens.sum()
        H = -np.sum(P_k * np.log2(P_k))
        H_norm = H / np.log2(len(valores_k)) if len(valores_k) > 1 else 0

        densidade = 2 * E / (N * (N - 1)) if N > 1 else 0
        
        try:
            assortatividade = nx.degree_assortativity_coefficient(G)
        except Exception:
            assortatividade = np.nan

        h = max(
            [
                pos
                for pos, k in enumerate(sorted(graus, reverse=True), start=1)
                if k >= pos
            ]
            + [0]
        )

        x = np.sort(graus.astype(float))
        n = len(x)
        soma_cum = np.cumsum(x)
        gini_k = (n + 1 - 2 * np.sum(soma_cum) / soma_cum[-1]) / n

        resultados[network_type] = {
            "N": N,
            "E": E,
            "Densidade": densidade,
            "<k>": grau_medio,
            "σ_k": std_k,
            "CV": cv_k,
            "k_min": k_min,
            "k_max": k_max,
            "H": H,
            "H_norm": H_norm,
            "Assortatividade": assortatividade,
            "h-index": h,
            "Gini": gini_k,
        }
        print(f"✓ {network_type}: N={N}, <k>={grau_medio:.4f}")
    except Exception as e:
        print(f"✗ Erro em {network_type}: {e}")

df = pd.DataFrame(resultados).T.round(4)
print(df.round(4))

print(
    """
    As medidas mudam significativamente, já que o trajeto de carros é limitado em comparação com trajetos de bikes e caminhadas,
    porque conseguimos um trajeto além das ruas e sem regras de trânsito.
    As redes de bike ou de walk incorporam calçadas, alamedas e caminhos bidirecionais, aumentando tanto o número de nós/arestas 
    quanto o grau médio da rede devido à maior liberdade de navegação no espaço urbano.
    """
)