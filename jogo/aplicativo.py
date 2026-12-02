"""Jogo Ondula: transforma proximidade de perigos em tensão musical."""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from pathlib import Path

import pygame

from motor_musical.motor import MotorMusical

TELA_L, TELA_A = 1180, 700
MUNDO_L, MUNDO_A = 2150, 1000
FPS = 60
VELOCIDADE_JOGADOR = 220
RAIO_INIMIGO = 270              # distância em que os inimigos percebem o jogador
RAIO_PERIGO_CHEFE = 660         # aproximação da arena influencia a música
CENTRO_CHEFE = pygame.Vector2(1870, 495)

VERDE = (30, 215, 96)
VERDE_CLARO = (166, 246, 177)
CREME = (241, 247, 228)
TEXTO = (248, 250, 249)
MUTED = (165, 176, 172)
FUNDO_UI = (15, 21, 21)
AMARELO = (254, 208, 114)
VERMELHO = (255, 95, 112)


def limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


def misturar_cor(c1, c2, alpha):
    alpha = limitar(alpha, 0, 1)
    return tuple(int(a + (b - a) * alpha) for a, b in zip(c1, c2))


def texto(surface, font, mensagem, x, y, cor=TEXTO, *, centro=False):
    figura = font.render(str(mensagem), True, cor)
    area = figura.get_rect(center=(x, y)) if centro else figura.get_rect(topleft=(x, y))
    surface.blit(figura, area)
    return area


def arredondado(surface, cor, area, raio=14, borda=0, borda_cor=None):
    pygame.draw.rect(surface, cor, area, border_radius=raio)
    if borda:
        pygame.draw.rect(surface, borda_cor or cor, area, width=borda, border_radius=raio)


@dataclass
class Inimigo:
    """Inimigo simples com patrulha e perseguição por proximidade."""
    origem_x: float
    origem_y: float
    fase: float
    x: float = 0.0
    y: float = 0.0

    def __post_init__(self):
        self.x, self.y = self.origem_x, self.origem_y

    @property
    def pos(self):
        return pygame.Vector2(self.x, self.y)

    def atualizar(self, dt, tempo, jogador):
        delta = jogador - self.pos
        dist = delta.length()
        if 1 < dist < RAIO_INIMIGO:
            direcao = delta.normalize()
            self.x += direcao.x * 105 * dt
            self.y += direcao.y * 105 * dt
        else:
            alvo = pygame.Vector2(self.origem_x + 44 * math.sin(tempo * .7 + self.fase),
                                   self.origem_y + 30 * math.cos(tempo * .8 + self.fase))
            retorno = alvo - self.pos
            self.x += retorno.x * min(1, dt * 1.3)
            self.y += retorno.y * min(1, dt * 1.3)
        self.x = limitar(self.x, 700, MUNDO_L - 180)
        self.y = limitar(self.y, 200, MUNDO_A - 150)


