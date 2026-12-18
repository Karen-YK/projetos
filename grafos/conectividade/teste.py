
import osmnx as ox
import networkx as nx
import numpy as np
import pandas as pd
import scipy
from scipy.sparse.csgraph import shortest_path as sp_shortest_path
from scipy.linalg import eigh
import matplotlib.pyplot as plt
import matplotlib as mpl

plt.rcParams['figure.figsize'] = (9, 5)
plt.rcParams['font.size'] = 11
mpl.rcParams['axes.grid'] = True
mpl.rcParams['grid.alpha'] = 0.3

ox.settings.log_console = False
ox.settings.use_cache = True

np.random.seed(42)
print("Bibliotecas carregadas. Versão do OSMnx:", ox.__version__)