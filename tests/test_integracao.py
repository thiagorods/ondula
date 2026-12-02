"""Testes sem placa de áudio. Musicpy é simulado se ausente."""
from __future__ import annotations

import importlib.util
import math
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if importlib.util.find_spec("musicpy") is None:
    fake = types.ModuleType("musicpy")
    PITCH = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5,
             "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
    REV = {v: k for k, v in PITCH.items()}
    MODES = {"major": [0, 2, 4, 5, 7, 9, 11],
             "minor": [0, 2, 3, 5, 7, 8, 10],
             "dorian": [0, 2, 3, 5, 7, 9, 10],
             "harmonic minor": [0, 2, 3, 5, 7, 8, 11]}

    class Note:
        def __init__(self, name, num=4, duration=.25, volume=100):
            self.name, self.num, self.duration, self.volume = name, num, duration, volume
            self.degree = (num + 1) * 12 + PITCH[name]

        def up(self, n):
            return from_degree(self.degree + n)

        def down(self, n):
            return from_degree(self.degree - n)

    def from_degree(n):
        return Note(REV[n % 12], n // 12 - 1)

    class Chord:
        def __init__(self, notes, interval=None):
            self.notes = notes
            self.interval = interval if interval is not None else [0] * len(notes)

    class Scale:
        def __init__(self, tonic, mode):
            p = tonic.rstrip("0123456789")
            octave = int(tonic[len(p):] or 4)
            base = (octave + 1) * 12 + PITCH[p]
            self.notes = [from_degree(base + x) for x in MODES[mode]]

        def pick_chord_by_degree(self, degree):
            notes = []
            for delta in (0, 2, 4):
                idx = degree + delta
                notes.append(self.notes[idx % 7].up(12 * (idx // 7)))
            return Chord(notes, [0, 0, 0])

    fake.note, fake.chord, fake.scale = Note, Chord, Scale
    sys.modules["musicpy"] = fake

import mido
from aluno.trilha_aluno import testar_trilha
from motor_musical.composicao import (
    criar_compasso, exportar_midi, notas_agendadas, validar_byte_midi
)
from motor_musical.configuracoes import (
    INSTRUMENTOS, MOTIVO, PROGRESSAO_ALUNO, ESCALAS_ALUNO, TONICA_ALUNO,
    _validar_graus
)
from motor_musical.motor import MotorMusical, SaidaSilenciosa, SaidaMIDI
from motor_musical.variabilidade import criar_ritmo, selecionar_modo


class TestarOndula(unittest.TestCase):
    def test_aluno_controla_motor(self):
        from aluno.trilha_aluno import criar_melodia, escolher_progressao
        self.assertEqual(MOTIVO, criar_melodia())
        self.assertEqual(PROGRESSAO_ALUNO, escolher_progressao())
        m = MotorMusical(sem_audio=True)
        self.assertEqual(m.tonica, TONICA_ALUNO)
        self.assertEqual(m.graus, PROGRESSAO_ALUNO)
        self.assertEqual(m.modos, ESCALAS_ALUNO)

    def test_limites_e_regras_sao_didaticos(self):
        for tensao, tamanho in [(0, 2), (31, 2), (32, 4), (67, 4),
                                (68, 8), (100, 8)]:
            pos, graus, duracao = criar_ritmo(MOTIVO[0], tensao)
            self.assertEqual(len(graus), tamanho)
            self.assertEqual(len(pos), tamanho)
            self.assertTrue(all(0 <= g <= 6 for g in graus))
        modos = ("major", "minor")
        self.assertEqual(selecionar_modo(10, 0, modos), "major")
        self.assertEqual(selecionar_modo(50, 1, modos), "minor")
        self.assertEqual(selecionar_modo(90, 0, modos), "minor")

    def test_variacao_de_escala_e_motivo(self):
        maior = criar_compasso(0, 10, "C", PROGRESSAO_ALUNO)
        menor = criar_compasso(0, 90, "C", PROGRESSAO_ALUNO)
        self.assertNotEqual([n.degree for n in maior.harmonia.notes],
                            [n.degree for n in menor.harmonia.notes])
        import motor_musical.composicao as comp
        base = criar_compasso(0, 50, "C", PROGRESSAO_ALUNO)
        with patch.object(comp, "MOTIVO", [[6, 6, 6, 6]] * 4):
            novo = comp.criar_compasso(0, 50, "C", PROGRESSAO_ALUNO)
        self.assertNotEqual([n.degree for n in base.melodia.notes],
                            [n.degree for n in novo.melodia.notes])

    def test_midi_rejeita_bytes_invalidos_com_mensagem_clara(self):
        with self.assertRaisesRegex(ValueError, "intervalo MIDI"):
            validar_byte_midi(128, "Nota")
        with self.assertRaisesRegex(ValueError, "intervalo MIDI"):
            validar_byte_midi(-1, "Intensidade")

    def test_all_generated_events_are_midi_safe(self):
        for tonica in ("C", "D", "G", "A"):
            for modo in (("major", "minor"), ("major", "dorian"),
                         ("major", "harmonic minor")):
                for tensao in (0, 10, 31, 32, 50, 67, 68, 80, 90, 100):
                    for idx in range(4):
                        c = criar_compasso(idx, tensao, tonica, PROGRESSAO_ALUNO, modo)
                        for pos, _, tipo, canal, nota, vel in notas_agendadas(c):
                            self.assertTrue(0 <= pos <= 4)
                            self.assertTrue(0 <= nota <= 127)
                            self.assertTrue(0 <= vel <= 127)
                            self.assertIn(canal, (0, 1, 2))

    def test_exportacao_midi_abre_no_mido_e_tem_tres_pistas(self):
        with tempfile.TemporaryDirectory() as pasta:
            arq = Path(pasta) / "exemplo.mid"
            exportar_midi(arq, 90, "G", PROGRESSAO_ALUNO)
            midi = mido.MidiFile(str(arq))
            self.assertEqual(len(midi.tracks), 3)
            for i, pista in enumerate(midi.tracks):
                self.assertGreater(len(pista), 4)
                programas = [msg.program for msg in pista if msg.type == "program_change"]
                self.assertEqual(programas, [list(INSTRUMENTOS.values())[i]])
                for msg in pista:
                    self.assertGreaterEqual(msg.time, 0)
                    if msg.type in ("note_on", "note_off"):
                        self.assertTrue(0 <= msg.note <= 127)
                        self.assertTrue(0 <= msg.velocity <= 127)

    def test_previsualizacao_faz_exportacao_real_sem_saida_midi(self):
        from contextlib import redirect_stdout
        import io
        with redirect_stdout(io.StringIO()) as out:
            arq = testar_trilha(50, sem_audio=True)
        try:
            self.assertTrue(Path(arq).exists())
            self.assertEqual(len(mido.MidiFile(str(arq)).tracks), 3)
            self.assertIn("Compasso 4", out.getvalue())
        finally:
            Path(arq).unlink(missing_ok=True)

    def test_motor_sem_audio_nao_trava(self):
        m = MotorMusical(sem_audio=True)
        m.definir_tensao(100)
        m.iniciar()
        time.sleep(.20)
        state = m.obter_estado()
        m.encerrar(aguardar=True)
        self.assertEqual(state.status, "tocando", state.erro)
        self.assertEqual(state.saida, SaidaSilenciosa.nome)

    def test_validacao_do_aluno(self):
        for val in ([[0, 1, 2, 9]] * 4, [[0, 1, 2, 3]] * 3):
            with self.assertRaises(ValueError):
                _validar_graus(val, nome="criar_melodia", linhas="frases")
        with self.assertRaises(ValueError):
            _validar_graus([0, 1, 7, 2], nome="escolher_progressao", linhas="acordes")

    def test_jogo_aumenta_tensao_com_proximidade(self):
        if importlib.util.find_spec("pygame") is None:
            pg = types.ModuleType("pygame")
            class Vector2:
                def __init__(self, x, y=None):
                    self.x, self.y = (x, y) if y is not None else (x.x, x.y)
                def distance_to(self, o):
                    return math.hypot(self.x - o.x, self.y - o.y)
            pg.Vector2 = Vector2
            with patch.dict(sys.modules, {"pygame": pg}):
                from jogo.aplicativo import Jogo, Inimigo, CENTRO_CHEFE
                self._check_game_tension(pg, Jogo, Inimigo, CENTRO_CHEFE)
        else:
            import pygame
            from jogo.aplicativo import Jogo, Inimigo, CENTRO_CHEFE
            self._check_game_tension(pygame, Jogo, Inimigo, CENTRO_CHEFE)

    def _check_game_tension(self, pg, Jogo, Inimigo, CENTRO_CHEFE):
        jogo = Jogo.__new__(Jogo)
        jogo.inimigos = [Inimigo(910, 494, .5)]
        jogo.impulso_tensao = 0
        jogo.jogador = pg.Vector2(190, 505)
        tranquilo = jogo.calcular_tensao()
        jogo.jogador = pg.Vector2(930, 494)
        inimigo = jogo.calcular_tensao()
        jogo.jogador = pg.Vector2(CENTRO_CHEFE.x, CENTRO_CHEFE.y)
        chefe = jogo.calcular_tensao()
        self.assertLess(tranquilo, inimigo)
        self.assertLess(inimigo, chefe)
        self.assertGreaterEqual(chefe, 95)


if __name__ == "__main__":
    unittest.main()
