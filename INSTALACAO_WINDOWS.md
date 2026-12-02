# Instalação da Ondula no Windows — passo a passo

Este guia prepara uma máquina para participar da oficina a partir de um repositório GitHub.

## 0. Pré-requisitos

- **Windows 10/11**.
- **Python 3.11 (64 bits)**, com o lançador `py` disponível.
- **Git for Windows** e **Visual Studio Code** instalados.
- Acesso à internet na instalação inicial; o jogo pode ser executado offline após instalar as dependências.

## 1. Clonar o repositório

O instrutor deve **criar e publicar primeiro** o repositório `ondula` na conta `thiagorods`. A URL abaixo é a prevista para esse repositório (não pressupõe que ele já esteja publicado).

No terminal **PowerShell**, entre na pasta em que deseja guardar o projeto:

```powershell
git clone https://github.com/thiagorods/ondula.git
cd ondula
code .
```

Se o repositório receber outro nome, copie a URL exata de **Code → HTTPS** na página do GitHub.

## 2. Criar um ambiente virtual

Na **raiz** do projeto:

```powershell
py -3.11 -m venv .venv
```

O ambiente será criado em `ondula/.venv/` e já está excluído pelo `.gitignore`.

**Não é necessário ativar o ambiente** se utilizar seu Python diretamente:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Esse método também evita bloqueios do PowerShell por políticas de execução de scripts. Se preferir ativar:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 3. Selecionar o interpretador no VS Code

Pressione `Ctrl + Shift + P` → **Python: Select Interpreter** → escolha o arquivo `.venv\Scripts\python.exe` dentro da pasta Ondula.

## 4. Diagnóstico

```powershell
.\.venv\Scripts\python.exe diagnostico.py
.\.venv\Scripts\python.exe iniciar_jogo.py --listar-midi
```

Se estiver usando o ambiente ativado, pode substituir o caminho acima por `python`.

## 5. Testar a trilha do aluno

```powershell
.\.venv\Scripts\python.exe testar_trilha.py --tensao 50
```

Experimente também `--tensao 10` e `--tensao 90`. As composições geradas ficam em `exports/`.

Para validar geração de MIDI **sem reproduzir áudio**:

```powershell
.\.venv\Scripts\python.exe testar_trilha.py --tensao 50 --sem-audio
```

Se não houver saída MIDI, abra o arquivo `.mid` gerado em um reprodutor MIDI/sintetizador compatível. **Um arquivo MIDI não contém som gravado**: precisa de um instrumento virtual ou sintetizador para ser ouvido.

## 6. Iniciar o jogo

```powershell
.\.venv\Scripts\python.exe iniciar_jogo.py
```

Se estiver sem sintetizador MIDI:

```powershell
.\.venv\Scripts\python.exe iniciar_jogo.py --sem-audio
```

Controles: **WASD/setas** mover, **Shift** correr, **P** pausar música, **E** exportar MIDI, **R** reiniciar, **H** ajuda, **Esc** sair.

## 7. Executar os exemplos

```powershell
.\.venv\Scripts\python.exe aluno\exemplos\001_sintese.py
.\.venv\Scripts\python.exe aluno\exemplos\002_sintese.py
.\.venv\Scripts\python.exe aluno\exemplos\003_nota.py
```

Os exemplos de síntese usam a saída de áudio comum do computador (`sounddevice`). Os exemplos com `musicpy.play()` usam o sistema de reprodução da própria biblioteca; podem exigir configuração de áudio separada do dispositivo MIDI do jogo.

## 8. Solução de problemas

**`py -3.11` não encontrado:** instale Python 3.11 e recrie a `.venv`.

**`ModuleNotFoundError`:** execute o `pip` com o Python da `.venv` e confirme o interpretador do VS Code.

**Conflito de Pygame:** recrie a `.venv` e instale apenas o `requirements.txt` desta versão; ela usa `pygame==2.6.1` (não `pygame-ce` simultaneamente).

**`data byte must be in range 0..127`:** esta versão valida notas, velocidades e instrumentos antes de gerar e enviar dados MIDI; se persistir, anote o comando e o traceback, e rode `python -m unittest discover -s tests -v`.

**Jogo executa mas não há som:** verifique as saídas com `--listar-midi`. Se nenhuma saída MIDI ligada a sintetizador estiver disponível, use o arquivo `.mid` em um programa como MuseScore ou DAW com instrumento virtual.

**A saída MIDI está ocupada:** feche o painel antes de abrir o jogo (e vice-versa).

**Falha em `sounddevice`:** verifique dispositivo padrão de áudio e drivers do Windows; a síntese é um exemplo independente, não impede o jogo.

## 9. Verificações do instrutor

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Faça **ao menos uma reprodução real em cada tipo de computador** antes da oficina. Os testes automatizados verificam a lógica e os arquivos MIDI, mas não substituem o teste acústico e de drivers do Windows.
