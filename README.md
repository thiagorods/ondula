# Ondula — Música Adaptativa com Python

Oficina prática de teoria musical e programação. Você cria **melodia**, **progressão harmônica** e **escalas**; o motor musical adapta sua composição conforme a tensão do jogo.

> **Aluno:** comece em [`aluno/GUIA_DO_ALUNO.md`](aluno/GUIA_DO_ALUNO.md) e edite apenas [`aluno/trilha_aluno.py`](aluno/trilha_aluno.py).
>
> **Instrutor:** veja [`materiais/ROTEIRO_INSTRUTOR.md`](materiais/ROTEIRO_INSTRUTOR.md).

## Início rápido (Windows, Python 3.11)

Leia [`INSTALACAO_WINDOWS.md`](INSTALACAO_WINDOWS.md) para os passos a partir do GitHub.
Na raiz do projeto, com o ambiente virtual ativado:

```powershell
python diagnostico.py
python testar_trilha.py --tensao 50
python iniciar_jogo.py
```

Sem saída MIDI, faça `python testar_trilha.py --tensao 50 --sem-audio`. Isso salva o arquivo MIDI em `exports/` para abrir num reprodutor/sintetizador.

## Onde está cada parte

```text
ondula/
├── aluno/
│   ├── trilha_aluno.py           <- edite aqui
│   ├── GUIA_DO_ALUNO.md
│   └── exemplos/                <- 001...007
├── jogo/
│   └── aplicativo.py            <- calcula a tensão
├── motor_musical/
│   ├── variabilidade.py         <- MOSTRAR NA AULA
│   ├── composicao.py            <- musicpy: escala, melodia, acordes e baixo
│   ├── configuracoes.py         <- valida as escolhas
│   ├── motor.py                 <- agenda e toca os eventos
│   └── previsualizacao.py       <- testar a trilha isoladamente
├── ferramentas/                <- painel, diagnóstico, demonstrações
├── materiais/                  <- roteiro e diagrama
├── tests/                      <- testes automatizados
├── exports/                    <- arquivos MIDI gerados (não versionar)
├── requirements.txt            <- dependências Python
├── INSTALACAO_WINDOWS.md       <- instalação a partir do GitHub
├── iniciar_jogo.py             <- JOGO
├── testar_trilha.py            <- PRÉ-ESCUTA
├── diagnostico.py              <- VERIFICAÇÃO
└── abrir_painel.py             <- painel opcional
```

## Música e jogo

`aluno/trilha_aluno.py` → `motor_musical/composicao.py` + `variabilidade.py` → `motor_musical/motor.py` → `jogo/aplicativo.py`.

A seta da **tensão** vai na direção contrária: o jogo calcula tensão e chama `motor.definir_tensao(valor)`. O motor responde construindo o próximo compasso e reproduzindo seus eventos. Veja o diagrama em `materiais/`.

### Testes de tensão

```powershell
python testar_trilha.py --tensao 10
python testar_trilha.py --tensao 50
python testar_trilha.py --tensao 90
```

### Sem sintetizador MIDI

A pré-escuta sempre exporta um MIDI válido. A audição ao vivo depende de uma **saída MIDI com sintetizador** disponível no Windows. Uma porta MIDI virtual, sozinha, não produz som. Verifique as saídas com `python iniciar_jogo.py --listar-midi`. A execução sem áudio não testa o som, somente composição, exportação e interface.

### Observações técnicas

- `musicpy` define escalas, acordes e notas; `mido` serializa a exportação MIDI; `pygame.midi` reproduz eventos em tempo real.
- `numpy` e `sounddevice` são usados **nos exemplos de síntese**, não no jogo.
- `pygame` é usado no jogo e na saída MIDI. **Não instale `pygame-ce` simultaneamente** na mesma `.venv`.
- O painel de demonstração Tkinter é opcional: `python abrir_painel.py`.
- O jogo não depende de um gerador de áudio próprio; requer sintetizador MIDI para ser ouvido.
