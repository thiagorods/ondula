from musicpy import *

melodia = chord(
    "C4, D4, E4, F4, F4, F4",
    duration=1/4,
    interval=1/4
)

play(melodia, wait=True)



'''
##### EXEMPLOS #####:

< Exemplo 1 >

melodia = chord(
    "C4, D4, E4, F4, F4, F4",
    duration=1/4,
    interval=[1/8, 1/8, 1/8, 1/4, 1/8, 1/4]
)


< Exemplo 2 >

parte1 = chord(
    "C4, D4, E4, F4, F4, F4",
    duration=1/4,
    interval=[1/8, 1/8, 1/8, 1/4, 1/8, 1/4]
)

parte2 = chord(
    "C4, D4, C4, D4, D4, D4",
    duration=1/4,
    interval=[1/8, 1/8, 1/8, 1/4, 1/8, 1/4]
)

#parte3 = ?

melodia = parte1 | parte2

'''