def criar_cenario():
    """Desenha o mundo uma vez; o loop só desloca a câmera."""
    base = pygame.Surface((MUNDO_L, MUNDO_A)).convert()
    rng = random.Random(27)     # mapa repetível para todos os participantes
    base.fill((62, 111, 80))
    pygame.draw.rect(base, (32, 84, 65), (680, 0, 790, MUNDO_A))
    pygame.draw.rect(base, (49, 60, 63), (1460, 0, 690, MUNDO_A))

    pontos = [(0, 510), (400, 500), (800, 530), (1150, 490),
              (1460, 515), (1800, 495), (MUNDO_L, 500)]
    pygame.draw.lines(base, (50, 88, 68), False, pontos, 178)
    pygame.draw.lines(base, (122, 141, 100), False, pontos, 143)
    pygame.draw.lines(base, (145, 157, 120), False, pontos, 122)

    for _ in range(620):
        x = rng.randrange(MUNDO_L)
        y = rng.randrange(MUNDO_A)
        if x < 680:
            cor = rng.choice([(91, 148, 94), (118, 172, 109), (176, 198, 128)])
        elif x < 1460:
            cor = rng.choice([(45, 102, 82), (68, 120, 92), (89, 117, 89)])
        else:
            cor = rng.choice([(72, 80, 76), (87, 99, 92), (97, 98, 85)])
        pygame.draw.circle(base, cor, (x, y), rng.choice([1, 2, 3]))

    arvores = []
    for _ in range(115):
        x = rng.randrange(75, 1520)
        y = rng.randrange(75, MUNDO_A - 70)
        if abs(y - 510) < 125:
            continue
        arvores.append((x, y, rng.randrange(20, 34)))
    arvores.sort(key=lambda item: item[1])
    for x, y, r in arvores:
        tronc = (54, 71, 49)
        folhas = (31, 105, 65) if x > 650 else (46, 138, 73)
        pygame.draw.ellipse(base, (16, 56, 42), (x-r, y+r-4, 2*r, 13))
        pygame.draw.rect(base, tronc, (x-6, y-4, 12, r + 17), border_radius=4)
        pygame.draw.circle(base, misturar_cor(folhas, (10, 40, 34), .3), (x, y-8), r+4)
        pygame.draw.circle(base, folhas, (x-7, y-13), r-5)
        pygame.draw.circle(base, misturar_cor(folhas, (122, 195, 108), .35), (x+5, y-20), r-9)

    for x in range(1515, 2120, 86):
        for y in [235, 760]:
            pygame.draw.ellipse(base, (36, 41, 43), (x-32, y+17, 75, 25))
            pygame.draw.rect(base, (99, 105, 94), (x-17, y-15, 35, 65), border_radius=5)
            pygame.draw.rect(base, (134, 137, 115), (x-23, y-23, 47, 12), border_radius=3)
    pygame.draw.circle(base, (63, 68, 62), CENTRO_CHEFE, 230)
    pygame.draw.circle(base, (80, 84, 76), CENTRO_CHEFE, 201, 3)
    pygame.draw.circle(base, (102, 91, 88), CENTRO_CHEFE, 137, 4)
    for a in range(0, 360, 30):
        rad = math.radians(a)
        x, y = (int(CENTRO_CHEFE.x+183*math.cos(rad)),
                int(CENTRO_CHEFE.y+183*math.sin(rad)))
        pygame.draw.circle(base, (161, 95, 96), (x, y), 5)

    fonte = pygame.font.SysFont("segoeui", 28, bold=True)
    texto(base, fonte, "PRADO DO AMANHECER", 105, 180, (203, 226, 177))
    texto(base, fonte, "FLORESTA DA SOMBRA", 870, 180, (166, 201, 170))
    texto(base, fonte, "TEMPLO DO GUARDIÃO", 1540, 135, (192, 169, 168))
    return base


