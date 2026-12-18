class Node:
    def __init__(self, key):
        self.key = key
        self.freq = 1
        self.left = None
        self.right = None

class BST:
    def __init__(self):
        self.root = None

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
        else:
            self._insert_recursive(self.root, key)

    def _insert_recursive(self, node, key):
        if key == node.key:
            node.freq += 1
        elif key < node.key:
            if node.left is None:
                node.left = Node(key)
            else:
                self._insert_recursive(node.left, key)
        else:
            if node.right is None:
                node.right = Node(key)
            else:
                self._insert_recursive(node.right, key)

    def inorder(self):
        self._inorder_recursive(self.root)

    def _inorder_recursive(self, node):
        if node:
            self._inorder_recursive(node.left)
            print(f"{node.key} - {node.freq}")
            self._inorder_recursive(node.right)

dados = list(map(int, input().split()))
arvore = BST()
for valor in dados:
    arvore.insert(valor)
arvore.inorder()