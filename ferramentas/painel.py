"""Painel opcional de demonstração do motor Ondula."""
from __future__ import annotations
import queue
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from motor_musical.configuracoes import (TONICAS, ESCALAS_ALTERNATIVAS, PROGRESSOES,
                                     TONICA_ALUNO, CORES)
from motor_musical.composicao import criar_compasso, exportar_midi, estado_musical
from motor_musical.motor import MotorMusical, SaidaMIDI

class OndulaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ondula — Laboratório de música adaptativa")
        self.geometry("1120x735")
        self.minsize(1010, 690)
        self.configure(bg=CORES["fundo"])

        self.fila = queue.Queue()
        self.motor = MotorMusical(self.fila)
        self.ativo = False
        self.progresso = 0
        self.status_atual = "parado"
        self.tensao = tk.DoubleVar(value=15)
        tom_aluno = next(nome for nome, codigo in TONICAS.items()
                         if codigo == TONICA_ALUNO)
        self.tom = tk.StringVar(value=tom_aluno)
        self.escala = tk.StringVar(value="Minhas escalas (aluno)")
        self.progressao = tk.StringVar(value="Minha progressão (aluno)")
        self.dispositivo = tk.StringVar(value="")
        self.saidas = []

        self._configurar_estilos()
        self._construir_layout()
        self._procurar_dispositivos()
        self._atualizar_previa()
        self.after(70, self._ler_mensagens)
        self.protocol("WM_DELETE_WINDOW", self._sair)

    def _configurar_estilos(self):
        tema = ttk.Style(self)
        tema.theme_use("clam")
        tema.configure("Escuro.TCombobox",
                       fieldbackground=CORES["painel2"],
                       background=CORES["painel2"],
                       foreground="white", arrowcolor="white",
                       bordercolor=CORES["borda"], padding=7)
        tema.map("Escuro.TCombobox", fieldbackground=[("readonly", CORES["painel2"])],
                 foreground=[("readonly", "white")],
                 selectbackground=[("readonly", CORES["painel2"])])
        self.option_add("*TCombobox*Listbox.background", CORES["painel2"])
        self.option_add("*TCombobox*Listbox.foreground", "white")

    def _rotulo(self, pai, texto, tamanho=11, cor="texto", negrito=False, **extra):
        return tk.Label(pai, text=texto, bg=pai.cget("bg"), fg=CORES.get(cor, cor),
                        font=("Segoe UI", tamanho, "bold" if negrito else "normal"),
                        **extra)

    def _botao(self, pai, texto, comando, principal=False, width=15):
        cor = CORES["verde"] if principal else CORES["painel2"]
        fg = "#082B15" if principal else "white"
        return tk.Button(pai, text=texto, command=comando, cursor="hand2",
                         bg=cor, fg=fg, activebackground="#31F474" if principal else "#393939",
                         activeforeground=fg, relief="flat", bd=0, padx=15, pady=11,
                         font=("Segoe UI", 10, "bold"), width=width)

    def _construir_layout(self):
        superior = tk.Frame(self, bg=CORES["fundo"], height=64)
        superior.pack(side="top", fill="x", padx=25)
        superior.pack_propagate(False)
        self._rotulo(superior, "●  ONDULA", 17, "verde", True).pack(side="left", pady=16)
        self._rotulo(superior, "  /  Laboratório de composição adaptativa", 10, "muted").pack(side="left", pady=19)
        self.selo = self._rotulo(superior, "●  PRONTO", 10, "muted", True)
        self.selo.pack(side="right", pady=20)

        rodape = tk.Frame(self, bg="#090909", height=91)
        rodape.pack(side="bottom", fill="x")
        rodape.pack_propagate(False)
        mini_capa = tk.Canvas(rodape, width=48, height=48, bg="#004D38", highlightthickness=0)
        mini_capa.pack(side="left", padx=(25, 12), pady=18)
        mini_capa.create_oval(8, 8, 40, 40, outline=CORES["verde"], width=3)
        mini_capa.create_oval(20, 20, 28, 28, fill=CORES["verde"], outline="")
        bloco_titulo = tk.Frame(rodape, bg="#090909")
        bloco_titulo.pack(side="left", pady=19)
        self._rotulo(bloco_titulo, "Uma composição, vários climas", 11, "texto", True).pack(anchor="w")
        self._rotulo(bloco_titulo, "Melodia gerada com musicpy", 9, "muted").pack(anchor="w")

        comandos = tk.Frame(rodape, bg="#090909")
        comandos.pack(side="left", expand=True)
        self.botao_play = self._botao(comandos, "▶  REPRODUZIR", self._alternar, True, 15)
        self.botao_play.pack(side="left", padx=6, pady=23)
        self._botao(comandos, "■  PARAR", self._parar, width=9).pack(side="left", padx=6)
        self._botao(comandos, "↓  EXPORTAR MIDI", self._exportar, width=16).pack(side="left", padx=6)

        self._rotulo(rodape, "4/4  •  LOOP  •  MIDI", 9, "muted").pack(side="right", padx=25)

        corpo = tk.Frame(self, bg=CORES["fundo"])
        corpo.pack(side="top", fill="both", expand=True, padx=19, pady=(0, 15))
        corpo.grid_columnconfigure(0, weight=0, minsize=245)
        corpo.grid_columnconfigure(1, weight=1)
        corpo.grid_columnconfigure(2, weight=0, minsize=285)
        corpo.grid_rowconfigure(0, weight=1)

        esquerda = tk.Frame(corpo, bg=CORES["painel"], padx=18, pady=21)
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._rotulo(esquerda, "SUA BIBLIOTECA", 10, "muted", True).pack(anchor="w")
        tk.Frame(esquerda, bg=CORES["borda"], height=1).pack(fill="x", pady=9)
        self._rotulo(esquerda, "01   Composição-base", 11, "verde", True).pack(anchor="w", pady=5)
        self._rotulo(esquerda, "02   Adaptador de tensão", 11, "muted").pack(anchor="w", pady=5)
        self._rotulo(esquerda, "03   Exportação MIDI", 11, "muted").pack(anchor="w", pady=5)
        tk.Frame(esquerda, bg=CORES["borda"], height=1).pack(fill="x", pady=16)
        self._rotulo(esquerda, "CENTRO TONAL", 9, "muted", True).pack(anchor="w", pady=(2, 5))
        cb_tom = ttk.Combobox(esquerda, textvariable=self.tom,
                              values=list(TONICAS), state="readonly", style="Escuro.TCombobox")
        cb_tom.pack(fill="x")
        cb_tom.bind("<<ComboboxSelected>>", self._selecionar)
        self._rotulo(esquerda, "ESCALAS PARA COMPARAR", 9, "muted", True).pack(anchor="w", pady=(10, 5))
        cb_escala = ttk.Combobox(esquerda, textvariable=self.escala,
                                 values=list(ESCALAS_ALTERNATIVAS), state="readonly",
                                 style="Escuro.TCombobox")
        cb_escala.pack(fill="x")
        cb_escala.bind("<<ComboboxSelected>>", self._selecionar)
        self._rotulo(esquerda, "PROGRESSÃO DE ACORDES", 9, "muted", True).pack(anchor="w", pady=(10, 5))
        cb_prog = ttk.Combobox(esquerda, textvariable=self.progressao,
                               values=list(PROGRESSOES), state="readonly", style="Escuro.TCombobox")
        cb_prog.pack(fill="x")
        cb_prog.bind("<<ComboboxSelected>>", self._selecionar)
        self._rotulo(esquerda, "SAÍDA MIDI", 9, "muted", True).pack(anchor="w", pady=(10, 5))
        self.combo_midi = ttk.Combobox(esquerda, textvariable=self.dispositivo,
                                       state="readonly", style="Escuro.TCombobox")
        self.combo_midi.pack(fill="x")
        self.combo_midi.bind("<<ComboboxSelected>>", self._selecionar)
        tk.Button(esquerda, text="↻  Atualizar dispositivos", command=self._procurar_dispositivos,
                  bg=CORES["painel"], fg=CORES["verde"], relief="flat", bd=0,
                  anchor="w", cursor="hand2").pack(anchor="w", pady=3)
        self._rotulo(esquerda, "Experimente editar MOTIVO no código.",
                     9, "muted").pack(anchor="w", pady=(12, 0))

        centro = tk.Frame(corpo, bg=CORES["painel"], padx=21, pady=16)
        centro.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        self._rotulo(centro, "EM DESTAQUE   /   DEMONSTRAÇÃO INTERATIVA", 9, "muted", True).pack(anchor="w", pady=(2, 10))
        capa = tk.Canvas(centro, height=215, bg="#006C55", highlightthickness=0)
        capa.pack(fill="x", pady=(0, 14))
        self._desenhar_capa(capa)
        self._rotulo(centro, "Uma melodia, muitos estados", 18, "texto", True).pack(anchor="w")
        self._rotulo(centro, "Quatro compassos • Harmonia e melodia reagem ao jogo", 10, "muted").pack(anchor="w", pady=(2, 15))

        self._rotulo(centro, "PROGRESSÃO HARMÔNICA", 10, "muted", True).pack(anchor="w", pady=(2, 7))
        grade = tk.Frame(centro, bg=CORES["painel"])
        grade.pack(fill="x")
        self.caixas = []
        self.nomes_acordes = []
        for i in range(4):
            caixa = tk.Frame(grade, bg=CORES["painel2"], highlightthickness=1,
                             highlightbackground=CORES["borda"], padx=8, pady=10)
            caixa.grid(row=0, column=i, padx=(0, 7), sticky="ew")
            grade.grid_columnconfigure(i, weight=1)
            self._rotulo(caixa, f"COMPASSO {i + 1}", 8, "muted", True).pack()
            nome = self._rotulo(caixa, "—", 16, "texto", True)
            nome.pack(pady=(5, 0))
            self.caixas.append(caixa)
            self.nomes_acordes.append(nome)
        self._rotulo(centro, "SEQUENCIADOR DE 16 TEMPOS", 9, "muted", True).pack(anchor="w", pady=(22, 6))
        self.sequenciador = tk.Canvas(centro, height=63, bg=CORES["painel"], highlightthickness=0)
        self.sequenciador.pack(fill="x")
        self.sequenciador.bind("<Configure>", lambda _: self._desenhar_sequenciador())
        self._rotulo(centro, "O motivo se repete; as notas e os acordes acompanham a tensão.",
                     9, "muted").pack(anchor="w", pady=(5, 0))

        direita = tk.Frame(corpo, bg=CORES["painel"], padx=18, pady=20)
        direita.grid(row=0, column=2, sticky="nsew")
        self._rotulo(direita, "CONTROLE DO JOGO", 10, "muted", True).pack(anchor="w")
        self._rotulo(direita, "TENSÃO", 20, "texto", True).pack(anchor="w", pady=(19, 0))
        self.rotulo_tensao = self._rotulo(direita, "15%", 30, "verde", True)
        self.rotulo_tensao.pack(anchor="w")
        self.slider = tk.Scale(direita, from_=0, to=100, orient="horizontal",
                               variable=self.tensao, command=self._slider,
                               showvalue=False, bg=CORES["painel"], fg="white",
                               highlightthickness=0, troughcolor=CORES["painel2"],
                               activebackground=CORES["verde"],
                               sliderrelief="flat", bd=0,
                               length=235, width=16)
        self.slider.pack(fill="x", pady=(0, 3))
        linha = tk.Frame(direita, bg=CORES["painel"])
        linha.pack(fill="x")
        self._rotulo(linha, "CALMO", 8, "muted").pack(side="left")
        self._rotulo(linha, "INTENSO", 8, "muted").pack(side="right")
        tk.Frame(direita, bg=CORES["borda"], height=1).pack(fill="x", pady=23)
        self.valores = {}
        for titulo in ["Modo harmônico", "Andamento", "Ritmo", "Compasso atual", "Acorde atual", "Tensão aplicada"]:
            f = tk.Frame(direita, bg=CORES["painel"])
            f.pack(fill="x", pady=8)
            self._rotulo(f, titulo, 10, "muted").pack(side="left")
            lbl = self._rotulo(f, "—", 10, "texto", True)
            lbl.pack(side="right")
            self.valores[titulo] = lbl

    def _desenhar_capa(self, canvas):
        """Arte abstrata original com cores semelhantes às de um player musical."""
        def pintar(_=None):
            canvas.delete("all")
            largura = max(canvas.winfo_width(), 420)
            altura = 215
            canvas.create_rectangle(0, 0, largura, altura, fill="#006C55", outline="")
            for i in range(12):
                x = largura * (0.57 + i * 0.055)
                y = 103 + (i % 3) * 13
                r = 155 - i * 7
                canvas.create_oval(x-r, y-r, x+r, y+r, outline="#20D66B", width=2)
            canvas.create_rectangle(20, 26, 58, 64, fill="#13CF7E", outline="")
            canvas.create_text(30, 103, anchor="w", text="BEAT", fill="#F2FFF6",
                               font=("Segoe UI", 40, "bold"))
            canvas.create_text(30, 147, anchor="w", text="SHIFT", fill="#F2FFF6",
                               font=("Segoe UI", 40, "bold"))
            canvas.create_text(31, 181, anchor="w", text="AN ADAPTIVE MUSIC EXPERIMENT",
                               fill="#BAF4D8", font=("Segoe UI", 10, "bold"))
        canvas.bind("<Configure>", pintar)
        pintar()

    def _desenhar_sequenciador(self):
        c = self.sequenciador
        c.delete("all")
        largura = max(c.winfo_width(), 160)
        espaco = 5
        largura_bloco = (largura - 15 * espaco - 4) / 16
        for i in range(16):
            x = 2 + i * (largura_bloco + espaco)
            fill = CORES["verde"] if i // 4 == self.progresso else CORES["painel2"]
            c.create_rectangle(x, 6, x + largura_bloco, 34, fill=fill, outline="", width=0)
            c.create_text(x + largura_bloco / 2, 50, text=str(i + 1),
                          fill=CORES["muted"], font=("Segoe UI", 8))

    def _procurar_dispositivos(self):
        try:
            self.saidas = SaidaMIDI.listar()
        except Exception as exc:
            self.saidas = []
            self._mostrar_status("Sem dispositivos MIDI")
            messagebox.showwarning("MIDI", f"Não foi possível listar as saídas MIDI:\n{exc}")
        opcoes = [f"{id}: {nome}" for id, nome in self.saidas]
        self.combo_midi["values"] = opcoes
        if opcoes:
            self.dispositivo.set(opcoes[0])
        else:
            self.dispositivo.set("Nenhuma saída MIDI detectada")
        self._selecionar()

    def _id_dispositivo(self):
        escolhido = self.dispositivo.get()
        for identificador, nome in self.saidas:
            if escolhido == f"{identificador}: {nome}":
                return identificador
        return None

    def _selecionar(self, _=None):
        self.motor.configurar(tonica=TONICAS[self.tom.get()],
                             graus=PROGRESSOES[self.progressao.get()],
                             modos=ESCALAS_ALTERNATIVAS[self.escala.get()],
                             dispositivo=self._id_dispositivo())
        self._atualizar_previa()

    def _slider(self, _=None):
        valor = round(self.tensao.get())
        self.rotulo_tensao.config(text=f"{valor}%")
        self.motor.configurar(tensao=valor)
        self._atualizar_previa()

    def _mostrar_progressao(self, tensao):
        """Atualiza os acordes sem alterar a reprodução em andamento."""
        for i in range(4):
            barra = criar_compasso(i, tensao, TONICAS[self.tom.get()],
                                  PROGRESSOES[self.progressao.get()],
                                  ESCALAS_ALTERNATIVAS[self.escala.get()])
            self.nomes_acordes[i].config(text=barra.nome_acorde)

    def _atualizar_previa(self):
        """Ao tocar, só o próximo compasso determina os acordes mostrados."""
        tensao = float(self.tensao.get())
        try:
            if self.status_atual != "tocando":
                self._mostrar_progressao(tensao)
                self.valores["Modo harmônico"].config(text=estado_musical(tensao))
                self.valores["Andamento"].config(text=f"{round(72 + 0.66 * tensao)} BPM")
                self.valores["Ritmo"].config(text="2 / 4 / 8 notas")
                self.valores["Tensão aplicada"].config(text="—")
        except Exception as exc:
            self._mostrar_status(f"Erro de composição: {exc}")

    def _mostrar_status(self, texto):
        self.selo.config(text=f"●  {texto.upper()}")

    def _alternar(self):
        if self.status_atual == "tocando":
            self.motor.alternar_pausa()
            self.status_atual = "pausado"
            self.botao_play.config(text="▶  CONTINUAR")
            self._mostrar_status("pausado")
            return
        if self._id_dispositivo() is None:
            messagebox.showwarning(
                "Sem saída MIDI",
                "Não foi encontrada uma saída MIDI.\n\n"
                "O aplicativo usa pygame.midi (não pygame.mixer). "
                "Para ouvir a trilha ao vivo, habilite um sintetizador MIDI "
                "de saída no computador.\n\n"
                "Você ainda pode usar 'Exportar MIDI' e reproduzir o arquivo "
                "em outro programa.")
            return
        self.motor.configurar(dispositivo=self._id_dispositivo())
        try:
            self.motor.iniciar()
        except Exception as exc:
            messagebox.showwarning("Reprodução", str(exc))
            return
        self.status_atual = "tocando"
        self.botao_play.config(text="Ⅱ  PAUSAR")
        self._mostrar_status("iniciando")

    def _parar(self):
        self.motor.encerrar()
        self.status_atual = "parado"
        self.botao_play.config(text="▶  REPRODUZIR")
        self._mostrar_status("parado")
        self.progresso = 0
        self._desenhar_sequenciador()
        self._atualizar_previa()

    def _exportar(self):
        caminho = filedialog.asksaveasfilename(
            parent=self, defaultextension=".mid", filetypes=[("Arquivo MIDI", "*.mid")],
            initialfile="ondula_melodia.mid", title="Exportar composição MIDI")
        if not caminho:
            return
        try:
            exportar_midi(caminho, int(self.tensao.get()), TONICAS[self.tom.get()],
                          PROGRESSOES[self.progressao.get()],
                          ESCALAS_ALTERNATIVAS[self.escala.get()])
        except Exception as exc:
            messagebox.showerror("Erro ao exportar", str(exc))
        else:
            messagebox.showinfo("Exportado", f"Composição MIDI exportada para:\n{caminho}")

    def _ler_mensagens(self):
        try:
            while True:
                tipo, payload = self.fila.get_nowait()
                if tipo == "compasso":
                    b = payload
                    self._mostrar_progressao(b.tensao)
                    self.progresso = b.numero
                    self._desenhar_sequenciador()
                    self.valores["Modo harmônico"].config(text=b.modo)
                    self.valores["Andamento"].config(text=f"{b.bpm} BPM")
                    n = len(b.melodia.notes)
                    self.valores["Ritmo"].config(text=f"{n} notas/comp.")
                    self.valores["Compasso atual"].config(text=f"{b.numero + 1} / 4")
                    self.valores["Acorde atual"].config(text=b.nome_acorde)
                    self.valores["Tensão aplicada"].config(text=f"{b.tensao:.0f}%")
                    for i, caixa in enumerate(self.caixas):
                        caixa.config(highlightbackground=(CORES["verde"] if i == b.numero else CORES["borda"]))
                elif tipo == "status":
                    self.status_atual = payload
                    self._mostrar_status(payload)
                    self.botao_play.config(text=("Ⅱ  PAUSAR" if payload == "tocando"
                                                  else "▶  CONTINUAR" if payload == "pausado"
                                                  else "▶  REPRODUZIR"))
                elif tipo == "erro":
                    messagebox.showerror("Não foi possível reproduzir MIDI", payload)
        except queue.Empty:
            pass
        self.after(70, self._ler_mensagens)

    def _sair(self):
        self.motor.encerrar()
        self.destroy()



if __name__ == "__main__":
    OndulaApp().mainloop()
