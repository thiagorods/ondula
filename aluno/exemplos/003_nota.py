from musicpy import *

'''
GUIA DE NOTAS:

    NOTA    |   NOME
     Dó     |    C
     Ré     |    D
     Mi     |    E
     Fá     |    F
     Sol    |    G
     Lá     |    A
     Si     |    B

Para tocar os "acidentes", basta apenas adicionar '#' ou 'b'
após o nome da nota!
'''

nota = note("A", 4, duration=2)

play(nota, wait=True)

