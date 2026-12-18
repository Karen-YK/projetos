import heapq

def main():
    m = int(input())
    valores = list(map(float, input().split()))
    
    heap = []
    for v in valores:
        abs_v = abs(v)
        if len(heap) < m:
            heapq.heappush(heap, (abs_v, v))
        elif abs_v > heap[0][0]:
            heapq.heapreplace(heap, (abs_v, v))
    
    maiores = sorted(heap, key=lambda x: x[0], reverse=True)
    resultado = [f"{v[1]:.2f}" for v in maiores]
    print(" ".join(resultado))

if __name__ == "__main__":
    main()