class Jogo:
    def __init__(self, motor: MotorMusical):
        self.motor = motor
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("Ondula — O Eco da Floresta | Música Adaptativa")
        self.tela = pygame.display.set_mode((TELA_L, TELA_A))
        self.relogio = pygame.time.Clock()
        self.f_peq = pygame.font.SysFont("segoeui", 15)
        self.f_med = pygame.font.SysFont("segoeui", 19, bold=True)
        self.f_grande = pygame.font.SysFont("segoeui", 35, bold=True)
        self.f_titulo = pygame.font.SysFont("segoeui", 24, bold=True)
        self.cenario = criar_cenario()
        self.ajuda = True
        self.mensagem = ("Explore o mapa: aproxime-se dos inimigos e do templo.", 5.5)
        self.tempo_total = 0.0
        self.reiniciar()

    def reiniciar(self):
        self.jogador = pygame.Vector2(190, 505)
        self.vida = 5
        self.imunidade = 0
        self.impulso_tensao = 0.0
        self.tensao_visual = 8.0
        self.inimigos = [Inimigo(910, 494, 0.5), Inimigo(1080, 620, 2.0),
                         Inimigo(1290, 435, 4.0), Inimigo(1560, 570, 6.0)]
        self.visitou_chefe = False
        self.motor.definir_tensao(8)

    def zona(self):
        if self.jogador.x < 690:
            return "PRADO SERENO", (163, 233, 148)
        if self.jogador.x < 1440:
            return "FLORESTA SOMBRIA", (242, 207, 117)
        return "TERRAS DO GUARDIÃO", (253, 126, 137)

    def calcular_tensao(self):
        """É AQUI que o jogo produz um valor externo para o motor musical.

        1) Tensão-base: bioma onde o jogador está.
        2) Inimigos: quanto menor a distância, maior a tensão.
        3) Chefe: aproximar-se da arena aumenta a tensão até ~100.
        4) Dano recente: causa pico transitório, decaindo gradualmente.
        """
        base = 8 if self.jogador.x < 690 else 22 if self.jogador.x < 1440 else 34
        per_inimigo = []
        for inimigo in self.inimigos:
            dist = self.jogador.distance_to(inimigo.pos)
            per_inimigo.append(85 * limitar(1 - dist / RAIO_INIMIGO, 0, 1))
        ameaca_inimigos = max(per_inimigo, default=0.0)

        distancia_chefe = self.jogador.distance_to(CENTRO_CHEFE)
        perigo_chefe = 100 * limitar((RAIO_PERIGO_CHEFE - distancia_chefe)
                                      / (RAIO_PERIGO_CHEFE - 130), 0, 1)
        return limitar(max(base, ameaca_inimigos, perigo_chefe, self.impulso_tensao), 0, 100)

    def _mover_jogador(self, dt):
        teclas = pygame.key.get_pressed()
        direcao = pygame.Vector2(int(teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) -
                                 int(teclas[pygame.K_a] or teclas[pygame.K_LEFT]),
                                 int(teclas[pygame.K_s] or teclas[pygame.K_DOWN]) -
                                 int(teclas[pygame.K_w] or teclas[pygame.K_UP]))
        if direcao.length_squared():
            direcao = direcao.normalize()
            correndo = teclas[pygame.K_LSHIFT] or teclas[pygame.K_RSHIFT]
            v = VELOCIDADE_JOGADOR * (1.55 if correndo else 1)
            self.jogador += direcao * v * dt
        self.jogador.x = limitar(self.jogador.x, 32, MUNDO_L - 34)
        self.jogador.y = limitar(self.jogador.y, 80, MUNDO_A - 55)

    def atualizar(self, dt):
        self.tempo_total += dt
        self._mover_jogador(dt)
        self.imunidade = max(0, self.imunidade - dt)
        self.impulso_tensao = max(0, self.impulso_tensao - 30*dt)
        for inimigo in self.inimigos:
            inimigo.atualizar(dt, self.tempo_total, self.jogador)
            if self.imunidade <= 0 and self.jogador.distance_to(inimigo.pos) < 31:
                self.vida -= 1
                self.imunidade = 1.5
                self.impulso_tensao = 95
                repulsao = self.jogador - inimigo.pos
                self.jogador += (repulsao.normalize() * 55 if repulsao.length_squared() else (0, 0))
                self.mensagem = ("Cuidado! A ameaça faz a tensão musical subir.", 3)
                if self.vida <= 0:
                    self.reiniciar()
                    self.mensagem = ("Você voltou ao prado. Observe a música relaxando.", 4)
                    break
        if not self.visitou_chefe and self.jogador.distance_to(CENTRO_CHEFE) < 220:
            self.visitou_chefe = True
            self.mensagem = ("Você chegou ao templo! A música atingiu o auge.", 5)
        alvo = self.calcular_tensao()
        self.tensao_visual += (alvo - self.tensao_visual) * min(1, dt*2.5)
        self.motor.definir_tensao(self.tensao_visual)
        mensagem, tempo = self.mensagem
        self.mensagem = (mensagem, max(0, tempo - dt))

    def camara(self):
        return (round(limitar(self.jogador.x - TELA_L/2, 0, MUNDO_L - TELA_L)),
                round(limitar(self.jogador.y - TELA_A/2, 0, MUNDO_A - TELA_A)))

    def desenhar_inimigos(self, cx, cy):
        for inimigo in self.inimigos:
            x, y = round(inimigo.x - cx), round(inimigo.y - cy)
            if not (-80 < x < TELA_L+80 and -80 < y < TELA_A+80):
                continue
            raio = 30 + 3 * math.sin(self.tempo_total*5+inimigo.fase)
            pygame.draw.ellipse(self.tela, (33, 47, 47), (x-26, y+12, 52, 13))
            pygame.draw.circle(self.tela, (255, 123, 113), (x, y), round(raio))
            pygame.draw.circle(self.tela, (154, 61, 76), (x-5, y-7), 13)
            pygame.draw.circle(self.tela, (33, 36, 38), (x-9, y-4), 3)
            pygame.draw.circle(self.tela, (33, 36, 38), (x+6, y-4), 3)
            pygame.draw.arc(self.tela, (64, 31, 33), (x-9,y-1,18,16), 0,math.pi,2)

    def desenhar_chefe(self, cx, cy):
        x, y = round(CENTRO_CHEFE.x-cx), round(CENTRO_CHEFE.y-cy)
        if -270 < x < TELA_L+270 and -270 < y < TELA_A+270:
            r = 120 + int(6*math.sin(self.tempo_total*2))
            pygame.draw.circle(self.tela, (163, 65, 70), (x, y), r, 3)
            pygame.draw.circle(self.tela, (85, 42, 58), (x, y), 67)
            pygame.draw.circle(self.tela, (214, 90, 103), (x, y), 49)
            pygame.draw.circle(self.tela, (39, 28, 43), (x, y), 35)
            pygame.draw.circle(self.tela, (245, 164, 147), (x, y), 23, 3)
            pygame.draw.polygon(self.tela, (241, 133, 134),
                                [(x-13,y-10),(x+13,y-10),(x+23,y+15),(x,y+27),(x-23,y+15)])
            texto(self.tela, self.f_med, "GUARDIÃO", x, y-110, (255,173,179), centro=True)

    def desenhar_jogador(self, cx, cy):
        x, y = round(self.jogador.x-cx), round(self.jogador.y-cy)
        pygame.draw.ellipse(self.tela, (31, 56, 50), (x-19, y+20, 38, 10))
        pisca = self.imunidade > 0 and int(self.tempo_total*12)%2 == 0
        cor = (255, 244, 177) if pisca else (154, 255, 191)
        pygame.draw.rect(self.tela, (21, 72, 57), (x-13, y+5, 26, 23), border_radius=8)
        pygame.draw.circle(self.tela, cor, (x, y-4), 17)
        pygame.draw.rect(self.tela, (28, 93, 64), (x-19,y-20,38,13), border_radius=6)
        pygame.draw.circle(self.tela, (26, 59, 51), (x-5,y-5), 2)
        pygame.draw.circle(self.tela, (26, 59, 51), (x+6,y-5), 2)

    def hud(self):
        estado = self.motor.obter_estado()
        top = pygame.Surface((TELA_L, 105), pygame.SRCALPHA)
        top.fill((10, 18, 19, 242))
        self.tela.blit(top, (0,0))
        texto(self.tela, self.f_titulo, "◉ ONDULA", 27, 17, VERDE)
        texto(self.tela, self.f_peq, "O ECO DA FLORESTA  /  JOGO + COMPOSIÇÃO MUSICPY", 27, 55, MUTED)
        zona, cor = self.zona()
        texto(self.tela, self.f_med, zona, 760, 18, cor)
        cor_vida = AMARELO if self.vida < 3 else VERDE_CLARO
        texto(self.tela, self.f_peq, f"VIDA   {'♥ ' * self.vida}", 760, 52, cor_vida)

        rodape = pygame.Surface((TELA_L, 158), pygame.SRCALPHA)
        rodape.fill((10, 17, 19, 243))
        self.tela.blit(rodape, (0, TELA_A-158))
        pygame.draw.line(self.tela, (40, 60, 58), (0, TELA_A-158),(TELA_L,TELA_A-158),1)
        texto(self.tela, self.f_peq, "TENSÃO DO JOGO", 30, TELA_A-142, MUTED)
        texto(self.tela, self.f_grande, f"{self.tensao_visual:02.0f}%", 30, TELA_A-113,
              VERDE if self.tensao_visual < 32 else AMARELO if self.tensao_visual < 68 else VERMELHO)
        pygame.draw.rect(self.tela, (51, 64, 62), (31,TELA_A-60, 282, 11), border_radius=6)
        pygame.draw.rect(self.tela, (30, 215, 96),
                         (31,TELA_A-60, round(282*self.tensao_visual/100),11), border_radius=6)
        texto(self.tela, self.f_peq, f"alvo do motor  {estado.tensao_alvo:.0f}%",31,TELA_A-38,MUTED)
        pygame.draw.line(self.tela, (42, 56, 56), (341,TELA_A-137),(341,TELA_A-27),2)

        info = [("MODO / HARMONIA",estado.modo),
                ("ACORDE",estado.acorde),
                ("ANDAMENTO",f"{estado.bpm} BPM"),
                ("COMPASSO",f"{estado.compasso+1} / 4")]
        for i, (rotulo, valor) in enumerate(info):
            x = 372+i*189
            texto(self.tela, self.f_peq, rotulo, x, TELA_A-139, MUTED)
            texto(self.tela, self.f_med, valor, x, TELA_A-111,
                  VERDE_CLARO if i == 0 else TEXTO)
        texto(self.tela, self.f_peq,
              f"Tensão aplicada à música: {estado.tensao_aplicada:.0f}% | {estado.qtd_notas} notas/compasso",
              372, TELA_A-65, MUTED)
        midi_descricao = ("MIDI ATIVO" if estado.saida not in ("Aguardando", "")
                          and not estado.saida.startswith("Sem áudio") else
                          "SEM SAÍDA MIDI · JOGO FUNCIONA EM SILÊNCIO")
        cor_midi = VERDE if midi_descricao == "MIDI ATIVO" else AMARELO
        texto(self.tela, self.f_peq, midi_descricao, 372, TELA_A-39, cor_midi)

        if self.mensagem[1] > 0:
            retangulo = pygame.Rect(275, 119, 620, 45)
            arredondado(self.tela, (15,33,32),retangulo,13,1,(58,115,85))
            texto(self.tela, self.f_peq,self.mensagem[0],585,141,CREME,centro=True)

        px, py, pw = TELA_L-280, 115, 250
        pygame.draw.line(self.tela, (50,90,70), (px,py),(px+pw,py),7)
        pygame.draw.line(self.tela, (95,92,91), (px+pw*.67,py),(px+pw,py),7)
        pygame.draw.circle(self.tela, (255,127,136), (px+pw*CENTRO_CHEFE.x/MUNDO_L,py),5)
        pygame.draw.circle(self.tela, VERDE, (round(px+pw*self.jogador.x/MUNDO_L),py),7)
        texto(self.tela, self.f_peq, "prado", px, py+12, MUTED)
        texto(self.tela, self.f_peq, "templo", px+pw-48, py+12, MUTED)

        if estado.status == "erro":
            arredondado(self.tela,(100,32,40),(125,188,930,56),9)
            texto(self.tela,self.f_peq,"Erro de composição: "+estado.erro[:105],141,202,TEXTO)

    def desenhar_ajuda(self):
        if not self.ajuda:
            return
        x, y, w, h = 24, 200, 330, 195
        painel = pygame.Surface((w,h), pygame.SRCALPHA)
        painel.fill((10, 24, 24, 223))
        self.tela.blit(painel,(x,y))
        pygame.draw.rect(self.tela,(73,124,97),(x,y,w,h),1,border_radius=7)
        texto(self.tela,self.f_med,"CONTROLES",x+17,y+14,VERDE)
        linhas = ["WASD / setas   mover personagem",
                  "SHIFT             correr",
                  "P                     pausar música",
                  "E                     exportar MIDI",
                  "R                     recomeçar",
                  "H                     ocultar ajuda",
                  "ESC                 sair"]
        for i, linha in enumerate(linhas):
            texto(self.tela,self.f_peq,linha,x+18,y+47+i*20,MUTED)

    def desenhar(self):
        cx, cy = self.camara()
        self.tela.blit(self.cenario, (-cx,-cy))
        self.desenhar_chefe(cx,cy)
        self.desenhar_inimigos(cx,cy)
        self.desenhar_jogador(cx,cy)
        self.hud()
        self.desenhar_ajuda()
        pygame.display.flip()

    def exportar_midi(self):
        pasta = Path(__file__).resolve().parents[1] / "exports"
        pasta.mkdir(exist_ok=True)
        caminho = pasta / f"ondula_tensao_{round(self.tensao_visual)}.mid"
        try:
            self.motor.exportar(str(caminho))
        except Exception as exc:
            self.mensagem = (f"Não foi possível exportar: {str(exc)[:75]}", 5)
        else:
            self.mensagem = (f"MIDI exportado: exports/{caminho.name}", 5)

    def executar(self):
        rodando = True
        try:
            self.motor.iniciar()
            while rodando:
                dt = min(self.relogio.tick(FPS)/1000, 0.04)
                for evento in pygame.event.get():
                    if evento.type == pygame.QUIT:
                        rodando = False
                    elif evento.type == pygame.KEYDOWN:
                        if evento.key == pygame.K_ESCAPE:
                            rodando = False
                        elif evento.key == pygame.K_h:
                            self.ajuda = not self.ajuda
                        elif evento.key == pygame.K_p:
                            self.motor.alternar_pausa()
                        elif evento.key == pygame.K_r:
                            self.reiniciar()
                        elif evento.key == pygame.K_e:
                            self.exportar_midi()
                self.atualizar(dt)
                self.desenhar()
        finally:
            self.motor.encerrar(aguardar=True)
            pygame.display.quit()
            pygame.font.quit()
            try:
                pygame.midi.quit()
            except Exception:
                pass
