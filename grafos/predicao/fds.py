import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt


# 1. Lê o arquivo pegando APENAS as duas primeiras colunas (índices 0 e 1)
df = pd.read_csv("edges.csv", usecols=[0, 1])
df.columns = ["source", "target"]
G = nx.Graph()


for u,v in df.values:
    G.add_edge(u,v)

print(df.head())

'''
df_cn = pd.DataFrame(list(CN_dict.items()), columns=['pair', 'common_neighbors'])
df_cn = df_cn.sort_values("common_neighbors",ascending=False).reset_index(drop=True)

df_aa = pd.DataFrame(list(aa_dict.items()), columns=['pair', 'adamic_adar'])
df_aa = df_aa.sort_values("adamic_adar",ascending=False).reset_index(drop=True)

df_jaccard = pd.DataFrame(list(jaccard_dict.items()), columns=['pair', 'jaccard'])
df_jaccard = df_jaccard.sort_values("jaccard",ascending=False).reset_index(drop=True)

df_ra = pd.DataFrame(list(ra_dict.items()), columns=['pair', 'resource_allocation'])
df_ra = df_ra.sort_values("resource_allocation",ascending=False).reset_index(drop=True)

df_pa = pd.DataFrame(list(pa_dict.items()), columns=['pair', 'preferential_attachment'])
df_pa = df_pa.sort_values("preferential_attachment",ascending=False).reset_index(drop=True)

df_sa = pd.DataFrame(list(salton_dict.items()), columns=['pair', 'salton'])
df_sa = df_aa.sort_values("salton index",ascending=False).reset_index(drop=True)

df_so = pd.DataFrame(list(sorensen_index_dict.items()), columns=['pair', 'sorensen'])
df_so = df_aa.sort_values("sorensen index",ascending=False).reset_index(drop=True)

df_hpi = pd.DataFrame(list(hpi_dict.items()), columns=['pair', 'hpi'])
df_hpi = df_aa.sort_values("hpi index",ascending=False).reset_index(drop=True)

df_so = pd.DataFrame(list(llhn_dict.items()), columns=['pair', 'llhd'])
df_so = df_aa.sort_values("llhd",ascending=False).reset_index(drop=True)
'''