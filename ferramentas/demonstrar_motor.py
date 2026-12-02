"""Exercício didático: outro programa controla o motor sem interface gráfica.

Compara quatro situações. Rode: python exemplo_api_simples.py --sem-audio
(O teste dura alguns segundos; no jogo a tensão vem das distâncias.)
"""
import argparse
import time
from motor_musical.motor import MotorMusical


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sem-audio", action="store_true")
    args = parser.parse_args()
    motor = MotorMusical(sem_audio=args.sem_audio)
    try:
        motor.iniciar()
        for nome, nivel in [("Prado", 10), ("Floresta", 35),
                            ("Perigo", 65), ("Chefe", 100)]:
            print(f"\n{nome}: solicitando tensão {nivel}%")
            motor.definir_tensao(nivel)  # ÚNICA instrução necessária na API!
            time.sleep(5)
            estado = motor.obter_estado()
            print(f"Música: {estado.modo}, {estado.acorde}, "
                  f"{estado.bpm} BPM; tensão aplicada={estado.tensao_aplicada:.1f}%")
            if estado.erro:
                print("Erro:", estado.erro)
    finally:
        motor.encerrar(aguardar=True)


if __name__ == "__main__":
    main()
