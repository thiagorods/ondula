"""Ondula | Personalize sua trilha neste arquivo. Veja GUIA_DO_ALUNO.md."""


def escolher_tonica():
    return "C"  # C, D, G ou A


def criar_melodia():
    # Quatro compassos: cada linha tem quatro graus (0 a 6).
    return [
        [2, 4, 2, 0],
        [2, 5, 4, 2],
        [3, 5, 4, 3],
        [1, 4, 6, 4],
    ]


def escolher_progressao():
    # Quatro acordes. Ex.: I–vi–IV–V = [0, 5, 3, 4].
    return [0, 5, 3, 4]


def escolher_escalas():
    # Primeiro modo: baixa tensão; segundo: alta tensão.
    return ("major", "minor")


def escolher_instrumentos():
    # Opcional. IDs General MIDI de 0 a 127.
    return {"Melodia": 0, "Harmonia": 48, "Baixo": 32}


def testar_trilha(tensao=50, *, dispositivo=None, sem_audio=False):
    """Ouve a composição sem abrir o jogo e exporta um arquivo MIDI."""
    from motor_musical.previsualizacao import executar_previsualizacao
    return executar_previsualizacao(
        tensao=tensao, dispositivo=dispositivo, sem_audio=sem_audio
    )


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    testar_trilha()
