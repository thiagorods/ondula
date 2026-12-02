# Publicar a Ondula no GitHub (instrutor)

1. Entre em [github.com/thiagorods](https://github.com/thiagorods) e crie um repositório **novo e vazio**, por exemplo, `ondula`.
2. Extraia o projeto e abra no VS Code a pasta `ondula/` que contém `README.md` e `requirements.txt`.
3. No terminal dessa pasta, execute:

```powershell
git init
git branch -M main
git add .
git commit -m "Preparar Ondula para oficina"
git remote add origin https://github.com/thiagorods/ondula.git
git push -u origin main
```

Caso o nome real do repositório seja diferente, substitua a URL no comando `git remote add` e também no arquivo [`INSTALACAO_WINDOWS.md`](../INSTALACAO_WINDOWS.md).

**Atenção:** o arquivo `.gitignore` exclui `.venv/`, `__pycache__/`, `.mid` e `.wav`; não faça commit do ambiente virtual. Cada máquina o criará localmente seguindo o guia de instalação.

Na aula, cada participante pode executar `git clone https://github.com/thiagorods/ondula.git` depois que o repositório estiver publicado.
