"""Verificações para executar antes da oficina."""
from __future__ import annotations
import importlib.util


def verificar():
    print("=== Verificação de ambiente Ondula ===")
    faltando = []
    for modulo, pacote in [("musicpy", "musicpy"), ("pygame", "pygame"),
                            ("numpy", "numpy"), ("sounddevice", "sounddevice"),
                            ("mido", "mido")]:
        if importlib.util.find_spec(modulo) is None:
            print(f"[FALTA] {modulo}: instale {pacote}")
            faltando.append(pacote)
        else:
            print(f"[OK] {modulo} instalado")
    if faltando:
        print("\nInstale as dependências com: python -m pip install -r requirements.txt")
    try:
        from motor_musical.configuracoes import (MOTIVO, PROGRESSAO_ALUNO,
                                              ESCALAS_ALUNO, INSTRUMENTOS)
        print("[OK] Configuração do aluno validada:")
        print("     motivos:", MOTIVO)
        print("     progressão:", PROGRESSAO_ALUNO)
        print("     escalas:", ESCALAS_ALUNO)
        print("     instrumentos:", INSTRUMENTOS)
    except Exception as exc:
        print(f"[ERRO] aluno/trilha_aluno.py: {exc}")
        return 2
    if not faltando:
        try:
            from motor_musical.composicao import criar_compasso
            from motor_musical.configuracoes import TONICA_ALUNO
            compasso = criar_compasso(0, 50, TONICA_ALUNO,
                                     PROGRESSAO_ALUNO, ESCALAS_ALUNO)
            print(f"[OK] Musicpy construiu o compasso (acorde: {compasso.nome_acorde}).")
        except Exception as exc:
            print(f"[ERRO] Não foi possível compor: {exc}")
            return 2
        try:
            from motor_musical.motor import SaidaMIDI
            portas = SaidaMIDI.listar()
            if portas:
                for indice, nome in portas:
                    print(f"[OK] MIDI {indice}: {nome}")
            else:
                print("[AVISO] Nenhuma saída MIDI: jogo funcionará sem som.")
                print("         Teste .mid exportados em um sintetizador externo.")
        except Exception as exc:
            print(f"[AVISO] Não foi possível listar saídas MIDI: {exc}")
    print("\nDiagnóstico encerrado. A saída MIDI não foi testada acusticamente.")
    return 2 if faltando else 0


if __name__ == "__main__":
    raise SystemExit(verificar())
