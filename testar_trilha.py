"""Pré-escuta do aluno: python testar_trilha.py --tensao 50"""
import argparse

from aluno.trilha_aluno import testar_trilha


def main():
    parser = argparse.ArgumentParser(description="Ondula | Ouça sua trilha")
    parser.add_argument("--tensao", type=int, default=50, metavar="0..100")
    parser.add_argument("--midi", type=int, metavar="ID")
    parser.add_argument("--sem-audio", action="store_true")
    args = parser.parse_args()
    try:
        testar_trilha(args.tensao, dispositivo=args.midi, sem_audio=args.sem_audio)
    except (ImportError, ValueError, RuntimeError, OSError) as erro:
        parser.exit(2, f"Não foi possível testar a trilha: {erro}\n")


if __name__ == "__main__":
    main()
