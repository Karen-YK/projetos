class AmostraStat:
    def __init__(self):
        self.dados = []
    
    def adicionar(self, valor):
        self.dados.append(valor)
    
    def amplitude(self):
        if not self.dados:
            return 0.0
        return max(self.dados) - min(self.dados)

amostra = AmostraStat()
valores = list(map(float, input().split()))
for valor in valores:
    amostra.adicionar(valor)
print(f"{amostra.amplitude():.1f}")