# Ondula | Guia do aluno

## Seu objetivo

Você é responsável pela **composição** da trilha de um jogo. O motor musical adapta o que você compõe conforme a tensão do personagem.

**Edite apenas:** [`trilha_aluno.py`](trilha_aluno.py). Não é necessário modificar o jogo ou o motor.

## Conceito de graus

Os índices vão de **0 a 6**. Em **Dó maior**:

| Índice | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Nota | C | D | E | F | G | A | B |

Em **Dó menor natural**, os índices correspondem a C, D, E♭, F, G, A♭ e B♭. O motivo por graus é o mesmo; a escala transforma as notas.

## 1. Crie uma melodia

Edite `criar_melodia()`. São **quatro frases**, uma para cada compasso, e cada frase contém quatro graus.

```python
def criar_melodia():
    return [
        [0, 1, 2, 4],   # Ascendente
        [5, 4, 2, 0],   # Descendente
        [0, 4, 2, 4],   # Saltos e repetição
        [4, 2, 1, 0],   # Finalização
    ]
```

Outras ideias: repetir um grau, inverter a ordem, variar a última nota, criar uma frase-resposta para a anterior. Em tensão alta o motor insere um grau seguinte entre notas-base; em tensão baixa toca apenas a primeira e a terceira nota-base de cada frase.

## 2. Escolha uma progressão de acordes

Cada número representa o **grau do acorde** da escala. Escolha quatro acordes:

| Progressão | Índices | Interpretação possível, em modo maior |
|---|---|---|
| I–IV–V–I | `[0,3,4,0]` | Saída, expectativa e conclusão |
| I–vi–IV–V | `[0,5,3,4]` | Afastamento e expectativa; o V pede retorno |
| I–V–vi–IV | `[0,4,5,3]` | Surpresa e continuidade; sem conclusão forte a cada ciclo |
| vi–IV–I–V | `[5,3,0,4]` | Introspecção, repouso passageiro e busca |
| vi–IV–ii–iii | `[5,3,1,2]` | Distanciamento sem conclusão tonal clara |
| vi–ii–V–I | `[5,1,4,0]` | Desenvolvimento seguido de chegada |

As descrições não são emoções garantidas: melodia, andamento, ritmo e contexto também influenciam a percepção.

```python
def escolher_progressao():
    return [0, 4, 5, 3]
```

## 3. Escolha escalas

Comece por `("major", "minor")`: escala maior para situações calmas e menor natural para alta tensão. Na região intermediária o motor intercala modos entre compassos.

Alternativas: `("major", "dorian")` e `("major", "harmonic minor")`.

```python
def escolher_escalas():
    return ("major", "minor")
```

## 4. Opcional: escolha instrumentos

Os códigos de General MIDI ficam entre 0 e 127.

| ID | Instrumento |
|---:|---|
| 0 | Piano acústico |
| 10 | Caixa de música |
| 24 | Violão nylon |
| 32 | Contrabaixo acústico |
| 40 | Violino |
| 48 | Conjunto de cordas |
| 73 | Flauta |

```python
def escolher_instrumentos():
    return {"Melodia": 0, "Harmonia": 48, "Baixo": 32}
```

O timbre real depende do sintetizador utilizado.

## 5. Escute sua música

Execute estes comandos na **raiz do repositório**, com a `.venv` ativa:

```powershell
python testar_trilha.py --tensao 10
python testar_trilha.py --tensao 50
python testar_trilha.py --tensao 90
```

Você também pode abrir `aluno/trilha_aluno.py` no VS Code e clicar em **Run Python File** para ouvir a pré-escuta padrão (tensão 50), desde que tenha selecionado o Python da `.venv`.

Se não houver saída MIDI, use `python testar_trilha.py --tensao 50 --sem-audio` e abra o arquivo gerado em `exports/` em um reprodutor MIDI.

## 6. Ouça sua música dentro do jogo

```powershell
python iniciar_jogo.py
```

Jogue e observe como o mesmo motivo reage a diferentes estados de tensão. A alteração da música acontece **nos limites entre compassos**, não a cada quadro do jogo.

## 7. Explore os exemplos

A pasta [`exemplos/`](exemplos/) contém demonstrações progressivas:

- `001_sintese.py`: frequência e amplitude de uma onda
- `002_sintese.py`: soma de ondas (síntese aditiva)
- `003_nota.py`: nota musical
- `004_melodia.py`: notas no tempo e `interval`
- `005_escala.py`: maior x menor
- `006_acorde.py`: notas simultâneas
- `007_harmonia.py`: sequência de acordes

**Desafio opcional:** explore a função `criar_ritmo()` em `motor_musical/variabilidade.py`. Ela escolhe duas, quatro ou oito notas conforme a tensão.
