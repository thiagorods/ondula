import numpy as np
import sounddevice as sd

# Configurações
duracao = 2
taxa = 44100

tempo = np.arange(taxa * duracao) / taxa

# Aplicação da função seno em cada onda
onda1 = np.sin(2 * np.pi * 220 * tempo)
onda2 = 0.4 * np.sin(2 * np.pi * 440 * tempo)

# Soma das ondas
som = 0.5 * (onda1 + onda2)

sd.play(som, taxa)
sd.wait()