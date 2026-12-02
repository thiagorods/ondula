"""Valida a composição definida em aluno/trilha_aluno.py."""
from aluno.trilha_aluno import (escolher_tonica, criar_melodia,
                         escolher_progressao, escolher_escalas,
                         escolher_instrumentos)


TONICAS = {
    "Dó (C)": "C",
    "Ré (D)": "D",
    "Sol (G)": "G",
    "Lá (A)": "A",
}

ESCALAS_ALTERNATIVAS = {
    "Maior ↔ menor natural": ("major", "minor"),
    "Maior ↔ dórico": ("major", "dorian"),
    "Maior ↔ menor harmônica": ("major", "harmonic minor"),
}

NOMES_MODOS = {
    "major": "Maior", "minor": "Menor natural",
    "dorian": "Dórico", "harmonic minor": "Menor harmônica",
}

PROGRESSOES = {
    "Pop: I – vi – IV – V": [0, 5, 3, 4],
    "Clássica: I – IV – V – I": [0, 3, 4, 0],
    "Emotiva: vi – IV – I – V": [5, 3, 0, 4],
    "Circular: I – V – vi – IV": [0, 4, 5, 3],
}

def _validar_graus(valor, *, nome, linhas):
    if not isinstance(valor, (list, tuple)) or len(valor) != 4:
        raise ValueError(f"{nome}: forneça exatamente quatro {linhas}.")
    if linhas == "frases":
        if any(not isinstance(f, (list, tuple)) or len(f) != 4 for f in valor):
            raise ValueError("criar_melodia(): cada uma das quatro frases deve ter quatro graus.")
        sequencias = valor
    else:
        sequencias = [valor]
    for sequencia in sequencias:
        for grau in sequencia:
            if type(grau) is not int or not 0 <= grau <= 6:
                raise ValueError(f"{nome}: utilize somente graus inteiros entre 0 e 6.")
    return [list(f) for f in valor] if linhas == "frases" else list(valor)


TONICA_ALUNO = escolher_tonica()
if TONICA_ALUNO not in TONICAS.values():
    raise ValueError("escolher_tonica(): utilize C, D, G ou A.")

MOTIVO = _validar_graus(criar_melodia(), nome="criar_melodia()", linhas="frases")
PROGRESSAO_ALUNO = _validar_graus(escolher_progressao(),
                                  nome="escolher_progressao()", linhas="acordes")
ESCALAS_ALUNO = escolher_escalas()
if (not isinstance(ESCALAS_ALUNO, (tuple, list)) or len(ESCALAS_ALUNO) != 2
        or any(modo not in NOMES_MODOS for modo in ESCALAS_ALUNO)):
    raise ValueError("escolher_escalas(): escolha dois modos válidos, ex.: ('major', 'minor').")
ESCALAS_ALUNO = tuple(ESCALAS_ALUNO)

PROGRESSOES["Minha progressão (aluno/trilha_aluno.py)"] = PROGRESSAO_ALUNO
ESCALAS_ALTERNATIVAS["Minhas escalas (aluno/trilha_aluno.py)"] = ESCALAS_ALUNO

INSTRUMENTOS = escolher_instrumentos()
if (not isinstance(INSTRUMENTOS, dict)
        or set(INSTRUMENTOS) != {"Melodia", "Harmonia", "Baixo"}
        or any(type(numero) is not int or not 0 <= numero <= 127
               for numero in INSTRUMENTOS.values())):
    raise ValueError("escolher_instrumentos(): informe Melodia, Harmonia e Baixo com IDs de 0 a 127.")
INSTRUMENTOS = {nome: INSTRUMENTOS[nome] for nome in ("Melodia", "Harmonia", "Baixo")}

CORES = {
    "fundo": "#121212",
    "painel": "#191919",
    "painel2": "#242424",
    "borda": "#313131",
    "verde": "#1ED760",
    "verde2": "#168642",
    "texto": "#F8F8F8",
    "muted": "#A7A7A7",
    "aviso": "#F5C76A",
}
