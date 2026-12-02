"""REGRAS DE VARIABILIDADE — use este arquivo na explicação da oficina.

A composição original pertence ao aluno; estas funções escolhem como ela muda.
"""


# 1. MUDANÇA DE ESCALA

def selecionar_modo(tensao, indice_compasso, modos):
    """Escolhe qual modo usar em cada compasso."""
    if tensao < 32:
        return modos[0]
    if tensao < 68:
        return modos[1] if indice_compasso in (1, 2) else modos[0]
    return modos[1]


# 2. ANDAMENTO E INTENSIDADE

def calcular_bpm(tensao):
    """De 72 BPM (calmo) a 138 BPM (tenso)."""
    return round(72 + 0.66 * tensao)


def calcular_intensidade(tensao):
    return round(55 + 0.28 * tensao)


# 3. DENSIDADE RÍTMICA

def criar_ritmo(motivo, tensao):
    """Retorna (posições em tempos, graus da melodia, duração em tempos)."""
    if tensao < 32:
        return [0, 2], [motivo[0], motivo[2]], 1.78

    if tensao < 68:
        return [0, 1, 2, 3], list(motivo), 0.85

    graus = []
    for grau in motivo:
        graus.append(grau)
        graus.append((grau + 1) % 7)
    return [i * 0.5 for i in range(8)], graus, 0.44


# 4. HARMONIA: a escala é escolhida acima; o acorde é gerado
# pelo musicpy a partir do grau informado pelo aluno.
