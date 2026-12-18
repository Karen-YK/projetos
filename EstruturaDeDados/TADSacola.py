class Elemento:
    valor: str
    qtde: int
    # Construtor da classe elemento
    def __init__(self,valor:str):
        self.valor = valor
        self.qtde = 1
    # Operador de incremento
    def incremento(self):
        self.qtde += 1
    # Operador de decremento
    def decremento(self):
        if self.qtde == 0:
            print("Erro! Quantidade igual a zero!")
            return -1
        self.qtde -= 1
        return 0
    # Verificação se é igual
    def verIgualdade(self, valor:str):
        return valor == self.valor
    # Retorna quantidade
    def quantidade(self):
        return self.qtde
    def retornaValor(self):
        return self.valor

class Sacola:
    used: int
    elems:list[Elemento]
    maxElem:int
    def __init__(self,size:int):
        self.maxElem = size
        self.elems = list()
        self.used = 0
    
    def insereElemento(self,novoElem:str):
        for i in range(self.used):
            if self.elems[i].verIgualdade(novoElem):
                # Encontrou o objeto na lista 
                self.elems[i].incremento()
                return
        if self.used < self.maxElem:
            #Insere um novo tipo de elemento
            self.elems.append(Elemento(novoElem))
            self.used += 1
        else:
            print("Erro! Sacola cheia!")

    def RemoveItem(self,elemRemover:str):
        for i in range(self.used):
            if self.elems[i].verIgualdade(elemRemover):
                #Elemento a remover encontrado
                return self.elems[i].decremento()
        print("Erro! O Elemento não foi encontrado!")
        return -2
    
    def QuantidadedoObjeto(self,elemBusca:str):
        for i in range(self.used):
            if self.elems[i].verIgualdade(elemBusca):
                #Elemento encontrado
                return self.elems[i].quantidade()
        return 0
    
    def ImprimeSacola(self):
        for i in range(self.used):
            print(f"Elemento:{self.elems[i].retornaValor()} Quantidade:{self.elems[i].quantidade()}")


Sacola1 = Sacola(5)
Sacola1.insereElemento("Quadrado")
Sacola1.insereElemento("Triangulo")
Sacola1.ImprimeSacola()    
Sacola1.insereElemento("Quadrado")
Sacola1.RemoveItem("Triangulo")
Sacola1.ImprimeSacola()

Sacola1.RemoveItem("Retangulo")