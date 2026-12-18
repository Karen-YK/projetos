def calcula_soma_distancias(dados):
    n = len(dados)
    soma = 0
    for i in range(n):
        for j in range(n):
            distancia = abs(dados[i] - dados[j])
            soma += distancia
    return soma

dados = list(map(int, input().split()))
resultado = calcula_soma_distancias(dados)
print(resultado)
print("O(n^2)")