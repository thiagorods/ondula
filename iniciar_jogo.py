"""Inicie o jogo: python iniciar_jogo.py"""
import argparse
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


def main():
    parser = argparse.ArgumentParser(description="Ondula | Jogo de música adaptativa")
    parser.add_argument("--sem-audio", action="store_true")
    parser.add_argument("--listar-midi", action="store_true")
    parser.add_argument("--midi", type=int, metavar="ID")
    args = parser.parse_args()

    from motor_musical.motor import MotorMusical, SaidaMIDI
    if args.listar_midi:
        portas = SaidaMIDI.listar()
        if not portas:
            print("Nenhuma saída MIDI encontrada. Consulte INSTALACAO_WINDOWS.md")
        for indice, nome in portas:
            print(f"{indice}: {nome}")
        return

    from jogo.aplicativo import Jogo
    motor = MotorMusical(dispositivo=args.midi, sem_audio=args.sem_audio)
    Jogo(motor).executar()


if __name__ == "__main__":
    main()
