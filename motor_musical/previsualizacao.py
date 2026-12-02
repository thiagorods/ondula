"""Pré-escuta de quatro compassos da composição real do aluno."""
from __future__ import annotations

from pathlib import Path
import time

from .composicao import criar_compasso, exportar_midi, notas_agendadas
from .configuracoes import TONICA_ALUNO, PROGRESSAO_ALUNO, ESCALAS_ALUNO
from .motor import SaidaMIDI


def executar_previsualizacao(tensao: float = 50, *, dispositivo: int | None = None,
                            sem_audio: bool = False):
    """Exporta o .mid e, se houver saída MIDI, toca exatamente quatro compassos.

    A tensão aqui é FIXA para comparar versões. No jogo ela varia e é
    suavizada entre compassos; por isso a pré-escuta é uma fotografia sonora.
    """
    if not 0 <= tensao <= 100:
        raise ValueError("A tensão deve estar entre 0 e 100.")

    compassos = [criar_compasso(i, tensao, TONICA_ALUNO, PROGRESSAO_ALUNO,
                               ESCALAS_ALUNO) for i in range(4)]
    pasta = Path(__file__).resolve().parents[1] / "exports"
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f"minha_trilha_tensao_{round(tensao)}.mid"
    exportar_midi(str(caminho), round(tensao), TONICA_ALUNO,
                  PROGRESSAO_ALUNO, ESCALAS_ALUNO)

    print("\n═══ SUA TRILHA (quatro compassos) ═══")
    print(f"Tônica: {TONICA_ALUNO} | Escalas: {' → '.join(ESCALAS_ALUNO)}")
    print(f"Tensão fixa: {tensao:g} | MIDI exportado: {caminho}")
    for c in compassos:
        notas = " ".join(f"{n.name}{n.num}" for n in c.melodia.notes)
        print(f"  Compasso {c.numero + 1}: {c.nome_acorde:<4} | "
              f"{c.modo:<15} | {c.bpm:3} BPM | {notas}")

    if sem_audio:
        print("Modo --sem-audio: arquivo MIDI gerado; reprodução desativada.")
        return caminho

    try:
        portas = SaidaMIDI.listar()
    except Exception as erro:
        print(f"Não foi possível consultar saídas MIDI: {erro}.")
        print("Abra o arquivo .mid em um programa com sintetizador MIDI.")
        return caminho
    if not portas:
        print("Nenhuma saída MIDI acessível. Abra o arquivo .mid em um sintetizador.")
        return caminho

    escolhido = dispositivo if dispositivo is not None else portas[0][0]
    if escolhido not in [id_porta for id_porta, _ in portas]:
        raise ValueError(f"Saída MIDI {escolhido} indisponível. Opções: {portas}")
    try:
        saida = SaidaMIDI(escolhido)
    except Exception as erro:
        print(f"Não foi possível abrir a saída MIDI: {erro}.")
        print("O arquivo .mid foi exportado e pode ser ouvido em outro programa.")
        return caminho

    print(f"Reproduzindo quatro compassos em: {saida.nome} (Ctrl+C interrompe)")
    try:
        for compasso in compassos:
            segundos_por_tempo = 60.0 / compasso.bpm
            inicio = time.perf_counter()
            for pos, _, tipo, canal, nota_midi, volume in notas_agendadas(compasso):
                espera = (inicio + pos * segundos_por_tempo) - time.perf_counter()
                if espera > 0:
                    time.sleep(espera)
                if tipo == "on":
                    saida.on(canal, nota_midi, volume)
                else:
                    saida.off(canal, nota_midi)
            espera_final = inicio + 4 * segundos_por_tempo - time.perf_counter()
            if espera_final > 0:
                time.sleep(espera_final)
    except KeyboardInterrupt:
        print("\nPré-escuta interrompida.")
    except (ValueError, RuntimeError, OSError) as erro:
        print(f"Falha na reprodução MIDI: {erro}")
        print(f"O arquivo foi exportado: {caminho}. Abra-o em um reprodutor MIDI.")
    finally:
        try:
            saida.fechar()
        except Exception:
            pass
    return caminho
