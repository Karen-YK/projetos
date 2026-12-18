A = int(input())
B = int(input())
C = int(input())
D = int(input())

numerador = A * D + C * B
denominador = B * D

a = numerador
b = denominador
while b != 0:
    temp = b
    b = a % b
    a = temp
mdc = a

numerador_irredutivel = numerador // mdc
denominador_irredutivel = denominador // mdc

print(numerador_irredutivel, denominador_irredutivel)