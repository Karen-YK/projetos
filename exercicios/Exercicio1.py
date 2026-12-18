class Conjunto:
    qtde:int
    elementos:list[int]

    def __init__(self):
        self.qtde = 0
        self.elementos = list()
    
    def insereElemento(self,valor:int):
        for i in range(self.qtde):
            if self.elementos[i] == valor:
                print("Erro! Elemento já está no conjunto!")
                return -1
        self.elementos.append(valor)
        self.qtde += 1
        return 0
    
    def removeElemento(self,valor:int):
        for i in range(self.qtde):
            if self.elementos[i] == valor:
                self.elementos.remove(valor)
                self.qtde -= 1
                return
        print("Erro! Elemento nao encontrado!")
        return -1
    
    def buscaElemento(self,valor:int):
        for i in range(self.qtde):
            if self.elementos[i] == valor:
                print("Elemento encontrado!")
                return 0
        print("Elemento não encontrado!")
        return -1


A = Conjunto()
A.insereElemento(1)
A.insereElemento(1)
A.buscaElemento(4)
A.buscaElemento(5)
A.removeElemento(4)
print(A.buscaElemento(4))