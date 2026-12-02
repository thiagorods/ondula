from musicpy import *

'''
GUIA DE ESCALAS:

É importante entender que cada nota na escala pode ser referenciada
pela sua posição [0, 1, 2, 3, 4, 5, 6, 7].

'''

maior = scale("C4", "major")
menor = scale("C4", "minor")

# Visualizar as prorpriedades das escalas
print(maior)
print()
print(menor)

arpejo_maior = chord(
    maior.notes,
    duration=1/4,
    interval=1/4
)

arpejo_menor = chord(
    menor.notes,
    duration=1/2,
    interval=1/4
)

# Modificar qual escala está sendo tocada
play(arpejo_maior, wait=True)


'''
##### EXEMPLOS #####:

E se mudássemos a nota que inicia a escala?

'''
