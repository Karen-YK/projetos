class Node:
    def __init__(self, index, value):
        self.index = index
        self.value = value
        self.next = None

class SparseVector:
    def __init__(self):
        self.head = None

    def append(self, index, value):
        new_node = Node(index, value)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node

def parse_vector(input_str):
    vector = SparseVector()
    pairs = input_str.strip().split()
    for pair in pairs:
        pair = pair.strip('()')
        index, value = map(float, pair.split(','))
        vector.append(int(index), value)
    return vector

def dot_product(v1, v2):
    result = 0.0
    current1 = v1.head
    current2 = v2.head
    
    while current1 and current2:
        if current1.index == current2.index:
            result += current1.value * current2.value
            current1 = current1.next
            current2 = current2.next
        elif current1.index < current2.index:
            current1 = current1.next
        else:
            current2 = current2.next
    
    return result

v1_str = input()
v2_str = input()

v1 = parse_vector(v1_str)
v2 = parse_vector(v2_str)

print(f"{dot_product(v1, v2):.1f}")