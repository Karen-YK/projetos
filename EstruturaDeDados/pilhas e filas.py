class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class Queue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, data):
        new_node = Node(data)
        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return data

    def get_sum(self):
        current = self.front
        total = 0
        while current:
            total += current.data
            current = current.next
        return total

k = int(input())
precos = list(map(float, input().split()))

fila = Queue()
for preco in precos:
    if fila.size == k:
        fila.dequeue()
    fila.enqueue(preco)

media = fila.get_sum() / fila.size
if media.is_integer():
    print(f"{media:.1f}")
else:
    print(f"{media:.2f}")