import osmnx as ox
import numpy as np
import pandas as pd

cidade = "São Paulo, Brazil"
bairro = "Vila Madalena, São Paulo, Brazil"

cidade_grafo = ox.graph_from_place(cidade,network_type="drive")

bairro_grafo = ox.graph_from_address(bairro,dist=1000,network_type="drive")

cidade_grafo = ox.convert.to_undirected(cidade_grafo)
bairro_grafo = ox.convert.to_undirected(bairro_grafo)

graus_cidade = np.array([grau for no, grau in cidade_grafo.degree()])
graus_bairro = np.array([grau for no, grau in bairro_grafo.degree()])

media_cidade = np.mean(graus_cidade)
media_bairro = np.mean(graus_bairro)

desvio_cidade = np.std(graus_cidade)
desvio_bairro = np.std(graus_bairro)

cv_cidade = desvio_cidade / media_cidade
cv_bairro = desvio_bairro / media_bairro

resultado = pd.DataFrame({
    "Medida": [
        "Número de nós",
        "Número de arestas",
        "Grau médio",
        "Desvio padrão",
        "Grau máximo",
        "Coeficiente de variação"
    ],

    "Cidade": [
        cidade_grafo.number_of_nodes(),
        cidade_grafo.number_of_edges(),
        media_cidade,
        desvio_cidade,
        max(graus_cidade),
        cv_cidade
    ],

    "Bairro": [
        bairro_grafo.number_of_nodes(),
        bairro_grafo.number_of_edges(),
        media_bairro,
        desvio_bairro,
        max(graus_bairro),
        cv_bairro
    ]
})

print(resultado.round(2))