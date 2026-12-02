"""Composição musical com musicpy: escala, melodia, harmonia e baixo."""
from __future__ import annotations
from dataclasses import dataclass
from .configuracoes import MOTIVO, NOMES_MODOS, INSTRUMENTOS
from .variabilidade import selecionar_modo, criar_ritmo, calcular_bpm, calcular_intensidade

try:
    from musicpy import scale, chord, note
except ImportError as erro:
    raise ImportError("Instale musicpy: python -m pip install musicpy") from erro

@dataclass
class Compasso:
    """Tudo o que precisamos para tocar e mostrar um compasso."""
    numero: int
    bpm: int
    modo: str
    nome_acorde: str
    tensao: float
    melodia: object  # musicpy.chord (sequência de notas)
    harmonia: object # musicpy.chord (notas simultâneas)
    baixo: object    # musicpy.chord (uma ou mais notas graves)


def estado_musical(tensao: float) -> str:
    """Três situações: maior, mistura de modos e menor paralelo."""
    if tensao < 32:
        return "Maior"
    if tensao < 68:
        return "Mistura modal"
    return "Menor"


def nome_do_acorde(acorde) -> str:
    """Exibe C, Cm, Ab... usando os intervalos que o MUSICPY calculou."""
    notas = acorde.notes
    if not notas:
        return "—"
    raiz = notas[0].name
    if len(notas) >= 2:
        intervalo = (notas[1].degree - notas[0].degree) % 12
        if intervalo == 3:
            return raiz + "m"
        if intervalo == 4:
            return raiz
    return raiz


def criar_compasso(indice: int, tensao: float, tonica: str, graus: list[int],
                   modos: tuple[str, str] = ("major", "minor")) -> Compasso:
    """Composição de UM compasso, inteiramente em estruturas musicpy.

    É o núcleo da atividade:
      A) musicpy.scale(...) constrói a escala;
      B) .pick_chord_by_degree(...) extrai um acorde da escala;
      C) musicpy.note(...) define as notas/durações/volumes;
      D) musicpy.chord(...) reúne notas simultâneas OU uma melodia.

    Aqui NÃO calculamos frequências nem sintetizamos ondas.
    """
    indice = indice % 4
    tipo = selecionar_modo(tensao, indice, modos)
    escala_atual = scale(tonica + "4", tipo)

    acorde_escala = escala_atual.pick_chord_by_degree(graus[indice])

    if tipo == "minor" and graus[indice] == 4 and tensao >= 80:
        escala_maior = scale(tonica + "4", "major")
        acorde_escala = escala_maior.pick_chord_by_degree(4)

    acorde_nome = nome_do_acorde(acorde_escala)
    bpm = calcular_bpm(tensao)
    velocidade = calcular_intensidade(tensao)

    notas_acorde = [
        note(n.name, n.num, duration=0.92, volume=max(35, velocidade - 18))
        for n in acorde_escala.notes[:3]
    ]
    harmonia = chord(notas_acorde, interval=[0] * len(notas_acorde))

    fundamental = acorde_escala.notes[0].down(12)
    notas_baixo = [note(fundamental.name, fundamental.num,
                        duration=0.44 if tensao >= 68 else 0.90,
                        volume=70)]
    intervalos_baixo = [0.0]
    if tensao >= 68:
        notas_baixo.append(note(fundamental.name, fundamental.num,
                                duration=0.42, volume=78))
        intervalos_baixo = [0.50, 0]
    baixo = chord(notas_baixo, interval=intervalos_baixo)

    posicoes, graus_melodia, duracao = criar_ritmo(MOTIVO[indice], tensao)

    notas_melodia = []
    for grau in graus_melodia:
        origem = escala_atual.notes[grau % 7].up(12)
        notas_melodia.append(
            note(origem.name, origem.num,
                 duration=duracao / 4,  # musicpy mede duração em compassos
                 volume=velocidade)
        )

    intervalos = [
        (posicoes[i + 1] - posicoes[i]) / 4
        for i in range(len(posicoes) - 1)
    ] + [0]
    melodia = chord(notas_melodia, interval=intervalos)

    descricao = ("Mistura modal" if 32 <= tensao < 68
                 else NOMES_MODOS.get(tipo, tipo))
    return Compasso(indice, bpm, descricao, acorde_nome,
                    tensao, melodia, harmonia, baixo)



# EVENTOS MIDI: nota e intensidade sempre entre 0 e 127.
def validar_byte_midi(valor, nome):
    numero = int(valor)
    if not 0 <= numero <= 127:
        raise ValueError(
            f"{nome} = {numero} fora do intervalo MIDI 0..127. "
            "Revise as notas e os instrumentos configurados."
        )
    return numero


def notas_agendadas(arranjo: Compasso):
    """(posição em tempos, prioridade, tipo, canal, nota MIDI, velocidade)."""
    eventos = []
    for canal, sequencia in enumerate(
        (arranjo.melodia, arranjo.harmonia, arranjo.baixo)
    ):
        inicio = 0.0
        for n, intervalo in zip(sequencia.notes, sequencia.interval):
            numero = validar_byte_midi(n.degree, "Nota")
            velocidade = validar_byte_midi(n.volume, "Intensidade")
            duracao = float(n.duration) * 4
            eventos.append((inicio, 1, "on", canal, numero, velocidade))
            eventos.append((inicio + duracao, 0, "off", canal, numero, 0))
            inicio += float(intervalo) * 4
    return sorted(eventos)


def exportar_midi(caminho, tensao, tonica, graus, modos=("major", "minor")):
    """Grava MIDI com mido, utilizando os mesmos eventos da reprodução ao vivo.

    Esta saída unificada evita construir bytes MIDI por caminhos diferentes.
    """
    from pathlib import Path
    import mido

    compassos = [criar_compasso(i, tensao, tonica, graus, modos) for i in range(4)]
    arquivo = mido.MidiFile(type=1, ticks_per_beat=480)
    bpm = compassos[0].bpm
    for canal, nome in enumerate(("Melodia", "Harmonia", "Baixo")):
        faixa = mido.MidiTrack()
        arquivo.tracks.append(faixa)
        faixa.append(mido.MetaMessage("track_name", name=nome, time=0))
        if canal == 0:
            faixa.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
        faixa.append(mido.Message(
            "program_change", channel=canal,
            program=validar_byte_midi(INSTRUMENTOS[nome], "Instrumento"), time=0
        ))
        eventos = []
        for numero_compasso, compasso in enumerate(compassos):
            for pos, prioridade, tipo, pista, nota, velocidade in notas_agendadas(compasso):
                if pista != canal:
                    continue
                tick = round((numero_compasso * 4 + pos) * 480)
                eventos.append((tick, prioridade, tipo, nota, velocidade))
        anterior = 0
        for tick, prioridade, tipo, nota, velocidade in sorted(eventos):
            faixa.append(mido.Message(
                "note_on" if tipo == "on" else "note_off",
                channel=canal, note=nota, velocity=velocidade,
                time=tick - anterior
            ))
            anterior = tick
        faixa.append(mido.MetaMessage("end_of_track", time=max(0, 16*480-anterior)))
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    arquivo.save(str(destino))
    return destino
