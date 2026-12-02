from musicpy import chord, play

acorde = chord(
    "C4, E4, G4",
    duration=2,
    interval=0
)

play(acorde, wait=True)