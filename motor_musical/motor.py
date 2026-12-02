"""Motor da Ondula: acompanha a tensão e agenda eventos musicais."""
from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass, replace
from pathlib import Path

from .configuracoes import (INSTRUMENTOS, TONICA_ALUNO,
                            PROGRESSAO_ALUNO, ESCALAS_ALUNO)
from .composicao import criar_compasso, notas_agendadas, exportar_midi, validar_byte_midi

try:
    import pygame.midi as midi
except ImportError:
    midi = None


@dataclass(frozen=True)
class EstadoMusical:
    """Fotografia segura para a interface consultar de outra thread."""
    status: str = "parado"
    tensao_alvo: float = 10.0
    tensao_aplicada: float = 10.0
    compasso: int = 0
    acorde: str = "—"
    modo: str = "—"
    bpm: int = 72
    qtd_notas: int = 0
    saida: str = "Aguardando"
    erro: str = ""


class SaidaMIDI:
    """Adaptador MIDI; apenas toca notas geradas anteriormente pelo musicpy."""

    @staticmethod
    def listar() -> list[tuple[int, str]]:
        """Dispositivos de SAÍDA; somente esses podem reproduzir música."""
        if midi is None:
            return []
        midi.init()
        disponiveis = []
        for identificador in range(midi.get_count()):
            info = midi.get_device_info(identificador)
            if info is not None and info[3]:
                nome_bruto = info[1]
                nome = (nome_bruto.decode("utf-8", errors="replace")
                        if isinstance(nome_bruto, bytes) else str(nome_bruto))
                disponiveis.append((identificador, nome))
        return disponiveis

    def __init__(self, dispositivo: int):
        if midi is None:
            raise RuntimeError("Instale pygame-ce para usar saída MIDI")
        midi.init()
        self.porta = midi.Output(dispositivo, latency=0)
        self.nome = next((nome for i, nome in self.listar() if i == dispositivo), str(dispositivo))
        for canal, instrumento in enumerate(INSTRUMENTOS.values()):
            self.porta.set_instrument(validar_byte_midi(instrumento, "Instrumento"), canal)

    def on(self, canal: int, numero: int, intensidade: int):
        self.porta.note_on(validar_byte_midi(numero, "Nota"), validar_byte_midi(intensidade, "Intensidade"), canal)

    def off(self, canal: int, numero: int):
        self.porta.note_off(validar_byte_midi(numero, "Nota"), 0, canal)

    def silenciar(self):
        for canal in range(3):
            self.porta.write_short(0xB0 + canal, 123, 0)
            self.porta.write_short(0xB0 + canal, 120, 0)

    def fechar(self):
        try:
            self.silenciar()
        finally:
            self.porta.close()


class SaidaSilenciosa:
    """Modo pedagógico: jogo e composição continuam sem uma porta MIDI.

    NÃO simula som! O painel deve mostrar ao participante que não há áudio.
    """
    nome = "Sem áudio (nenhum dispositivo MIDI disponível)"

    def on(self, canal, numero, intensidade):
        pass

    def off(self, canal, numero):
        pass

    def silenciar(self):
        pass

    def fechar(self):
        pass


