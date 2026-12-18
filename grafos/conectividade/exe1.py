import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

lugar = "Tupã, São Paulo, Brasil"

G_drive = ox.graph_from_place(lugar, network_type="drive")
G_walk = ox.graph_from_place(lugar, network_type="walk")


def processar_grafo(G_osm):
    G_undirected = ox.convert.to_undirected(G_osm)
    G = nx.Graph(G_undirected)
    G.remove_edges_from(nx.selfloop_edges(G))
    return G


G = processar_grafo(G_drive)
H = processar_grafo(G_walk)

def métricas(G):
    N = G.number_of_nodes()
    E = G.number_of_edges()
    grau_medio = 2 * E / N if N > 0 else 0

    graus = np.array([grau for vertice, grau in G.degree()])
    valores_k, contagens = np.unique(graus, return_counts=True)
    P_k = contagens / contagens.sum()

    m1 = np.mean(graus)
    m2 = np.mean(graus**2)
    m3 = np.mean(graus**3)

    tabela_dist = pd.DataFrame({"grau (k)": valores_k, "n_k (contagem)": contagens, "P(k)": P_k})


    '''
    plt.figure(figsize=(8, 5))
    plt.bar(valores_k, contagens, color="steelblue", edgecolor="black", alpha=0.85)
    plt.xlabel("Grau (k)")
    plt.ylabel("Número de nós (n_k)")
    plt.title("Grau (contagem)")
    plt.show()
    '''
    var_k = np.var(graus)
    std_k = np.std(graus)
    cv_k = std_k / grau_medio

    H = -np.sum(P_k * np.log2(P_k))

    n_valores_possiveis = graus.max() - graus.min() + 1
    H_max = np.log2(n_valores_possiveis)
    H_norm = H / H_max

    k_max = graus.max()
    k_min = graus.min()

    nos_k_max = [n for n, k in G.degree() if k == k_max]
    nos_k_min = [n for n, k in G.degree() if k == k_min]


    xs_max = [G.nodes[n]['x'] for n in nos_k_max]
    ys_max = [G.nodes[n]['y'] for n in nos_k_max]
    xs_min = [G.nodes[n]['x'] for n in nos_k_min[:200]]  # limita p/ não poluir o plot
    ys_min = [G.nodes[n]['y'] for n in nos_k_min[:200]]
    
    '''
    ax.scatter(xs_max, ys_max, c="red", s=25, label=f"grau máximo (k={k_max})", zorder=5)
    ax.scatter(xs_min, ys_min, c="dodgerblue", s=6, alpha=0.6, label=f"grau mínimo (k={k_min})", zorder=4)
    ax.legend(loc="upper right")
    ax.set_title("Cruzamentos de grau máximo e mínimo")
    plt.show()
    '''
    q1, q2, q3 = np.percentile(graus, [25, 50, 75])
    iqr = q3 - q1

    # limites de outlier (regra de Tukey)
    lim_inf = q1 - 1.5 * iqr
    lim_sup = q3 + 1.5 * iqr
    outliers = graus[(graus < lim_inf) | (graus > lim_sup)]
    '''
    fig, ax = plt.subplots(figsize=(3, 3))
    bp = ax.boxplot(graus, vert=True, patch_artist=True, widths=0.5,
                    boxprops=dict(facecolor="lightsteelblue"),
                    medianprops=dict(color="darkred", linewidth=2),
                    flierprops=dict(marker="o", markerfacecolor="orangered",
                                    markersize=4, alpha=0.5))
    ax.set_ylabel("Grau (k)")
    ax.set_title("Boxplot do grau dos nós")
    ax.set_xticklabels(["Rede viária de São Carlos"])
    plt.show()
    '''
    H = -np.sum(P_k * np.log2(P_k))

    n_valores_possiveis = graus.max() - graus.min() + 1
    H_max = np.log2(n_valores_possiveis)
    H_norm = H / H_max


    knn_dict = nx.average_neighbor_degree(G)
    knn_vals = np.array(list(knn_dict.values()))

    knn_medio_geral = knn_vals.mean()
    df_knn = pd.DataFrame({"grau": graus, "knn": knn_vals})
    knn_por_grau = df_knn.groupby("grau")["knn"].mean()
    '''
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.scatter(knn_por_grau.index, knn_por_grau.values, color="teal", s=40, zorder=3)
    ax.axhline(grau_medio, color="gray", linestyle="--", linewidth=1, label="<k> da rede")
    ax.set_xlabel("Grau (k)")
    ax.set_ylabel(r"$k_{nn}(k)$ médio")
    ax.set_title("Grau médio dos vizinhos em função do grau")
    ax.legend()
    plt.show()
    '''
    assortatividade = nx.degree_assortativity_coefficient(G)
    print(f"Coeficiente de assortatividade de grau (Newman): {assortatividade:.4f}")
    if assortatividade > 0.05:
        print("→ Rede levemente/fortemente assortativa: nós de grau parecido tendem a se conectar.")
    elif assortatividade < -0.05:
        print("→ Rede dissortativa: nós de grau alto tendem a se ligar a nós de grau baixo.")
    else:
        print("→ Correlação de grau próxima de neutra.")

    def indice_h(sequencia_graus):
        graus_ordenados = sorted(sequencia_graus, reverse=True)
        h = 0
        for posicao, k in enumerate(graus_ordenados, start=1):
            if k >= posicao:
                h = posicao
            else:
                break
        return h

    h = indice_h(graus)
    print(f"Índice h da rede: h = {h}")
    print(f"Interpretação: existem pelo menos {h} nós com grau maior ou igual a {h}.")

    graus_ordenados = np.sort(graus)[::-1]
    posicoes = np.arange(1, len(graus_ordenados) + 1)
    '''
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(posicoes, graus_ordenados,'-o', color="steelblue", linewidth=1.5, label="grau ordenado (k)")
    ax.plot(posicoes, posicoes, color="gray", linestyle="--", linewidth=1, label="reta y = posição")
    ax.scatter([h], [h], color="red", zorder=5, s=60, label=f"índice h = {h}")
    ax.set_xlim(0, min(3*h, N))
    ax.set_ylim(0, graus_ordenados[:min(3*h, N)].max() + 2)
    ax.set_xlabel("Posição no ranking (nós ordenados por grau decrescente)", fontsize = 10)
    ax.set_ylabel("Grau (k)", fontsize = 10)
    ax.set_title("Índice h da sequência de graus", fontsize = 10)
    ax.legend(fontsize = 10)
    plt.show()
    '''
    def coeficiente_gini(sequencia):
        x = np.sort(np.array(sequencia, dtype=float))
        n = len(x)
        soma_cumulativa = np.cumsum(x)
        return (n + 1 - 2 * np.sum(soma_cumulativa) / soma_cumulativa[-1]) / n

    gini_k = coeficiente_gini(graus)
    print(f"Coeficiente de Gini dos graus: {gini_k:.4f}")

    graus_ordenados_asc = np.sort(graus)
    soma_cum = np.cumsum(graus_ordenados_asc)
    lorenz = np.insert(soma_cum / soma_cum[-1], 0, 0)
    eixo_populacao = np.linspace(0, 1, len(lorenz))
    '''
    fig, ax = plt.subplots(figsize=(5,4))
    ax.plot(eixo_populacao, lorenz, color="crimson", linewidth=2, label="Curva de Lorenz (graus)")
    ax.plot([0, 1], [0, 1], color="gray", linestyle="--", linewidth=1, label="Igualdade perfeita")
    ax.fill_between(eixo_populacao, lorenz, eixo_populacao, color="crimson", alpha=0.15)
    ax.set_xlabel("Fração acumulada de nós", fontsize = 10)
    ax.set_ylabel("Fração acumulada de grau", fontsize = 10)
    ax.set_title(f"Curva de Lorenz dos graus (Gini = {gini_k:.3f})", fontsize = 10)
    ax.legend(fontsize = 10)
    plt.show()
    '''
    resumo = pd.DataFrame({
        "Medida": [
            "Número de nós (N)", "Número de arestas (E)",
            "Grau médio <k>", "Segundo momento <k^2>", "Terceiro momento <k^3>",
            "Variância do grau", "Desvio padrão do grau", "Coeficiente de variação",
            "Entropia do grau (bits)", "Entropia normalizada",
            "Grau mínimo", "Grau máximo",
            "Q1", "Mediana (Q2)", "Q3", "IQR",
            "Grau médio dos vizinhos <knn>", "Assortatividade de grau",
            "Índice h", "Coeficiente de Gini",
        ],
        "Valor": [
            N, E,
            grau_medio, m2, m3,
            var_k, std_k, cv_k,
            H, H_norm,
            k_min, k_max,
            q1, q2, q3, iqr,
            knn_medio_geral, assortatividade,
            h, gini_k,
        ]
    })
    resumo["Valor"] = resumo["Valor"].round(4)
    return resumo

res_G = métricas(G)
res_H = métricas(H)

df_comparacao = pd.DataFrame({"Drive (G)": res_G, "Walk (H)": res_H})
print(df_comparacao.round(4))