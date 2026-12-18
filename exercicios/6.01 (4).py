import numpy as np
import sys

dados_brutos = []

while True:
    try:
        linha = input()
    except EOFError:
        break

    if linha == "-1":
        break
  
    partes = linha.split()
    
    nome = partes[0]
    nota1 = partes[1]
    nota2 = partes[2]
    nota3 = partes[3]
    
    dados_brutos.append([nome, nota1, nota2, nota3])

if not dados_brutos:
    sys.exit()

matriz_completa = np.array(dados_brutos)

matriz_notas = matriz_completa[:, 1:].astype(float)

medias = np.mean(matriz_notas, axis=1)

indice_maior_media = np.argmax(medias)

maior_media_valor = medias[indice_maior_media]
aluno_maior_media = matriz_completa[indice_maior_media, 0]
maior_media_formatada = "{:.2f}".format(maior_media_valor)

print("Matriz de notas:")
print("[", end="")
for i, linha in enumerate(matriz_completa):
    print("[", end="")
    for j, valor in enumerate(linha):
        if j == 0:
            print(f"'{valor}'", end=" ")
        else:
            if j < len(linha) - 1:
                print(f"'{valor:.1f}'", end=" ")
            else:
                print(f"'{valor:.1f}'", end="")
    if i < len(matriz_completa) - 1:
        print("]")
        print(" ", end="")
    else:
        print("]", end="")
        
print("]", end="")
  
print()
print()
print("Maior média:", maior_media_formatada, f"({aluno_maior_media})")