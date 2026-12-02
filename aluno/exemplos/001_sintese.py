'''
EXEMPLO 1:

Demonstração em código da criação de uma onda sonora
utilizando as bibliotecas Numpy e SoundDevice do python.

Exemplificação inicial alterando frequência e amplitude.
'''

import numpy as np
import sounddevice as sd

# Propriedades da onda sonora
frequencia = 440
amplitude = 0.3
duracao = 2
taxa = 44100

tempo = np.arange(taxa * duracao) / taxa

# Aplicação da função seno
som = amplitude * np.sin(
    2 * np.pi * frequencia * tempo
)

sd.play(som, taxa)
sd.wait()