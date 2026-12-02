from musicpy import *

progressao = [0, 3, 4, 0]
harmonia = None

escala = scale("C4", "major")

for grau in progressao:
    acorde = escala.pick_chord_by_degree(grau, duration=1/2)

    if harmonia:
        harmonia = harmonia | acorde
    else:
        harmonia = acorde

play(harmonia, wait=True)