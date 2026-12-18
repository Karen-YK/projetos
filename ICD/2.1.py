import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from collections import Counter
from scipy.stats import iqr, pearsonr, spearmanr
from sklearn.datasets import load_iris

url = "https://gist.github.com/aishwarya8615/89d9f36fc014dea62487f7347864d16a"
# Read the table from the URL into a dataframe
dados = pd.read_html(url)[0] 
# Filtra o DataFrame mantendo apenas os anos 2010 e 2015 e analisa apenas a coluna "Status"
dados = dados[dados["Year"].isin([2010, 2015])]
dados = dados[["Status"]]

plt.figure(figsize=(4, 4))
status_counts = dados["Status"].value_counts()
status_counts.plot.pie(autopct="%1.1f%%", startangle=90, ylabel="")
plt.title("Status")
plt.show()