class MotorMusical:
    """Independente de Pygame (janela), Tkinter e regras do jogo.

    Cria o próximo compasso a partir da tensão suavizada. A mudança de modo
    maior/menor só ocorre na fronteira dos compassos, não entre notas.
    """

    def __init__(self, mensagens: queue.Queue | None = None, *,
                 dispositivo: int | None = None, sem_audio: bool = False):
        self.mensagens = mensagens if mensagens is not None else queue.Queue()
        self._lock = threading.RLock()
        self._estado = EstadoMusical()
        self.tensao_alvo = 10.0
        self.tonica = TONICA_ALUNO
        self.graus = PROGRESSAO_ALUNO[:]
        self.modos = ESCALAS_ALUNO
        self.dispositivo = dispositivo
        self.sem_audio = sem_audio
        self._parar = threading.Event()
        self._pausar = threading.Event()
        self.thread: threading.Thread | None = None

    def configurar(self, tensao=None, tonica=None, graus=None,
                   modos=None, dispositivo=None):
        """Configuração completa para uso também no painel Ondula.

        O ID do dispositivo MIDI é lido quando iniciar() é chamado.
        """
        with self._lock:
            if tensao is not None:
                self.tensao_alvo = max(0.0, min(100.0, float(tensao)))
                self._estado = replace(self._estado, tensao_alvo=self.tensao_alvo)
            if tonica is not None:
                self.tonica = str(tonica)
            if graus is not None:
                if len(graus) != 4:
                    raise ValueError("A progressão precisa de quatro graus (quatro compassos)")
                self.graus = list(graus)
            if modos is not None:
                self.modos = tuple(modos)
            if dispositivo is not None:
                self.dispositivo = int(dispositivo)

    def definir_tensao(self, valor: float):
        """API EDUCACIONAL: chamada pelo jogo conforme a proximidade de perigo."""
        self.configurar(tensao=valor)

    def obter_estado(self) -> EstadoMusical:
        """O jogo não precisa conhecer objetos musicpy nem usar pygame.midi."""
        with self._lock:
            return replace(self._estado)

    def iniciar(self):
        with self._lock:
            if self.thread is not None and self.thread.is_alive():
                if self._parar.is_set():
                    raise RuntimeError("Motor está encerrando; tente iniciar novamente")
                self._pausar.clear()
                return
            self._parar.clear()
            self._pausar.clear()
            self.thread = threading.Thread(target=self._executar,
                                           name="Ondula-MotorMusical", daemon=True)
            self.thread.start()

    def alternar_pausa(self):
        if self.thread is None or not self.thread.is_alive():
            self.iniciar()
            return "tocando"
        if self._pausar.is_set():
            self._pausar.clear()
            return "tocando"
        self._pausar.set()
        return "pausado"

    def encerrar(self, aguardar: bool = False):
        self._parar.set()
        self._pausar.clear()
        if (aguardar and self.thread is not None and self.thread.is_alive()
                and threading.current_thread() is not self.thread):
            self.thread.join(timeout=3)

    def exportar(self, caminho: str):
        """Cria uma fotografia MIDI dos quatro compassos no estado atual."""
        with self._lock:
            tensao = round(self._estado.tensao_aplicada)
            tonica, graus, modos = self.tonica, self.graus[:], self.modos
        exportar_midi(caminho, tensao, tonica, graus, modos)

    def _publicar(self, tipo, valor):
        self.mensagens.put((tipo, valor))

    def _alterar_estado(self, **campos):
        with self._lock:
            self._estado = replace(self._estado, **campos)

    def _esperar(self, deadline: float) -> bool:
        """Espera até um instante musical absoluto sem bloquear a janela do jogo."""
        while True:
            if self._parar.is_set() or self._pausar.is_set():
                return False
            restante = deadline - time.perf_counter()
            if restante <= 0:
                return True
            time.sleep(min(0.010, restante))

    def _abrir_saida(self):
        if self.sem_audio:
            return SaidaSilenciosa()
        try:
            portas = SaidaMIDI.listar()
            if not portas:
                return SaidaSilenciosa()
            selecionada = self.dispositivo
            if selecionada is None:
                selecionada = portas[0][0]
            if selecionada not in [i for i, _ in portas]:
                raise RuntimeError(f"Dispositivo MIDI {selecionada} não está disponível")
            return SaidaMIDI(selecionada)
        except Exception as exc:
            self._publicar("aviso", f"Não foi possível abrir MIDI: {exc}")
            return SaidaSilenciosa()

    def _executar(self):
        saida = None
        try:
            saida = self._abrir_saida()
            self._alterar_estado(status="tocando", saida=saida.nome, erro="")
            self._publicar("status", "tocando")
            if isinstance(saida, SaidaSilenciosa):
                self._publicar("aviso", "Sem som: nenhuma saída MIDI acessível. A adaptação continua visualmente.")

            numero = 0
            efetiva = self.obter_estado().tensao_aplicada
            while not self._parar.is_set():
                if self._pausar.is_set():
                    saida.silenciar()
                    self._alterar_estado(status="pausado")
                    self._publicar("status", "pausado")
                    while self._pausar.is_set() and not self._parar.is_set():
                        time.sleep(0.025)
                    continue

                with self._lock:
                    alvo = self.tensao_alvo
                    tonica = self.tonica
                    graus = self.graus[:]
                    modos = self.modos

                efetiva += 0.32 * (alvo - efetiva)
                compasso = criar_compasso(numero, efetiva, tonica, graus, modos)
                self._alterar_estado(status="tocando", tensao_aplicada=efetiva,
                                    compasso=numero, acorde=compasso.nome_acorde,
                                    modo=compasso.modo, bpm=compasso.bpm,
                                    qtd_notas=len(compasso.melodia.notes))
                self._publicar("compasso", compasso)

                segundos_por_tempo = 60.0 / compasso.bpm
                inicio = time.perf_counter()
                interrompido = False
                for pos, _, tipo, canal, nota_midi, velocidade in notas_agendadas(compasso):
                    if not self._esperar(inicio + pos * segundos_por_tempo):
                        interrompido = True
                        break
                    if tipo == "on":
                        saida.on(canal, nota_midi, velocidade)
                    else:
                        saida.off(canal, nota_midi)
                if interrompido:
                    saida.silenciar()
                    continue

                self._esperar(inicio + 4 * segundos_por_tempo)
                numero = (numero + 1) % 4

        except Exception as exc:
            self._alterar_estado(status="erro", erro=f"{type(exc).__name__}: {exc}")
            self._publicar("erro", f"{type(exc).__name__}: {exc}")
        finally:
            if saida is not None:
                try:
                    saida.fechar()
                except Exception:
                    pass
            if self.obter_estado().status != "erro":
                self._alterar_estado(status="parado")
            self._publicar("status", self.obter_estado().status)
