class Node:
    def __init__(self, nusp, nota):
        self.nusp = nusp
        self.nota = nota
        self.left = None
        self.right = None

class BST:
    def __init__(self):
        self.root = None

    def insert(self, nusp, nota):
        if self.root is None:
            self.root = Node(nusp, nota)
        else:
            self._insert_recursive(self.root, nusp, nota)

    def _insert_recursive(self, node, nusp, nota):
        if nusp < node.nusp:
            if node.left is None:
                node.left = Node(nusp, nota)
            else:
                self._insert_recursive(node.left, nusp, nota)
        elif nusp > node.nusp:
            if node.right is None:
                node.right = Node(nusp, nota)
            else:
                self._insert_recursive(node.right, nusp, nota)

    def inorder(self):
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node, result):
        if node:
            self._inorder_recursive(node.left, result)
            result.append(str(node.nusp))
            self._inorder_recursive(node.right, result)

entrada = input().strip()
arvore = BST()
pares = entrada.split()
for par in pares:
    par = par.strip('()')
    nusp, nota = par.split(',')
    arvore.insert(int(nusp), float(nota))
resultado = arvore.inorder()
print(" ".join(resultado))