def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

erros = list(map(float, input().split()))
erros_ordenados = selection_sort(erros)
resultado = [f"{e:.2f}" for e in erros_ordenados]
print(" ".join(resultado))