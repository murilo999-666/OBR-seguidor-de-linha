"""Robô 5 - Inicial (ESP32-S3 + TB6612FNG + 2 N20 12 V 200 rpm).

Gera as peças para imprimir, a montagem, as conferências, o modelo do simulador
e as imagens.

    python gerar_robo5.py            tudo, versão com a roda boba (sai em 3d/ e imagens/)
    python gerar_robo5.py --rapido   só STL, GLB, conferências e simulador
    python gerar_robo5.py --patim    a versão com o patim (cabeça de parafuso) no lugar da roda boba:
                                     sai inteira em versao-patim/3d e versao-patim/imagens
    python gerar_robo5.py --protoboard  o PROTÓTIPO: 2 protoboards de 400 furos num andar em cima
                                     das baterias (no lugar da placa ilhada e da alça); sai em
                                     prototipo-protoboard/3d e prototipo-protoboard/imagens

Arranjo (referencial: mm, X para a direita, Y para a frente, Z para cima, chão em
Z = 0, ORIGEM NO MEIO DO EIXO DAS RODAS):

  Andar de baixo (placa base, z = 26,8 a 29,8)
    - por baixo: os 2 N20 no eixo (y = 0) e o BLOCO DE SENSORES na frente.
    - apoio da frente: a RODA BOBA (rodízio giratório de 1" dos kits 2WD), presa EM CIMA
      da ponta da base (ela tem ~33 mm de altura e o eixo das rodas fica a 21,5), com o
      garfo passando por um furo. A rodinha gira num círculo de ~45 mm: o bloco de
      sensores fica todo atrás dele. Com --patim, o apoio é a cabeça de um parafuso
      embaixo do bloco, e o bloco vai mais para a frente.
    - por cima: placa ilhada (ESP32-S3, TB6612, MPU6050, regulador) e os suportes
      dos 2 ultrassons (frente e lado direito).
  Andar de cima (tampo, z = 53 a 56): as 5 baterias 18650 (3S + 2S), a chave, o
  botão e a alça. As baterias são ~45 % da massa: elas decidem o centro de massa,
  e no tampo dá para tirar as células para carregar sem desmontar nada. O tampo
  também cobre a eletrônica de cima (regra p. 14).

Bloco de sensores (R5-03) = encaixe inteiriço, SEM parafuso em sensor: cada placa
de TCRT5000 entra com uma ponta embaixo de uma trava fixa (lado esquerdo) e é
empurrada para baixo até a lingueta flexível do lado direito estalar. A lingueta é
um pedaço da parede solto em três lados, em pé desde a mesa da impressora: ela
dobra no plano das camadas (como uma régua deitada), que é o jeito de um clipe de
PLA não quebrar. Os 2 TCS34725 entram do mesmo jeito. Para tirar: empurre a
lingueta para fora com uma chave de fenda pequena (ou empurre o sensor por baixo).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "05-comum"))

from cad import componentes as C          # noqa: E402
from cad import pecas_comuns as P         # noqa: E402
from cad.componentes import COR, Comp, Solido   # noqa: E402
from cad.geo import (caixa, cilindro, cilindro_base, extrudar_perfil, matriz,  # noqa: E402
                     menos, placa_arred, rasgo, uniao)
from cad.montagem import Montagem         # noqa: E402

# =============================================================== PARÂMETROS
COR_R5 = "#0ca678"          # verde-água (PLA)

# ---- rodas e motores
R_RODA, L_RODA = 21.5, 19.0          # roda 43 mm (largura CONFERIR)
N20_COMP = 26.5                      # caixa + motor, sem o eixo
X_FACE_N20 = 56.0                    # face de saída da caixa (lado da roda)
FOLGA_RODA = 1.5
Z_EIXO = R_RODA
Y_EIXO = 0.0                         # origem no eixo: o raio de giro sai direto
Z_BASE = Z_EIXO + 5.0 + 0.3          # fundo da placa base: topo do N20 + folga
E_PLACA = 3.0
Z_BASE_TOPO = Z_BASE + E_PLACA

# ---- placa base
LARG_BASE = 108.0                    # x = ±54 (as rodas começam em ±57,5)
Y_BASE = (-52.0, 88.0)               # atrás: 52 mm do eixo, a 26,8 mm do chão = 27° de saída
R_GIRO_MAX = 99.0                    # tudo a menos de 99 mm do eixo (menos a ponta da roda boba): gira a 100 mm da parede

# ---- apoio da frente
# "roda_boba": o rodízio giratório de 1" dos kits de chassi 2WD, que vocês já têm. "patim": a
# cabeça de um parafuso embaixo do bloco (a primeira versão: python gerar_robo5.py --patim).
APOIO = "patim" if "--patim" in sys.argv else "roda_boba"
RODA_BOBA = APOIO == "roda_boba"
# Onde cada versão sai. A roda boba fica nos lugares de sempre (3d/ e ../imagens): o simulador
# (07-simulador) e o gerar_documentos/gerar_site (05-comum) leem dali. O patim sai inteiro em
# ../versao-patim (3d/imprimir, 3d/montagem, 3d/simulacao, 3d/conferencia.json e imagens/).
SAIDA = AQUI if RODA_BOBA else os.path.normpath(os.path.join(AQUI, "..", "versao-patim", "3d"))
NOME_SAIDA = "robo5" if RODA_BOBA else "robo5_patim"
# Protótipo com protoboard: a eletrônica sai da placa ilhada e vai para 2 protoboards num andar em
# cima das baterias. As peças do robô são as mesmas; só entram o andar (R5-11) e os pilares (R5-12).
PROTOBOARD = "--protoboard" in sys.argv
if PROTOBOARD:
    SAIDA = os.path.normpath(os.path.join(AQUI, "..", "prototipo-protoboard", "3d") if RODA_BOBA else
                             os.path.join(AQUI, "..", "versao-patim", "prototipo-protoboard", "3d"))
    NOME_SAIDA += "_protoboard"
# Medidas de anúncio (nenhum fabricante dá desenho): Makerfabs "Universal Caster Wheel" (rodinha
# Ø24 x 13, altura 32, chapa 38 x 32 de aço 1,2 mm, furos Ø4 a 30 x 24, ~40 g, 10 kg); Yahboom 1"
# (altura 33,5, chapa 38 x 33, furos Ø4,7 a 29 x 23); Electrokit 25 mm (Ø25,4 x 12,7, chapa
# 38 x 32 x 1,3, furos Ø4,2 a 30 x 24, altura 35). MEDIR a de vocês (3d/LEIA-ME.md).
RB_D_RODA, RB_L_RODA = 25.0, 12.7    # rodinha de nylon/PP
RB_ALTURA = 33.5                     # do chão ao topo da chapa (anúncios: 32 a 35). Muda só o calço R5-10
RB_CHAPA = (38.0, 32.0, 1.3)         # chapa de fixação: 38 em x, 32 em y, espessura
RB_FUROS = (30.0, 24.0)              # entre os centros dos 4 furos (há versão com 29 x 23)
RB_DESVIO = 9.0                      # do eixo de giro ao eixo da rodinha: nenhum anúncio dá (MEDIR)
RB_D_PISTA = 24.0                    # rolamento de esferas embaixo da chapa
RB_MASSA = (14.0, 20.0, 6.0)         # chapa + pista de cima, garfo + pista de baixo + eixo, rodinha (~40 g)
RB_FURO_BASE = 31.0                  # furo na base e no calço: a pista de baixo e o alto do garfo giram aqui
RB_FOLGA = 1.5                       # entre o círculo da rodinha girando e o bloco
# raio do círculo que a rodinha varre quando o garfo gira (canto da banda de rodagem)
RB_RAIO_GIRO = math.hypot(RB_DESVIO + RB_D_RODA / 2, RB_L_RODA / 2)      # 22,4 mm
Y_RB = 90.0                          # eixo de giro; andando para a frente a rodinha encosta atrás dele (81)
Y_NARIZ = Y_RB + RB_CHAPA[1] / 2 + 2.0   # ponta da língua da base que segura a roda boba

# ---- bloco de sensores (MEDIR os módulos com paquímetro antes de imprimir!)
PCB_TCRT = (14.0, 32.0, 1.6)         # placa do TCRT5000: largura (x), comprimento (y), espessura
TCRT_BORDA = 5.0                     # do centro do sensor até a borda da placa do lado dele
TCRT_CORPO = (10.2, 5.8, 7.0)        # corpo do TCRT5000 (datasheet Vishay)
PCB_TCS = (20.4, 20.4, 1.6)          # placa do TCS34725
FOLGA_PCB = 0.2                      # folga de cada lado da placa no bolso
E_PAR = 1.2                          # parede entre bolsos (3 linhas de 0,4)
N_IR = 5
PASSO_IR = PCB_TCRT[0] + 2 * FOLGA_PCB + E_PAR       # 15,6 mm entre sensores
X_IR = tuple(PASSO_IR * (k - (N_IR - 1) / 2) for k in range(N_IR))
if RODA_BOBA:
    # a fileira recua até a frente do bloco (placa dos TCRT + parede) ficar fora do círculo da
    # rodinha girando: 90 - 22,4 - 1,5 - 28,4 = 37,7 -> 37,5 mm
    Y_IR = math.floor(2 * (Y_RB - RB_RAIO_GIRO - RB_FOLGA - (PCB_TCRT[1] - TCRT_BORDA + FOLGA_PCB + E_PAR))) / 2
else:
    Y_IR = 62.0                      # linha dos TCRT: 62 mm à frente do eixo
# face do TCRT até o chão. O pico do TCRT5000 é a 2,5 mm, mas a 6 mm ele ainda dá ~60 % do
# pico e o contraste com a fita preta (5 %) sobra. A 4 mm o fundo do bloco ficava a 1,65 mm
# do chão: o marcador de checkpoint (disco de 2 a 5 mm, regra p. 46) prendia o bloco e, a
# 1 mm do sensor, virava "linha"; e a lombada de 10 mm de borda reta (regra: "qualquer
# formato") batia na face da frente.
Z_LEIT_IR = 6.0
# patim = cabeça abaulada de um parafuso M3 x 8 (ISO 7380) embaixo do bloco: 1 ponto de
# apoio (com as 2 rodas, 3 pontos: o robô nunca fica mancando). A cabeça encosta na
# arruela cônica R5-09 (RESSALTO_PATIM de altura) embaixo do bloco; o fundo do bloco fica a
# H_CABECA + RESSALTO_PATIM do chão. Cabeça de outra altura muda a altura dos sensores.
PATIM = (0.0, 82.0)
H_CABECA, D_CABECA = 1.65, 5.7       # ISO 7380 M3 (CONFERIR o parafuso de vocês)
RESSALTO_PATIM = 2.0
Z_FUNDO_BLOCO = H_CABECA + RESSALTO_PATIM     # 3,65 mm: disco de 3 mm passa por baixo
H_CHANFRO_FRENTE = 12.5              # a face da frente só começa a 12,5 mm (lombada de 10 mm + 2,5)
NARIZ_A_FRENTE = 3.0                 # o nariz cônico do patim passa 3 mm da face do bloco (topo a 9,45 mm)
Z_PCB_IR = Z_LEIT_IR + TCRT_CORPO[2]  # fundo da placa do TCRT (11 mm)
X_COR = 22.0                         # TCS no meio da marcação verde (linha de 19 mm: 9,5 + 12,5)
# chip do TCS até o chão. Com a roda boba, o bloco fica entre as rodas e a roda boba e passa
# por cima do centro de massa: tudo que fica atrás dele tem que passar por cima da lombada de
# 10 mm (ver bloco_sensores). O fundo da região dos TCS fica a 10,5 mm e o chip a 11,3 mm;
# mais alto, a placa do TCS bate na presilha do N20 (que desce até 14 mm do chão).
Z_LEIT_COR = 11.3 if RODA_BOBA else 8.0
Z_FUNDO_COR = 10.5                   # (roda boba) fundo da região dos TCS: só a borda de apoio da placa
Z_PCB_COR = Z_LEIT_COR + 0.8
TRAVA = 0.9                          # trava fixa: avança 0,9 mm sobre a placa
DENTE = 0.7                          # dente da lingueta
L_LINGUA = 12.0                      # comprimento da lingueta
FENDA = 0.6                          # fenda que solta a lingueta
ALIVIO = 2.0                         # rebaixo embaixo da placa (solda dos componentes)
ABA = 1.4                            # largura da borda onde a placa apoia
Z_TOPO_IR = Z_PCB_IR + PCB_TCRT[2] + 2.6
Z_TOPO_COR = Z_PCB_COR + PCB_TCS[2] + 2.6
# bolsos: os TCRT ficam virados (placa para a frente, sensor atrás) e os TCS logo atrás
Y_PCB_IR = (Y_IR - TCRT_BORDA, Y_IR - TCRT_BORDA + PCB_TCRT[1])          # 57 a 89
Y_FRENTE_BLOCO = Y_PCB_IR[1] + FOLGA_PCB + E_PAR                           # 90,4
Y_COR = Y_PCB_IR[0] - FOLGA_PCB - E_PAR - FOLGA_PCB - PCB_TCS[1] / 2       # 45,2 (17 mm atrás dos TCRT)
Y_TRAS_BLOCO = Y_COR - PCB_TCS[1] / 2 - FOLGA_PCB - E_PAR                  # 33,6
X_BLOCO_IR = X_IR[-1] + PCB_TCRT[0] / 2 + FOLGA_PCB + E_PAR                # 39,6
X_BLOCO_COR = X_COR + PCB_TCS[0] / 2 + FOLGA_PCB + E_PAR                   # 33,6
# bloco: atrás, 2 M3 x 12 de cima (rosca na orelha); na frente, a orelha fica embaixo da coluna
# da frente e 1 M3 x 25 de baixo prende os dois (orelha + base + coluna). Com parafuso de cima
# na frente, a cabeça ficava embaixo do pé da coluna.
# Com a roda boba o bloco recua e as colunas da frente ficam longe dele (y = 80): os 4 parafusos
# do bloco são M3 x 12 de cima. O de trás fica 22 mm atrás dos TCRT (e não 12): a 12 ele caía em
# cima do parafuso do suporte do ultrassom do lado.
if RODA_BOBA:
    PARAF_BLOCO_TRAS = ((-44.0, Y_IR - 22.0), (44.0, Y_IR - 22.0))
    PARAF_BLOCO_FRENTE = ((-44.0, Y_IR + 18.0), (44.0, Y_IR + 18.0))
else:
    PARAF_BLOCO_TRAS = ((-44.0, 50.0), (44.0, 50.0))
    PARAF_BLOCO_FRENTE = ((-44.0, 80.0), (44.0, 80.0))
PARAF_BLOCO = PARAF_BLOCO_TRAS + PARAF_BLOCO_FRENTE
PARAF_BLOCO_DE_CIMA = PARAF_BLOCO if RODA_BOBA else PARAF_BLOCO_TRAS
RZ_TCS = 0                           # TCS com a barra de pinos para a frente (y = Y_COR + 8,5)
Y_PINOS_TCS = Y_COR + 8.5
Y_PINOS_TCRT = Y_IR + PCB_TCRT[1] - TCRT_BORDA - 3.0                       # 86: pinos dos TCRT (na frente)
DUPONT_H = 14.0                      # altura do conector Dupont fêmea (corpo plástico)
Y_CORTE_BASE = 79.0                  # a placa base acaba aqui no meio: espaço para os conectores dos TCRT

# ---- ultrassons
Z_US = 41.5                          # centro dos transdutores do ultrassom do lado (placa de 31,5 a 51,5)
Z_US_FRENTE = 44.8                   # o da frente 3,3 mm mais alto: os fios dos TCRT dobram por baixo dele
ALT_SUP_US = 23.0                    # altura da placa do suporte (30 a 53)
Y_US_FRENTE = 83.0                   # face de trás da placa do HC-SR04 da frente
X_SUP_LADO, Y_US_LADO = 50.0, 46.0   # lado direito: face de trás do suporte em x = 50

# ---- placa ilhada 7 x 9 cm (ESP32-S3, TB6612, MPU6050, regulador)
PLACA_ILHADA = (70.0, 90.0)
PLACA_ILHADA_C = (0.0, -5.0)
FUROS_PLACA_ILHADA = [(PLACA_ILHADA_C[0] + sx * 32.0, PLACA_ILHADA_C[1] + sy * 42.0)
                      for sx in (-1, 1) for sy in (-1, 1)]
Z_PLACA_ILHADA = Z_BASE_TOPO + 4.0
POS_ESP = (-20.0, -17.6)             # USB para trás (sai pela traseira, embaixo do tampo)
POS_TB = (19.0, 25.0)
POS_MPU = (19.0, 4.0)
POS_REG = (19.0, -27.0)

# ---- tampo e baterias
Z_TAMPO = 55.0                       # 2 mm acima do que precisava a eletrônica: os TCRT subiram para 6 mm do chão e os fios deles passam embaixo do ultrassom da frente
Z_TAMPO_TOPO = Z_TAMPO + E_PLACA
BAT3 = (60.0, 77.0, 21.0)            # suporte 3x 18650 lado a lado (CONFERIR)
BAT2 = (41.0, 77.0, 21.0)            # suporte 2x 18650 lado a lado (CONFERIR)
VAO_BAT = 2.0
Y_BAT = 40.0 if RODA_BOBA else 45.0  # centro das baterias: decide o centro de massa (ver CALCULOS)
E_BANDEJA, H_BANDEJA = 1.6, 8.0
Y_TAMPO = (-76.0, 97.0)              # na frente o círculo de 99 mm corta (fica redondo)
PARAF_US_FRENTE = ((-25.0, 90.5), (25.0, 90.5))
# as da frente ficam embaixo dos suportes das baterias: em cima, parafuso de cabeça chata
# (escareada), rente ao tampo
COLUNAS_FRENTE = ((-44.0, 80.0), (44.0, 80.0)) if RODA_BOBA else PARAF_BLOCO_FRENTE
COLUNAS = [(-46.0, -46.0), (46.0, -46.0)] + list(COLUNAS_FRENTE)
POS_BOTAO = (8.0, -64.0)
POS_CHAVE = (34.0, -64.0)
FURO_CHAVE = (21.6, 15.2)            # KCD1 de 6 terminais (CONFERIR)
ALCA_LARG, ALCA_ALT, ALCA_ESP = 100.0, 40.0, 6.0
ALCA_Y = -22.0

# ---- protótipo com protoboard (--protoboard): andar em cima das baterias, no lugar da alça
PB = (82.5, 54.5, 8.5)               # protoboard de 400 furos (CONFERIR: há de 82 a 84 x 54 a 56 mm)
PB_PASSO = 2.54
PB_FOLGA = 0.6                       # de cada lado, no bolso da moldura
PB_PAREDE, PB_NERVURA, PB_ALT_PAREDE = 1.6, 1.2, 3.0
Z_ANDAR = 81.0                       # fundo do andar: 2 mm acima dos suportes das baterias (79)
E_ANDAR = 2.4
PB_BOLSO = (PB[0] + 2 * PB_FOLGA, PB[1] + 2 * PB_FOLGA)
Y_PB_A = 82.0 - PB_BOLSO[1] / 2      # centro da protoboard A (frente): bolso acaba em y = 82
Y_PB_B = Y_PB_A - PB_BOLSO[1] - PB_NERVURA     # centro da protoboard B (trás)
Z_PB_TOPO = Z_ANDAR + E_ANDAR + PB[2]
Z_MODULO_PB = Z_PB_TOPO + 2.5        # fundo da placa dos módulos: barra de pinos de 2,5 mm na protoboard
PILARES_TRAS = ((-(ALCA_LARG / 2 - ALCA_ESP / 2), ALCA_Y), (ALCA_LARG / 2 - ALCA_ESP / 2, ALCA_Y))  # furos da alça
PILAR_FRENTE = (0.0, 91.0)           # só apoia no tampo, entre os parafusos do ultrassom da frente
POS_REG_PB = (-20.0, -15.0)          # regulador no tampo, atrás das baterias, embaixo do andar
LINHAS_PB = "abcdefghij"


def furo_pb(placa, col, linha):
    """Centro do furo (x, y) da protoboard: placa "A" na frente, "B" atrás; colunas 1 a 30 da
    esquerda para a direita; linhas a-e na metade da frente, f-j na de trás (a = borda da frente).
    É o mesmo referencial do esquema (prototipo-protoboard/gerar_esquema_protoboard.py)."""
    yc = Y_PB_A if placa == "A" else Y_PB_B
    k = LINHAS_PB.index(linha)
    dy = (1.5 + (4 - k)) * PB_PASSO if k < 5 else -(1.5 + (k - 5)) * PB_PASSO
    return (col - 15.5) * PB_PASSO, yc + dy


def x_bat3():
    larg = BAT3[0] + VAO_BAT + BAT2[0]
    return -larg / 2 + BAT3[0] / 2


def x_bat2():
    larg = BAT3[0] + VAO_BAT + BAT2[0]
    return larg / 2 - BAT2[0] / 2


# ============================================================ COMPONENTES
def motor_n20_12v():
    c = C.motor_n20()
    c.nome = "Motor N20 12 V 200 rpm"
    c.fonte = "Mesmo corpo do N20 de 6 V (35 x 10 x 12 mm, RoboCore); dados de 12 V em especificacao.py: CONFERIR"
    return c


def tcrt5000_modulo():
    """Módulo TCRT5000 (sensor de linha IR + LM393), corpo com as cotas da Vishay.

    Referencial igual ao de componentes.tcrt5000_modulo (o simulador depende dele):
    origem no centro óptico, na face de baixo da placa; placa para -Y; sensor desce
    7 mm (leitura em z = -7). Placa 32 x 14 mm: MEDIR o módulo de vocês.
    """
    w, comp, e = PCB_TCRT
    bx, by, bz = TCRT_CORPO
    s = [Solido(caixa(w, comp, e, 0, -comp / 2 + TCRT_BORDA, 0), COR["pcb_azul"], "placa"),
         Solido(caixa(bx, by, bz, 0, 0, -bz), COR["preto"], "TCRT5000"),
         Solido(caixa(4.0, 5.0, 1.5, 0, -14.0, e), COR["preto"], "LM393"),
         Solido(caixa(6.5, 6.5, 4.5, 0, -7.5, e), COR["azul_servo"], "trimpot")]
    s += C._barra_pinos(4, 2.54, -3.81, -(comp - TCRT_BORDA) + 3.0, e)
    return Comp("Módulo TCRT5000", s, 3.0, "Módulo genérico 32 x 14 mm (MEDIR); corpo TCRT5000 10,2 x 5,8 x 7 (Vishay)",
                {"leitura": (0, 0, -bz)})


def bateria_3x18650():
    """Suporte 3S com três 18650 lado a lado. Referencial: centro, fundo em z = 0, células em Y."""
    sx, sy, sz = BAT3
    base = caixa(sx, sy, sz - 1.0, 0, 0, 0)
    xs = (-19.6, 0.0, 19.6)
    cav = uniao([cilindro(9.5, 66.0, (x, 0, 11.0), "y", 32) for x in xs])
    base = menos(base, [cav, caixa(sx - 3.0, 66.0, 12.0, 0, 0, 12.0)])
    s = [Solido(base, COR["preto"], "suporte")]
    for x in xs:
        s.append(Solido(cilindro(9.2, 65.0, (x, 0, 11.0), "y", 32), COR["azul_bateria"], "18650"))
    return Comp("3x 18650 + suporte 3S", s, 20.0 + 3 * 45.0,
                "Suporte típico lado a lado 77 x 60 x 21 mm, CONFERIR; célula 18650 ~45 g", {})


def protoboard_400():
    """Protoboard de 400 furos: 30 colunas (5 + 5 furos ligados, com o canal no meio) e 2 trilhas
    de alimentação em cada borda comprida (25 furos). Referencial: centro, fundo em z = 0,
    comprimento em X. Trilha de fora = + (linha vermelha), de dentro = - (linha azul)."""
    sx, sy, sz = PB
    furos = [caixa(sx - 6.0, 2.0, 1.2, 0, 0, sz - 1.0)]          # canal do meio
    for col in range(1, 31):
        for k in range(10):
            x, y = furo_pb("A", col, LINHAS_PB[k])
            furos.append(caixa(1.0, 1.0, 1.5, x, y - Y_PB_A, sz - 1.4))
    for i in range(30):
        if i % 6 == 5:
            continue
        for y in (19.05, 21.59):
            for sg in (-1, 1):
                furos.append(caixa(1.0, 1.0, 1.5, (i - 14.5) * PB_PASSO, sg * y, sz - 1.4))
    s = [Solido(menos(caixa(sx, sy, sz, 0, 0, 0), furos), COR["branco"], "protoboard")]
    for sg in (-1, 1):
        s.append(Solido(caixa(sx - 8.0, 0.5, 0.2, 0, sg * 23.4, sz), COR["vermelho"], "linha +"))
        s.append(Solido(caixa(sx - 8.0, 0.5, 0.2, 0, sg * 17.2, sz), COR["azul_servo"], "linha -"))
    return Comp("Protoboard 400 furos", s, 25.0, "Protoboard de 400 furos ~82,5 x 54,5 x 8,5 mm: CONFERIR", {})


def andar_protoboard():
    """R5-11 (só no protótipo). Andar das protoboards: moldura para 2 protoboards de 400 furos em
    cima das baterias. Preso por cima nos 2 pilares de trás (que usam os furos da alça) e no da
    frente (que só apoia no tampo). Face de baixo na mesa, sem suporte."""
    bx, by = PB_BOLSO
    y0 = Y_PB_B - by / 2 - PB_PAREDE
    y1 = Y_PB_A + by / 2 + PB_PAREDE
    xm = bx / 2 + PB_PAREDE
    z0, z1 = Z_ANDAR, Z_ANDAR + E_ANDAR
    xo = PILARES_TRAS[1][0] + 6.0
    yf = PILAR_FRENTE[1] + 6.0
    placa = uniao([placa_arred(2 * xm, y1 - y0, E_ANDAR, 4.0, 0, (y0 + y1) / 2, z0),
                   placa_arred(2 * xo, 16.0, E_ANDAR, 5.0, 0, ALCA_Y, z0),                    # orelhas de trás
                   placa_arred(16.0, yf - (y1 - 6.0), E_ANDAR, 5.0, 0, (yf + y1 - 6.0) / 2, z0)])  # língua da frente
    moldura = menos(caixa(2 * xm, y1 - y0, PB_ALT_PAREDE, 0, (y0 + y1) / 2, z1),
                    [caixa(bx, by, PB_ALT_PAREDE + 2, 0, yc, z1 - 1) for yc in (Y_PB_A, Y_PB_B)])
    furos = [placa_arred(bx - 12.0, by - 12.0, 10, 4.0, 0, yc, z0 - 1) for yc in (Y_PB_A, Y_PB_B)]  # economia
    for x, y in list(PILARES_TRAS) + [PILAR_FRENTE]:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, z0 - 1, 20))
    # entalhes na parede (2 por lado e 2 na frente): os fios dos sensores descem rentes à moldura
    for yc in (Y_PB_A, Y_PB_B):
        for sg in (-1, 1):
            furos.append(caixa(4.0, 12.0, 10, sg * xm, yc, z1 + 0.8))
    for sg in (-1, 1):
        furos.append(caixa(12.0, 4.0, 10, sg * 22.0, y1, z1 + 0.8))
    return menos(uniao([placa, moldura]), furos) ^ cilindro_base(R_GIRO_MAX, 200.0, 0, 0, 0, 160)


def pilar_andar(x, y, d=9.0):
    """R5-12 (só no protótipo). Pilar do andar: do tampo (z = 58) ao fundo do andar (z = 81).
    Furo de 2,5 mm nas duas pontas (parafuso M3 abre a rosca). Imprimir em pé."""
    return P.coluna(Z_ANDAR - Z_TAMPO_TOPO, d, P.FURO_M3_ROSCA, x, y, Z_TAMPO_TOPO)


def chave_dpdt():
    """Chave gangorra de 2 polos (DPDT, 6 terminais), tipo KCD1. Referencial: centro do
    furo, face de cima do painel em z = 0. Furo 21,5 x 15 mm (CONFERIR)."""
    s = [Solido(caixa(25.0, 17.5, 2.5, 0, 0, 0), COR["preto"], "moldura"),
         Solido(caixa(21.2, 14.8, 18.0, 0, 0, -18.0), COR["preto"], "corpo"),
         Solido(caixa(18.0, 12.0, 4.0, 0, 1.5, 2.5), COR["vermelho"], "tecla")]
    s.append(Solido(uniao([caixa(1.0, 4.5, 7.0, x, y, -25.0) for x in (-6.0, 0.0, 6.0) for y in (-4.0, 4.0)]),
                    COR["metal"], "terminais"))
    return Comp("Chave liga/desliga DPDT (KCD1, 6 terminais)", s, 6.0, "KCD1 de 6 terminais: furo ~21,5 x 15 mm, CONFERIR", {})


def parafuso_patim():
    """Parafuso M3 x 8 de cabeça abaulada (ISO 7380), cabeça para baixo: é o patim.
    Referencial: face de apoio da cabeça (encostada no bloco) em z = 0, cabeça para -Z."""
    R = ((D_CABECA / 2) ** 2 + H_CABECA ** 2) / (2 * H_CABECA)      # raio da calota
    from cad.geo import esfera
    # centro da esfera R acima do ápice (z = -H_CABECA): a ponta da calota é que toca o chão
    calota = esfera(R, (0, 0, R - H_CABECA), 40) ^ caixa(D_CABECA + 1, D_CABECA + 1, H_CABECA, 0, 0, -H_CABECA)
    haste = cilindro_base(1.2, 8.0, 0, 0, 0, 16)
    s = [Solido(calota, COR["metal"], "cabeça"), Solido(haste, COR["metal"], "haste")]
    return Comp("Parafuso M3 x 8 cabeça abaulada (patim)", s, 0.7, "ISO 7380 M3: cabeça Ø5,7 x 1,65 mm, CONFERIR", {})


def roda_boba_1pol():
    """Rodízio giratório de 1" (roda boba dos kits 2WD), em 3 partes: (chapa, garfo, rodinha).

    Referencial: eixo de giro em x = y = 0, topo da chapa em z = 0. Garfo virado para a frente
    andando: a rodinha fica atrás do eixo de giro (-Y), a RB_DESVIO. Cotas de anúncio, o garfo
    é um palpite (nenhum anúncio desenha): só serve para o teste de interferência e o simulador.
    O nome não começa com "Roda": o exportador do simulador trataria a peça como roda com motor."""
    cx, cy, e = RB_CHAPA
    z_eixo = RB_D_RODA / 2 - RB_ALTURA                  # eixo da rodinha (-21 mm)
    y_eixo = -RB_DESVIO
    chapa = placa_arred(cx, cy, e, 3.0, 0, 0, -e)
    chapa = menos(chapa, [cilindro_base(2.1, 4.0, sx * RB_FUROS[0] / 2, sy * RB_FUROS[1] / 2, -3.0, 16)
                          for sx in (-1, 1) for sy in (-1, 1)])
    pista_cima = cilindro_base(RB_D_PISTA / 2, 1.5, 0, 0, -e - 1.5, 40)
    c_chapa = Comp("Rodízio giratório 1\" (chapa)", [Solido(chapa, COR["metal"], "chapa"),
                                                     Solido(pista_cima, COR["metal_escuro"], "pista")],
                   RB_MASSA[0], "anúncios (Makerfabs, Yahboom, Electrokit): MEDIR", {})
    z_pista = -e - 1.5 - 2.0                           # pista de baixo (gira com o garfo)
    z_garfo = z_pista - 1.2                            # chapa do garfo (aço de 1,2 mm)
    x_braco = RB_L_RODA / 2 + 0.8 + 0.6                # meio da espessura do braço
    garfo = uniao([cilindro_base(RB_D_PISTA / 2, 2.0, 0, 0, z_pista, 40),
                   cilindro_base(10.0, 1.2, 0, 0, z_garfo, 40),
                   caixa(2 * (x_braco + 0.6), RB_DESVIO + 3.0, 1.2, 0, y_eixo / 2 - 1.5, z_garfo)]
                  + [caixa(1.2, 6.0, z_garfo - (z_eixo - 3.0), s * x_braco, y_eixo, z_eixo - 3.0) for s in (-1, 1)]
                  + [cilindro(1.5, 2 * (x_braco + 0.6), (0, y_eixo, z_eixo), "x", 16)])
    c_garfo = Comp("Rodízio giratório 1\" (garfo)", [Solido(garfo, COR["metal"], "garfo")], RB_MASSA[1],
                   "garfo de aço: formato estimado", {})
    rodinha = menos(cilindro(RB_D_RODA / 2, RB_L_RODA, (0, y_eixo, z_eixo), "x", 48),
                    [cilindro(1.6, RB_L_RODA + 2, (0, y_eixo, z_eixo), "x", 16)])
    c_rodinha = Comp("Rodízio giratório 1\" (rodinha)", [Solido(rodinha, COR["branco"], "rodinha")], RB_MASSA[2],
                     "rodinha de nylon/PP Ø25 x 12,7 (anúncios)", {})
    return c_chapa, c_garfo, c_rodinha


def conector_dupont(n, deitado=False):
    """Conector Dupont fêmea de n vias com os fios (2,54 mm). Referencial: base do corpo
    no centro, z = 0. Em pé: sobe 14 mm + 4 mm de fio dobrando. Deitado: vai para -Y."""
    w = n * 2.54
    if deitado:
        s = [Solido(caixa(w, DUPONT_H, 2.6, 0, -DUPONT_H / 2, -1.3), COR["preto"], "conector"),
             Solido(caixa(w, 6.0, 2.0, 0, -DUPONT_H - 3.0, -1.0), COR["vermelho"], "fios")]
    else:
        # os fios saem por cima e dobram para trás (-Y) num raio de ~2 mm
        s = [Solido(caixa(w, 2.6, DUPONT_H, 0, 0, 0), COR["preto"], "conector"),
             Solido(caixa(w, 2.0, 2.0, 0, 0, DUPONT_H), COR["vermelho"], "fios"),
             Solido(caixa(w, 8.0, 2.0, 0, -4.0, DUPONT_H + 1.0), COR["vermelho"], "fios")]
    return Comp(f"Conector Dupont {n} vias", s, 0.3 * n, "Dupont fêmea 2,54 mm: corpo de ~14 mm", {})


# ================================================================ AJUDANTES
def prisma_xz(pts, y0, y1):
    """Perfil (x, z) extrudado de y0 a y1 (aceita os pontos em qualquer sentido)."""
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    return extrudar_perfil(pts, y1 - y0, "xz", y0)


def trava_fixa(x_face, sentido, z_topo_placa, y0, y1, z_teto):
    """Trava fixa na face de uma parede (sentido +1 = avança para +X). Embaixo, 45° (imprime sem suporte)."""
    s = sentido
    z0 = z_topo_placa + 0.05
    xp = x_face - s * 0.3                 # entra 0,3 mm na parede (senão sai peça solta)
    return prisma_xz([(xp, z0), (x_face, z0), (x_face + s * TRAVA, z0 + TRAVA), (x_face + s * TRAVA, z_teto),
                      (xp, z_teto)], y0, y1)


def dente(x_face, sentido, z_topo_placa, y0, y1):
    """Dente da lingueta: retenção a 45° embaixo, rampa de entrada ~30° em cima."""
    s = sentido
    z0 = z_topo_placa + 0.05
    xp = x_face - s * 0.3
    zt = z0 + DENTE + 0.2 + 1.3
    return prisma_xz([(xp, z0), (x_face, z0), (x_face + s * DENTE, z0 + DENTE), (x_face + s * DENTE, z0 + DENTE + 0.2),
                      (x_face, zt), (xp, zt)], y0, y1)


# =================================================================== PEÇAS
def x_centro_motor(lado):
    return lado * (X_FACE_N20 - N20_COMP / 2)


def bloco_sensores():
    """R5-03. Encaixe inteiriço dos 5 TCRT5000 e dos 2 TCS34725 (com --patim, o
    parafuso-patim vai no fundo dele).

    Imprimir com o fundo na mesa, sem suporte, PLA, 3 paredes (as linguetas são
    paredes de 1,2 mm: precisam sair cheias), 15 % de preenchimento.
    """
    w_ir = PCB_TCRT[0] / 2 + FOLGA_PCB          # meia largura do bolso do TCRT
    w_cor = PCB_TCS[0] / 2 + FOLGA_PCB
    # corpo: região dos TCRT (mais alta) + região dos TCS (atrás)
    corpo_ir = caixa(2 * X_BLOCO_IR, Y_FRENTE_BLOCO - (Y_PCB_IR[0] - FOLGA_PCB - E_PAR), Z_TOPO_IR,
                     0, (Y_FRENTE_BLOCO + Y_PCB_IR[0] - FOLGA_PCB - E_PAR) / 2, 0)
    y_cor0, y_cor1 = Y_TRAS_BLOCO, Y_PCB_IR[0] - FOLGA_PCB
    corpo_cor = caixa(2 * X_BLOCO_COR, y_cor1 - y_cor0, Z_TOPO_COR, 0, (y_cor0 + y_cor1) / 2, 0)
    # orelhas com os ressaltos dos parafusos (parafuso vem de cima, pela placa base)
    orelhas = []
    for x, y in PARAF_BLOCO:
        s = 1 if x > 0 else -1
        xin = X_BLOCO_COR if y < Y_PCB_IR[0] else X_BLOCO_IR
        orelhas.append(caixa(abs(x) - xin + 1.0, 8.0, 3.0, s * (xin + abs(x)) / 2, y, Z_TOPO_COR - 3.0))
        orelhas.append(cilindro_base(3.6, Z_BASE - (Z_TOPO_COR - 3.0), x, y, Z_TOPO_COR - 3.0, 28))
    peca = uniao([corpo_ir, corpo_cor] + orelhas)

    furos, extras = [], []
    ya, yb = Y_PCB_IR
    # ---------- bolsos dos TCRT5000
    for i, x in enumerate(X_IR):
        furos.append(caixa(2 * w_ir, yb - ya + 2 * FOLGA_PCB, 20.0, x, (ya + yb) / 2, Z_PCB_IR))          # assento
        furos.append(caixa(2 * (w_ir - ABA), yb - ya - 2 * ABA, ALIVIO + 0.01, x, (ya + yb) / 2,
                           Z_PCB_IR - ALIVIO))                                                            # rebaixo
        furos.append(caixa(TCRT_CORPO[0] + 0.6, TCRT_CORPO[1] + 0.6, 30.0, x, Y_IR, -5.0))                # janela
        # lingueta na parede direita (x + w_ir .. x + w_ir + E_PAR), raiz na frente, ponta livre atrás
        xf = x + w_ir
        yl0, yl1 = Y_IR + 5.0, Y_IR + 5.0 + L_LINGUA
        furos.append(caixa(FENDA, yl1 - yl0 + FENDA, Z_PCB_IR + 1.0, xf - FENDA / 2, (yl0 - FENDA + yl1) / 2, -1.0))
        if i < N_IR - 1:
            furos.append(caixa(FENDA, yl1 - yl0 + FENDA, Z_PCB_IR + 1.0, xf + E_PAR + FENDA / 2,
                               (yl0 - FENDA + yl1) / 2, -1.0))
        furos.append(caixa(E_PAR + 2 * FENDA, FENDA, 30.0, xf + E_PAR / 2, yl0 - FENDA / 2, -1.0))         # ponta solta
        extras.append(dente(xf, -1, Z_PCB_IR + PCB_TCRT[2], yl0 + 0.4, yl0 + 6.0))
        # travas fixas na parede esquerda (perto do sensor e perto dos pinos)
        xl = x - w_ir
        for y0, y1 in ((ya + 0.5, ya + 6.0), (yb - 6.5, yb - 0.5)):
            extras.append(trava_fixa(xl, +1, Z_PCB_IR + PCB_TCRT[2], y0, y1, Z_TOPO_IR))
    # ---------- bolsos dos TCS34725
    for s in (-1, 1):
        xc = s * X_COR
        furos.append(caixa(2 * w_cor, 2 * w_cor, 20.0, xc, Y_COR, Z_PCB_COR))
        furos.append(caixa(2 * (w_cor - ABA), 2 * (w_cor - ABA), ALIVIO + 0.01, xc, Y_COR, Z_PCB_COR - ALIVIO))
        lado_led = 1 if RZ_TCS == 0 else -1                                   # LED fica 5 mm ao lado do chip
        furos.append(caixa(12.0, 10.0, 30.0, xc + lado_led * 2.5, Y_COR, -5.0))  # janela do chip e do LED
        # lingueta na parede de dentro (lado do centro), dobra para o meio
        xf = xc - s * w_cor                                                   # face de dentro do bolso
        yl0, yl1 = Y_COR - 6.0, Y_COR + 6.0
        x_par = xf - s * E_PAR / 2
        furos.append(caixa(FENDA, yl1 - yl0 + FENDA, Z_PCB_COR + 1.0, xf + s * FENDA / 2, (yl0 - FENDA + yl1) / 2, -1.0))
        furos.append(caixa(E_PAR + 2 * FENDA, FENDA, 30.0, x_par, yl0 - FENDA / 2, -1.0))
        extras.append(dente(xf, s, Z_PCB_COR + PCB_TCS[2], yl0 + 0.4, yl0 + 6.0))
        # trava fixa na parede de fora (longe dos pinos, que ficam atrás)
        xo = xc + s * w_cor
        for y0, y1 in ((Y_COR - 9.5, Y_COR - 4.0), (Y_COR + 4.0, Y_COR + 9.5)):
            extras.append(trava_fixa(xo, -s, Z_PCB_COR + PCB_TCS[2], y0, y1, Z_TOPO_COR))
    # canal no meio, entre os TCS: a lingueta deles dobra para cá (fica um piso de 3 mm)
    x_can = X_COR - w_cor - E_PAR
    furos.append(caixa(2 * x_can, 2 * w_cor + 0.01, 20.0, 0, Y_COR, 3.0))
    # chanfros do patim (frente e trás) para subir lombada e degrau
    # frente: 45° do fundo até H_CHANFRO_FRENTE na face (na parede de dentro da frente o
    # corte chega a 11,3 mm, abaixo do rebaixo dos TCRT, que começa em 11)
    zf0, yf, hf = Z_FUNDO_BLOCO, Y_FRENTE_BLOCO, H_CHANFRO_FRENTE
    furos.append(extrudar_perfil([(yf - hf + zf0 - 1.0, zf0 - 1.0), (yf + 1.0, zf0 - 1.0),
                                  (yf + 1.0, hf + 1.0)], 120.0, "yz", -60.0))
    # trás: 5 mm a 45° (dar ré por cima de lombada)
    yt = Y_TRAS_BLOCO
    furos.append(extrudar_perfil([(yt - 1.0, zf0 - 1.0), (yt + 6.0, zf0 - 1.0), (yt - 1.0, zf0 + 6.0)],
                                 120.0, "yz", -60.0))
    # chanfros de baixo nas LATERAIS (3 mm a 45°) e no degrau de trás da região dos TCRT:
    # no pivô o bloco anda de lado, e no simulador a lateral reta batia no marcador laranja
    # de checkpoint (disco de 2 a 5 mm, p. 46; o do simulador tem 3) e travava o giro. Com o
    # chanfro o disco levanta o bloco. Na região dos TCRT o chanfro passa rente à janela do
    # TCRT da ponta (36,6 mm do centro), sem abrir a janela.
    ch = 3.0
    zf = Z_FUNDO_BLOCO
    y_ir0 = Y_PCB_IR[0] - FOLGA_PCB - E_PAR
    for xb, y0, y1 in ((X_BLOCO_IR, y_ir0 - 1.0, Y_FRENTE_BLOCO + 1.0),
                       (X_BLOCO_COR, Y_TRAS_BLOCO - 1.0, Y_PCB_IR[0] - FOLGA_PCB + 1.0)):
        for s in (1, -1):
            pts = [(s * (xb - ch - 1.0), zf - 1.0), (s * (xb + 1.0), zf - 1.0), (s * (xb + 1.0), zf + ch + 1.0)]
            furos.append(extrudar_perfil(pts if s > 0 else pts[::-1], y1 - y0, "xz", y0))
    perfil = [(y_ir0 - 1.0, zf - 1.0), (y_ir0 + ch + 1.0, zf - 1.0), (y_ir0 - 1.0, zf + ch + 1.0)]
    for x0 in (X_BLOCO_COR, -X_BLOCO_IR - 1.0):
        furos.append(extrudar_perfil(perfil, X_BLOCO_IR + 1.0 - X_BLOCO_COR, "yz", x0))
    for x, y in PARAF_BLOCO:
        if (x, y) in PARAF_BLOCO_DE_CIMA:          # parafuso de cima: rosca na orelha
            furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 16.0, x, y, Z_BASE - 14.0, 16))
        else:                                      # M3 x 25 de baixo, passa para a coluna
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, Z_BASE - Z_TOPO_COR + 6.0, x, y, Z_TOPO_COR - 4.0, 16))
    # fundo levantado 3,65 mm: o disco de checkpoint de 3 mm passa por baixo. Com o patim,
    # quem encosta no chão é a cabeça do parafuso; com a roda boba, o bloco não toca o chão
    furos.append(caixa(300.0, 300.0, Z_FUNDO_BLOCO + 1.0, 0, 60.0, -1.0))
    if RODA_BOBA:
        # Com a roda boba na frente, o bloco fica entre as rodas e a roda boba e passa por cima
        # do centro de massa (y ~33). Lombada embaixo de um fundo reto ATRÁS do centro de massa:
        # o robô tomba para a frente na roda boba e as rodas ficam no ar. No simulador, com o
        # fundo todo a 3,65 mm, ele parou em cima de lombadas de 5 e de 8 mm. Por isso, atrás da
        # janela dos TCRT o fundo sobe a 45° até Z_FUNDO_COR (a lombada de 10 mm passa embaixo
        # dos TCS), e só a região dos TCRT, à frente do centro de massa, fica a 3,65 mm. Numa
        # face a 45° o robô não fica parado: escorrega para a frente (PLA tem atrito ~0,3).
        # Embaixo da placa do TCS fica só a borda de apoio (o rebaixo abre o fundo).
        y_baixo = Y_IR - (TCRT_CORPO[1] + 0.6) / 2
        y_fim = Y_TRAS_BLOCO - 10.0
        furos.append(extrudar_perfil([(y_fim, -1.0), (y_baixo, -1.0), (y_baixo, Z_FUNDO_BLOCO),
                                      (y_baixo - (Z_FUNDO_COR - Z_FUNDO_BLOCO), Z_FUNDO_COR),
                                      (y_fim, Z_FUNDO_COR)], 120.0, "yz", -60.0))
        # a região dos TCS subiu e o canto de trás de fora chega na presilha do N20: recorte
        x0, y0, z0, x1, y1, z1 = presilhas_n20()[1].bounding_box()
        for s in (-1, 1):
            furos.append(caixa(40.0, y1 + 0.6 - (y0 - 10.0), 30.0, s * (x0 - 0.6 + 20.0),
                               (y1 + 0.6 + y0 - 10.0) / 2, z0 - 0.3))
        return uniao([menos(peca, furos)] + extras)
    furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 7.0, PATIM[0], PATIM[1], Z_FUNDO_BLOCO - 0.5, 16))
    # nariz cônico do parafuso-patim: a cabeça (Ø5,7) encosta na face de baixo (Ø7,2) e o cone
    # (45°) sobe até 3 mm à frente da face do bloco. A geratriz da frente passa logo na frente
    # da borda da cabeça: qualquer degrau de borda reta até a altura do nariz (9,45 mm; o disco
    # de checkpoint tem até 5) encosta primeiro no cone, que levanta a frente 1 mm por mm
    # andado, e a cabeça chega ao degrau já acima dele. Redondo: no pivô também sobe.
    # (Um cone baixo, só até o fundo do bloco, deixava uma borda a 4 mm que travava de frente;
    # rente à face do bloco o topo ficava a 6,45 mm e o degrau de 6 mm travava em 2 de 4 sementes.)
    # Para imprimir sem suporte o cone é cortado no fundo do bloco: a parte de cima fica no
    # bloco (base na mesa, lados a 45°) e os 2 mm de baixo são a arruela cônica R5-09.
    corte = caixa(60.0, 60.0, Z_FUNDO_BLOCO + 1.0, PATIM[0], PATIM[1], -1.0)
    furo = cilindro_base(P.FURO_M3_ROSCA / 2, 10.0, PATIM[0], PATIM[1], Z_FUNDO_BLOCO - 0.5, 16)
    extras.append(menos(nariz_patim(), [corte, furo]))
    return uniao([menos(peca, furos)] + extras)


def nariz_patim():
    """Cone inteiro do nariz (45°): de Ø7,2 na face de apoio da cabeça do parafuso-patim até
    NARIZ_A_FRENTE à frente da face do bloco."""
    r_topo = Y_FRENTE_BLOCO + NARIZ_A_FRENTE - PATIM[1]
    return cilindro_base(3.6, r_topo - 3.6, PATIM[0], PATIM[1], H_CABECA, 48, r2=r_topo)


def arruela_patim():
    """R5-09. Os 2 mm de baixo do nariz: arruela cônica (Ø7,2 embaixo, Ø11,2 em cima) entre a
    cabeça do parafuso-patim e o bloco. Imprimir com a face larga na mesa."""
    so_baixo = caixa(60.0, 60.0, Z_FUNDO_BLOCO, PATIM[0], PATIM[1], 0.0)
    furo = cilindro_base(P.FURO_M3_PASSANTE / 2, 10.0, PATIM[0], PATIM[1], 0.0, 24)
    return menos(nariz_patim() ^ so_baixo, [furo])


def peca_teste_encaixe():
    """Fatia de teste (~3 g): um bolso de TCRT5000 com a trava e a lingueta, para
    conferir o encaixe com o módulo de vocês antes de imprimir o bloco inteiro."""
    b = bloco_sensores()
    x = X_IR[2]
    corte = caixa(PASSO_IR + E_PAR + 2.0, Y_PCB_IR[1] - Y_PCB_IR[0] + 6.0, Z_TOPO_IR + 1.0,
                  x + 0.6, (Y_PCB_IR[0] + Y_PCB_IR[1]) / 2 + 1.0, -0.5)
    return (b ^ corte).translate([0, 0, 0])


def placa_base():
    """R5-01. Berços dos N20 embaixo; em cima, ressaltos da placa ilhada e furos dos
    suportes. Imprime de cabeça para baixo (berços para cima), sem suporte."""
    y0, y1 = Y_BASE
    placa = placa_arred(LARG_BASE, y1 - y0, E_PLACA, 8.0, 0, (y0 + y1) / 2, Z_BASE)
    partes, furos = [placa], []
    for lado in (-1, 1):
        par, fu = P.berco_n20(x_centro_motor(lado), Y_EIXO, Z_BASE, N20_COMP)
        partes.append(par)
        furos += fu
    for x, y in FUROS_PLACA_ILHADA:
        r, f = P.ressalto_parafuso(x, y, Z_BASE_TOPO, 4.0)
        partes.append(r)
        furos.append(f)
    for x, y in COLUNAS:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 20))
    for x, y in PARAF_BLOCO:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 16))
    if RODA_BOBA:
        # janela dos conectores dos 5 TCRT (os fios sobem e dobram para trás por cima da base)
        y0j, y1j = Y_PINOS_TCRT - 9.5, Y_PINOS_TCRT + 3.5
        furos.append(caixa(2 * 39.5, y1j - y0j, 10.0, 0, (y0j + y1j) / 2, Z_BASE - 1))
    else:
        # frente aberta no meio: os conectores dos 5 TCRT sobem livres (o ultrassom da frente fica no tampo)
        furos.append(caixa(2 * 39.5, 40.0, 10.0, 0, Y_CORTE_BASE + 20.0, Z_BASE - 1))
    for y in (-19.0, 19.0):                               # suporte do lado
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, X_SUP_LADO - 5.0, Y_US_LADO + y, Z_BASE - 1, 16))
    furos.append(rasgo(66.0, 8.0, 10, 0, Y_PINOS_TCS, Z_BASE - 1))         # conectores dos 2 TCS passam por aqui
    for lado in (-1, 1):
        furos.append(rasgo(12.0, 7.0, 10, lado * 44.0, -14.0, Z_BASE - 1, 90))  # fios dos motores
    # janelas de alívio (economia de filamento) embaixo da placa ilhada, longe dos berços
    for x in (-15.0, 15.0):
        furos.append(rasgo(20.0, 16.0, 10, x, -32.0, Z_BASE - 1, 90))
        furos.append(rasgo(16.0, 14.0, 10, x, 24.0, Z_BASE - 1, 90))
    base = menos(uniao(partes), furos)
    base = base ^ cilindro_base(R_GIRO_MAX, 40.0, 0, 0, 0, 160)
    if not RODA_BOBA:
        return base
    # língua da frente: a roda boba fica em cima dela (calço R5-10 no meio), com o garfo
    # descendo pelo furo; 4 M3 x 8 de cima, rosca na base
    nariz = placa_arred(RB_CHAPA[0] + 6.0, Y_NARIZ - 70.0, E_PLACA, 6.0, 0, (70.0 + Y_NARIZ) / 2, Z_BASE)
    furos_rb = [cilindro_base(RB_FURO_BASE / 2, 10, 0, Y_RB, Z_BASE - 1, 64)]
    furos_rb += [cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, y, Z_BASE - 1, 16) for x, y in furos_roda_boba()]
    return menos(uniao([base, nariz]), furos_rb)


def furos_roda_boba():
    return [(sx * RB_FUROS[0] / 2, Y_RB + sy * RB_FUROS[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]


def calco_roda_boba():
    """R5-10. Calço entre a base e a chapa da roda boba: completa a altura dela (RB_ALTURA).
    Roda boba de outra altura: mude RB_ALTURA e imprima só o calço (~2 g)."""
    e = RB_ALTURA - RB_CHAPA[2] - Z_BASE_TOPO
    if e < 0.4:
        raise SystemExit(f"roda boba de {RB_ALTURA} mm é baixa demais para esta base: o calço daria {e:.1f} mm "
                         f"(precisa de 0,4 mm ou mais). Abaixe a placa base ou use rodas menores.")
    c = placa_arred(RB_CHAPA[0], RB_CHAPA[1], e, 3.0, 0, Y_RB, Z_BASE_TOPO)
    furos = [cilindro_base(RB_FURO_BASE / 2, e + 2, 0, Y_RB, Z_BASE_TOPO - 1, 64)]
    furos += [cilindro_base(P.FURO_M3_PASSANTE / 2, e + 2, x, y, Z_BASE_TOPO - 1, 16) for x, y in furos_roda_boba()]
    return menos(c, furos)


def presilhas_n20():
    """R5-02 (2x). Presilhas que fecham os N20 por baixo (2 parafusos M3 x 10 cada)."""
    return [P.presilha_n20(x_centro_motor(lado), Y_EIXO, Z_EIXO, N20_COMP) for lado in (-1, 1)]


def suporte_hcsr04(y_tras, z_centro, base_z, alt=ALT_SUP_US, espessura=3.0, flange=14.0):
    """Suporte do HC-SR04 (igual ao de pecas_comuns, com a placa mais baixa para caber
    embaixo do tampo): placa vertical com 2 furos Ø16,6 (o sensor encaixa por trás,
    preso pelos transdutores, sem parafuso) + aba parafusada na placa base."""
    L = 52.0
    placa = caixa(L, espessura, alt, 0, y_tras + espessura / 2, z_centro - alt / 2)
    furos = [cilindro(8.3, espessura + 2, (x, y_tras + espessura / 2, z_centro), "y", 40) for x in (-13.0, 13.0)]
    aba = caixa(L, flange, 3.0, 0, y_tras + espessura - flange / 2, base_z)
    nerv = uniao([extrudar_perfil([(0, 0), (flange - espessura, 0), (flange - espessura, 10.0)], 3.0, "yz",
                                  deslocamento=0).translate([x, y_tras - (flange - espessura), base_z + 3.0])
                  for x in (-L / 2, L / 2 - 3.0)])
    peca = uniao([placa, aba, nerv])
    furos_base = [cilindro_base(P.FURO_M3_PASSANTE / 2, 6, x, y_tras + espessura - flange / 2 - 1.0, base_z - 1, 16)
                  for x in (-19.0, 19.0)]
    # janela do cristal (no modelo: z_centro + 6,5 a + 9; a de verdade varia de placa para placa)
    cristal = caixa(13.0, espessura + 2, 6.0, 0, y_tras + espessura / 2, z_centro + 4.5)
    # rebaixo na aba onde a borda de baixo da placa do sensor apoia
    rebaixo = caixa(46.0, 2.0, 10.0, 0, y_tras - 0.8, z_centro - 10.0 - 0.3)
    # entalhe na aba atrás do sensor: os 4 pinos (dobrados para trás) e o conector passam por cima
    entalhe = caixa(16.0, flange - espessura + 1.0, 6.0, 0, y_tras - (flange - espessura + 1.0) / 2, base_z - 1.0)
    return menos(peca, furos + furos_base + [cristal, rebaixo, entalhe])


def suporte_us_tampo():
    """R5-08. Suporte do HC-SR04 da frente, pendurado embaixo do tampo (a frente da placa
    base fica aberta para os conectores dos TCRT). 2 parafusos M3 x 10 de cima, pelo
    tampo, nos ressaltos. Imprimir de cabeça para baixo (aba na mesa)."""
    yt = Y_US_FRENTE + 1.6
    e = 3.0
    # a faixa embaixo dos furos (1,2 mm) é o que liga as duas metades: a janela do cristal
    # corta a placa até o tampo. Os fios dos TCRT (até 34,1 mm) passam 1,2 mm abaixo dela.
    z0 = Z_US_FRENTE - 8.3 - 1.2
    placa = caixa(52.0, e, Z_TAMPO - z0, 0, yt + e / 2, z0)
    # abas só dos lados (no meio passam os transdutores, que vão até y = 96,6)
    abas = [caixa(8.0, 94.0 - yt, 2.5, sx * 25.0, (yt + 94.0) / 2, Z_TAMPO - 2.5) for sx in (-1, 1)]
    ress = [cilindro_base(3.8, 8.0, x, y, Z_TAMPO - 8.0, 28) for x, y in PARAF_US_FRENTE]
    peca = uniao([placa] + abas + ress)
    furos = [cilindro(8.3, e + 2, (x, yt + e / 2, Z_US_FRENTE), "y", 40) for x in (-13.0, 13.0)]
    furos.append(caixa(13.0, e + 2, 6.0, 0, yt + e / 2, Z_US_FRENTE + 4.5))              # cristal
    furos += [cilindro_base(P.FURO_M3_ROSCA / 2, 12.0, x, y, Z_TAMPO - 10.0, 16) for x, y in PARAF_US_FRENTE]
    return menos(peca, furos)


def suporte_us_lado():
    """Mesma peça do suporte da frente, girada para o lado direito."""
    s = suporte_hcsr04(0.0, Z_US, Z_BASE_TOPO)
    s = s.rotate([0, 0, -90]).translate([X_SUP_LADO, Y_US_LADO, 0])
    # a aba fica em cima de parafuso do bloco: furo para a cabeça passar
    y0a, y1a = Y_US_LADO - 26.0, Y_US_LADO + 26.0
    furos = [cilindro_base(3.5, 10.0, x, y, Z_BASE_TOPO - 1.0, 28) for x, y in PARAF_BLOCO_DE_CIMA
             if x > 0 and y0a < y < y1a]
    return menos(s, furos)


def tampo():
    """R5-06. Tampo: bandeja das baterias, chave, botão e alça. Cobre a eletrônica.

    Face de baixo na mesa, sem suporte."""
    y0, y1 = Y_TAMPO
    t = placa_arred(LARG_BASE, y1 - y0, E_PLACA, 8.0, 0, (y0 + y1) / 2, Z_TAMPO)
    partes, furos = [t], []
    # bandeja: borda em volta dos dois suportes (a célula sai por cima, sem tirar o suporte)
    larg = BAT3[0] + VAO_BAT + BAT2[0]
    bx, by = larg + 2 * 0.4, BAT3[1] + 2 * 0.4
    borda = caixa(bx + 2 * E_BANDEJA, by + 2 * E_BANDEJA, H_BANDEJA, 0, Y_BAT, Z_TAMPO_TOPO - 0.5)
    borda = borda - caixa(bx, by, H_BANDEJA + 2, 0, Y_BAT, Z_TAMPO_TOPO - 1.0)
    # rasgos nas bordas compridas para o dedo (tirar o suporte)
    for s in (-1, 1):
        borda = borda - caixa(10.0, 30.0, H_BANDEJA, s * (bx / 2 + E_BANDEJA / 2), Y_BAT, Z_TAMPO_TOPO + 3.0)
    partes.append(borda)
    for x, y in COLUNAS:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_TAMPO - 1, 20))
    for x, y in COLUNAS_FRENTE:               # escareado 90° (cabeça chata M3: Ø5,6)
        furos.append(cilindro_base(1.7, 1.9, x, y, Z_TAMPO_TOPO - 1.4, 24, r2=3.6))
    furos.append(cilindro_base(8.15, 10, POS_BOTAO[0], POS_BOTAO[1], Z_TAMPO - 2, 48))
    furos.append(caixa(FURO_CHAVE[0], FURO_CHAVE[1], 10, POS_CHAVE[0], POS_CHAVE[1], Z_TAMPO - 2))
    for x in (-(ALCA_LARG / 2 - ALCA_ESP / 2), ALCA_LARG / 2 - ALCA_ESP / 2):
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, ALCA_Y, Z_TAMPO - 1, 16))
    for x, y in PARAF_US_FRENTE:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_TAMPO - 1, 16))
    furos.append(rasgo(30.0, 8.0, 10, -14.0, -64.0, Z_TAMPO - 1))           # fios das baterias para a chave
    # janelas embaixo das baterias (economia; os suportes apoiam nas bordas)
    for x in (x_bat3(), x_bat2()):
        furos.append(rasgo(50.0, 16.0 if x > 0 else 26.0, 10, x, Y_BAT, Z_TAMPO - 1, 90))
    furos.append(rasgo(40.0, 12.0, 10, -28.0, -50.0, Z_TAMPO - 1))
    return menos(uniao(partes), furos) ^ cilindro_base(R_GIRO_MAX, 80.0, 0, 0, 0, 160)


# =============================================================== MONTAGEM
def montar():
    m = Montagem("Robô 5 - Inicial (ESP32-S3)" + (" - protótipo com protoboard" if PROTOBOARD else ""), COR_R5)
    # etapas: no protótipo não tem placa ilhada nem alça, e entram o andar e os módulos nele
    e_tampo, e_bat = (5, 6) if PROTOBOARD else (6, 7)
    m.descrever_etapa(1, "Motores N20 nos berços e presilhas (2 parafusos M3 x 10 cada)", "iso_baixo")
    if RODA_BOBA:
        m.descrever_etapa(2, "Rodas de 43 mm e roda boba em cima da ponta da base (calço + 4 M3 x 8)")
        m.descrever_etapa(3, "Sensores encaixados no bloco (SEM parafuso) e bloco embaixo da base (4 M3 x 12 de cima)",
                          "iso_baixo")
    else:
        m.descrever_etapa(2, "Rodas de 43 mm")
        m.descrever_etapa(3, "Sensores encaixados no bloco (SEM parafuso) e bloco embaixo da base (2 M3 x 12 atrás)",
                          "iso_baixo")
    m.descrever_etapa(4, "Ultrassom do lado direito no suporte (pinos dobrados para trás)")
    if not PROTOBOARD:
        m.descrever_etapa(5, "Placa ilhada: ESP32-S3, TB6612, MPU6050 e regulador")
    m.descrever_etapa(e_tampo, "Colunas, tampo e ultrassom da frente" if RODA_BOBA else
                      "Colunas (as da frente presas junto com o bloco), tampo e ultrassom da frente")
    if PROTOBOARD:
        m.descrever_etapa(e_bat, "Baterias 3S e 2S, chave DPDT, botão INICIAR e regulador 5 V (fita dupla-face no tampo)")
        m.descrever_etapa(7, "Pilares e andar das protoboards (no lugar da alça: os 2 parafusos dela prendem os pilares)")
        m.descrever_etapa(8, "ESP32-S3, ponte H e MPU6050 espetados nas protoboards (furos do esquema)")
    else:
        m.descrever_etapa(e_bat, "Baterias 3S e 2S, chave DPDT e botão INICIAR")
        m.descrever_etapa(8, "Alça")

    m.add_impressa("R5-01", "Placa base", placa_base(), 1, (0, 0, -30), (180, 0, 0),
                   "Imprimir de cabeça para baixo (berços para cima), sem suporte.")
    for lado, nome in ((-1, "esquerdo"), (1, "direito")):
        rz = 0 if lado > 0 else 180
        m.add(f"Motor N20 {nome}", motor_n20_12v(), "comprada", 1, (lado * 30, 0, -25),
              matriz(lado * X_FACE_N20, Y_EIXO, Z_EIXO, rz=rz))
        xr = lado * (X_FACE_N20 + FOLGA_RODA + L_RODA / 2)
        m.add(f"Roda {nome}", C.roda_n20(2 * R_RODA, L_RODA), "comprada", 2, (lado * 45, 0, 0),
              matriz(xr, Y_EIXO, Z_EIXO))
    for k, pr in enumerate(presilhas_n20()):
        m.add_impressa("R5-02", f"Presilha do N20 {k + 1}", pr, 1, (0, 0, -45), (0, 0, 0),
                       "Imprimir com a face de baixo na mesa.")
    if RODA_BOBA:
        m.add_impressa("R5-10", "Calço da roda boba", calco_roda_boba(), 2, (0, 0, 22), (0, 0, 0),
                       f"Face de baixo na mesa. {RB_ALTURA - RB_CHAPA[2] - Z_BASE_TOPO:.1f} mm de espessura para a roda "
                       f"boba de {RB_ALTURA:.1f} mm: meça a de vocês e mude RB_ALTURA.")
        for parte, comp, dz in zip(("chapa", "garfo", "rodinha"), roda_boba_1pol(), (32, 26, 20)):
            m.add(f"Roda boba ({parte})", comp, "comprada", 2, (0, 0, dz), matriz(0, Y_RB, RB_ALTURA))
    m.add_impressa("R5-03", "Bloco de sensores", bloco_sensores(), 3, (0, 25, -60), (0, 0, 0),
                   "Fundo na mesa, sem suporte" + ("" if RODA_BOBA else " (o nariz tem 45°)")
                   + ". 3 paredes (as linguetas têm 1,2 mm), 15 % de preenchimento.")
    for i, x in enumerate(X_IR):
        m.add(f"TCRT5000 {i + 1}", tcrt5000_modulo(), "comprada", 3, (0, 25, -40),
              matriz(x, Y_IR, Z_PCB_IR, rz=180))
    for lado, x in (("esquerdo", -X_COR), ("direito", X_COR)):
        m.add(f"TCS34725 {lado}", C.tcs34725_modulo(), "comprada", 3, (0, 25, -40),
              matriz(x, Y_COR, Z_PCB_COR, rz=RZ_TCS))
    if not RODA_BOBA:
        m.add_impressa("R5-09", "Arruela cônica do patim", arruela_patim(), 3, (0, 25, -64), (180, 0, 0),
                       "Face larga (Ø11,2) na mesa: cone de 2 mm, sem suporte. 100 % de preenchimento.")
        m.add("Parafuso-patim M3 x 8", parafuso_patim(), "comprada", 3, (0, 25, -70),
              matriz(PATIM[0], PATIM[1], H_CABECA))
    # conectores Dupont (só para a conferência de colisão: é o que trava montagem real)
    for i, x in enumerate(X_IR):
        m.add(f"Conector do TCRT {i + 1}", conector_dupont(4), "comprada", 3, (0, 25, -20),
              matriz(x, Y_PINOS_TCRT, Z_PCB_IR + PCB_TCRT[2] + 2.5))
    for lado, x in (("esquerdo", -X_COR), ("direito", X_COR)):
        m.add(f"Conector do TCS {lado}", conector_dupont(7), "comprada", 3, (0, 25, -20),
              matriz(x, Y_PINOS_TCS, Z_PCB_COR + PCB_TCS[2] + 2.5))
    m.add_impressa("R5-04", "Suporte do ultrassom do lado", suporte_us_lado(), 4, (40, 0, 0), (-90, 0, 0),
                   "Imprimir deitado, com a face da frente na mesa, sem suporte.")
    m.add("HC-SR04 lado direito", C.hc_sr04(), "comprada", 4, (30, 0, 0),
          matriz(X_SUP_LADO - 1.6, Y_US_LADO, Z_US, rz=-90))
    m.add("Conector do HC-SR04 lado", conector_dupont(4, deitado=True), "comprada", 4, (30, 0, 0),
          matriz(X_SUP_LADO - 1.6 - 8.0, Y_US_LADO, Z_US - 8.5, rz=-90))
    if not PROTOBOARD:
        px, py = PLACA_ILHADA_C
        zc = Z_PLACA_ILHADA + 1.6 + 8.5          # módulos encaixados em barra fêmea de 8,5 mm
        furos_pl = [(x - px, y - py) for x, y in FUROS_PLACA_ILHADA]
        m.add("Placa ilhada 7x9", C.placa_ilhada(*PLACA_ILHADA, furos=furos_pl), "comprada", 5, (0, 0, 45),
              matriz(px, py, Z_PLACA_ILHADA))
        m.add("ESP32-S3-DevKitC-1", C.esp32_s3_devkitc1(), "comprada", 5, (0, 0, 55), matriz(*POS_ESP, zc))
        m.add("Ponte H TB6612FNG", C.tb6612(), "comprada", 5, (0, 0, 55), matriz(*POS_TB, zc))
        m.add("MPU6050", C.mpu6050(), "comprada", 5, (0, 0, 50), matriz(*POS_MPU, Z_PLACA_ILHADA + 1.6 + 2.5))
        m.add("Regulador 5 V (step-down)", C.buck_lm2596(), "comprada", 5, (0, 0, 50),
              matriz(*POS_REG, Z_PLACA_ILHADA + 1.6 + 1.0))
    for k, (x, y) in enumerate(COLUNAS):
        m.add_impressa("R5-05", f"Coluna {k + 1}", P.coluna(Z_TAMPO - Z_BASE_TOPO, 9.0, P.FURO_M3_ROSCA, x, y, Z_BASE_TOPO),
                       e_tampo, (0, 0, 45), (0, 0, 0),
                       f"Imprimir em pé. Pode trocar por espaçador M3 de {Z_TAMPO - Z_BASE_TOPO:.0f} mm.")
    m.add_impressa("R5-06", "Tampo", tampo(), e_tampo, (0, 0, 70), (0, 0, 0), "Face de baixo na mesa, sem suporte.")
    m.add_impressa("R5-08", "Suporte do ultrassom da frente", suporte_us_tampo(), e_tampo, (0, 30, 50), (180, 0, 0),
                   "De cabeça para baixo (aba na mesa), sem suporte: o alto dos 2 furos grandes faz ponte curta.")
    m.add("HC-SR04 frente", C.hc_sr04(), "comprada", e_tampo, (0, 30, 50), matriz(0, Y_US_FRENTE, Z_US_FRENTE))
    m.add("Conector do HC-SR04 frente", conector_dupont(4, deitado=True), "comprada", e_tampo, (0, 30, 50),
          matriz(0, Y_US_FRENTE - 8.0, Z_US_FRENTE - 8.5))
    m.add("Bateria 3S (motores)", bateria_3x18650(), "comprada", e_bat, (-20, 0, 40),
          matriz(x_bat3(), Y_BAT, Z_TAMPO_TOPO))
    m.add("Bateria 2S (eletrônica)", C.bateria_2x18650(), "comprada", e_bat, (20, 0, 40),
          matriz(x_bat2(), Y_BAT, Z_TAMPO_TOPO))
    m.add("Chave liga/desliga DPDT", chave_dpdt(), "comprada", e_bat, (0, 0, 40), matriz(*POS_CHAVE, Z_TAMPO_TOPO))
    m.add("Botão INICIAR 16 mm", C.botao_16mm("verde"), "comprada", e_bat, (0, 0, 40), matriz(*POS_BOTAO, Z_TAMPO_TOPO))
    if PROTOBOARD:
        m.add("Regulador 5 V (step-down)", C.buck_lm2596(), "comprada", e_bat, (0, -20, 40),
              matriz(*POS_REG_PB, Z_TAMPO_TOPO, rz=90))
        for k, (x, y) in enumerate(PILARES_TRAS):
            m.add_impressa("R5-12", f"Pilar do andar {k + 1}", pilar_andar(x, y), 7, (0, 0, 40), (0, 0, 0),
                           "Imprimir em pé, 2 paredes e 15 %. São 3 iguais (o da frente só apoia no tampo).")
        m.add_impressa("R5-12", "Pilar do andar 3", pilar_andar(*PILAR_FRENTE), 7, (0, 0, 40), (0, 0, 0),
                       "Imprimir em pé, 2 paredes e 15 %.")
        m.add_impressa("R5-11", "Andar das protoboards", andar_protoboard(), 7, (0, 0, 60), (0, 0, 0),
                       "Face de baixo na mesa, sem suporte. 2 paredes e 15 % de preenchimento.")
        for nome, yc in (("A (frente)", Y_PB_A), ("B (trás)", Y_PB_B)):
            m.add(f"Protoboard {nome}", protoboard_400(), "comprada", 7, (0, 0, 70), matriz(0, yc, Z_ANDAR + E_ANDAR))
        # ESP32-S3 na A, colunas 9 a 30, USB para a direita: J3 na linha b, J1 na linha i
        y1 = 62.74 / 2 - 1.40
        xe = (19.5 - 15.5) * PB_PASSO + y1 - 10.5 * PB_PASSO
        m.add("ESP32-S3-DevKitC-1", C.esp32_s3_devkitc1(), "comprada", 8, (0, 0, 40),
              matriz(xe, Y_PB_A, Z_MODULO_PB, rz=90))
        # MPU6050 na B, colunas 1 a 8, pinos na linha f e placa para a frente (igual à placa ilhada).
        # Na A ele não cabe ao lado do ESP32: as duas placas passam 1,4 e 1,7 mm dos pinos das pontas
        xm, ym = furo_pb("B", 1, "f")
        m.add("MPU6050", C.mpu6050(), "comprada", 8, (0, 0, 40), matriz(xm + 8.89, ym + 6.3, Z_MODULO_PB))
        # ponte H na B, colunas 23 a 30, controle na linha c e potência na linha h
        m.add("Ponte H TB6612FNG", C.tb6612(), "comprada", 8, (0, 0, 40),
              matriz((26.5 - 15.5) * PB_PASSO, Y_PB_B, Z_MODULO_PB, rz=90))
    else:
        m.add_impressa("R5-07", "Alça", P.alca_arco(ALCA_LARG, ALCA_ALT, ALCA_ESP, 12.0).translate([0, ALCA_Y, Z_TAMPO_TOPO]),
                       8, (0, 0, 60), (90, 0, 0), "Imprimir deitada (arco na mesa).")
    adicionar_parafusos(m)
    return m


def parafuso_m3(comp_mm, de_cima=True, chata=False):
    """Parafuso M3 para o teste de interferência e as imagens. Face de apoio da cabeça em z = 0;
    de_cima: cabeça para +Z e haste para -Z. Cabeça panela (DIN 7985) Ø5,6 x 2,4 ou chata
    (DIN 965, escareada, rente: o comprimento conta a cabeça). Haste Ø2,4: passa nos furos de 2,5."""
    if chata:
        cab = cilindro_base(1.2, 1.65, 0, 0, -1.65, 24, r2=2.8)
        haste = cilindro_base(1.2, comp_mm - 1.65, 0, 0, -comp_mm, 16)
    else:
        cab = cilindro_base(2.8, 2.4, 0, 0, 0.02, 24)
        haste = cilindro_base(1.2, comp_mm, 0, 0, -comp_mm, 16)
    s = [Solido(cab, COR["metal"], "cabeça"), Solido(haste, COR["metal"], "haste")]
    c = Comp(f"Parafuso M3 x {comp_mm:.0f}" + (" cabeça chata" if chata else ""), s, 0.3 + 0.02 * comp_mm, "", {})
    return c if de_cima else c.transformado(matriz(0, 0, 0, rx=180))


def adicionar_parafusos(m):
    """Os parafusos que podem bater em alguma coisa (as presilhas dos N20 ficam de fora)."""
    def p(nome, etapa, comp, x, y, z, de_cima=True, chata=False):
        m.add(nome, parafuso_m3(comp, de_cima, chata), "comprada", etapa, (0, 0, 30 if de_cima else -30),
              matriz(x, y, z))
    for k, (x, y) in enumerate(PARAF_BLOCO_DE_CIMA):
        p(f"Parafuso do bloco de cima {k + 1}", 3, 12, x, y, Z_BASE_TOPO)
    e_tampo = 5 if PROTOBOARD else 6
    if RODA_BOBA:
        for k, (x, y) in enumerate(COLUNAS_FRENTE):
            p(f"Parafuso da coluna da frente embaixo {k + 1}", e_tampo, 8, x, y, Z_BASE, de_cima=False)
        for k, (x, y) in enumerate(furos_roda_boba()):
            p(f"Parafuso da roda boba {k + 1}", 2, 8, x, y, RB_ALTURA)
    else:
        for k, (x, y) in enumerate(PARAF_BLOCO_FRENTE):
            p(f"Parafuso do bloco e coluna da frente {k + 1}", e_tampo, 25, x, y, Z_TOPO_COR - 3.0, de_cima=False)
    for k, (x, y) in enumerate(COLUNAS[:2]):
        p(f"Parafuso da coluna de trás embaixo {k + 1}", e_tampo, 8, x, y, Z_BASE, de_cima=False)
        p(f"Parafuso da coluna de trás em cima {k + 1}", e_tampo, 8, x, y, Z_TAMPO_TOPO)
    for k, (x, y) in enumerate(COLUNAS_FRENTE):
        p(f"Parafuso da coluna da frente em cima {k + 1}", e_tampo, 8, x, y, Z_TAMPO_TOPO, chata=True)
    for k, y in enumerate((-19.0, 19.0)):
        p(f"Parafuso do suporte do lado {k + 1}", 4, 8, X_SUP_LADO - 5.0, Y_US_LADO + y, Z_BASE_TOPO + 3.0)
    if not PROTOBOARD:
        for k, (x, y) in enumerate(FUROS_PLACA_ILHADA):
            p(f"Parafuso da placa ilhada {k + 1}", 5, 8, x, y, Z_PLACA_ILHADA + 1.6)
    for k, (x, y) in enumerate(PARAF_US_FRENTE):
        p(f"Parafuso do ultrassom da frente {k + 1}", e_tampo, 10, x, y, Z_TAMPO_TOPO)
    if PROTOBOARD:
        for k, (x, y) in enumerate(PILARES_TRAS):          # os parafusos da alça (de baixo)
            p(f"Parafuso do pilar de trás embaixo {k + 1}", 7, 10, x, y, Z_TAMPO, de_cima=False)
        for k, (x, y) in enumerate(list(PILARES_TRAS) + [PILAR_FRENTE]):
            p(f"Parafuso do andar {k + 1}", 7, 8, x, y, Z_ANDAR + E_ANDAR)
    else:
        for k, x in enumerate((-(ALCA_LARG / 2 - ALCA_ESP / 2), ALCA_LARG / 2 - ALCA_ESP / 2)):
            p(f"Parafuso da alça {k + 1}", 8, 10, x, ALCA_Y, Z_TAMPO, de_cima=False)


def exportar_teste(pasta):
    """STL da fatia de teste do encaixe (não entra na montagem)."""
    from cad.geo import para_trimesh
    t = peca_teste_encaixe()
    lo = t.bounding_box()
    t = t.translate([-(lo[0] + lo[3]) / 2, -(lo[1] + lo[4]) / 2, -lo[2]])
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, "robo5_R5-00_teste_encaixe_tcrt.stl")
    para_trimesh(t).export(caminho)
    from cad.montagem import Montagem as _M
    print(f"   fatia de teste do encaixe: {_M.massa_impressa_g(t):.1f} g -> {os.path.relpath(caminho)}")


def conta_estabilidade(m):
    """Contas do centro de massa contra a rampa (impressas no terminal e usadas no CALCULOS)."""
    cx, cy, cz = m.centro_de_massa()
    th = math.radians(26.0)
    lim = cz * math.tan(th)
    print(f"   centro de massa: x={cx:.1f}  y={cy:.1f} (à frente do eixo)  z={cz:.1f} mm")
    print(f"   rampa de 26°: o CG precisa estar a mais de z·tan26° = {lim:.1f} mm à frente do eixo -> "
          f"{'OK' if cy > lim else 'EMPINA'} (sobra {cy - lim:.1f} mm)")
    # aceleração que levantaria a frente no plano: a = g·y/z
    print(f"   no plano, a frente só levanta com aceleração acima de g·y/z = {9.81 * cy / cz:.1f} m/s²")
    a_rampa = 9.81 * (math.cos(th) * cy - math.sin(th) * cz) / cz
    print(f"   na rampa de 26°, a frente levanta com aceleração acima de {a_rampa:.2f} m/s² (firmware: limitar a metade)")
    # descendo de frente: o apoio da frente precisa estar mais de z·tan26° à frente do CG
    y_apoio = Y_RB - RB_DESVIO if RODA_BOBA else PATIM[1]
    print(f"   descida de 26°: apoio da frente em y = {y_apoio:.0f}, precisa de mais de {cy + lim:.1f} -> "
          f"{'OK' if y_apoio > cy + lim else 'CAPOTA'} (sobra {y_apoio - cy - lim:.1f} mm)")
    print(f"   no plano, o apoio da frente leva {100 * cy / y_apoio:.0f} % do peso e as rodas {100 - 100 * cy / y_apoio:.0f} %")
    return cx, cy, cz


def conferir_roda_boba(m):
    """A rodinha gira em volta do eixo do garfo: confere se o volume que ela varre (e o alto do
    garfo, dentro do furo da base) fica livre de todas as outras peças."""
    if not RODA_BOBA:
        return
    from cad.geo import para_trimesh
    R = RB_D_RODA / 2
    fatias = []
    n = 12
    for k in range(n):                                  # rodinha: perfil redondo, fatia por fatia
        z0, z1 = RB_D_RODA * k / n, RB_D_RODA * (k + 1) / n
        zc = min(max(R, z0), z1)                        # ponto da fatia mais perto do eixo da rodinha
        meia = math.sqrt(max(0.0, R * R - (zc - R) ** 2))
        fatias.append(cilindro_base(math.hypot(RB_DESVIO + meia, RB_L_RODA / 2), z1 - z0, 0, Y_RB, z0, 64))
    # braços do garfo (até 15 mm do eixo) do eixo da rodinha até a pista de cima
    z_pista = RB_ALTURA - RB_CHAPA[2] - 1.5
    fatias.append(cilindro_base(math.hypot(RB_L_RODA / 2 + 2.0, RB_DESVIO + 3.0), z_pista - R, 0, Y_RB, R, 64))
    env = uniao(fatias)
    problemas = []
    for it in m.itens:
        if it.nome.startswith("Roda boba") or it.tipo not in ("impressa", "comprada"):
            continue
        v = (it.man ^ env).volume()
        if v > 0.5:
            problemas.append((it.nome, v))
    raio = max(math.hypot(RB_DESVIO + R, RB_L_RODA / 2), 0)
    print(f"   roda boba: círculo da rodinha girando Ø{2 * raio:.1f} mm em volta de y = {Y_RB:.0f}; "
          f"ponta da frente dando ré a {Y_RB + RB_DESVIO + R:.1f} mm do eixo")
    if problemas:
        for nome, v in problemas:
            print(f"   NÃO roda boba girando bate em {nome} ({v:.1f} mm³)")
    else:
        print("   OK  roda boba gira 360° sem bater em nada")


def dados_simulacao():
    """Corpos soltos para o simulador: o garfo gira no eixo vertical e a rodinha no dela."""
    if not RODA_BOBA:
        return None
    z_eixo = RB_D_RODA / 2
    return dict(
        corpos=[dict(nome="roda_boba_garfo", pai="chassi", itens=["Roda boba (garfo)"],
                     junta=dict(tipo="livre", ponto=(0.0, Y_RB, z_eixo), eixo=(0.0, 0.0, 1.0),
                                atrito=0.001, amortecimento=0.0001, armadura=5e-7)),
                dict(nome="roda_boba_rodinha", pai="roda_boba_garfo", itens=["Roda boba (rodinha)"],
                     junta=dict(tipo="livre", ponto=(0.0, Y_RB - RB_DESVIO, z_eixo), eixo=(1.0, 0.0, 0.0),
                                atrito=0.0007, amortecimento=0.0, armadura=1e-7))],
        # o garfo é um U em volta da rodinha: o casco convexo dele engoliria a rodinha
        sem_colisao=["Roda boba (garfo)"],
        cilindros={"Roda boba (rodinha)": "plastico"})


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    from cad.conferir import conferir_e_exportar  # noqa: E402
    def ignorar(a, b):
        """True = conferir o par. Motor x roda e conector x o sensor dele encostam de propósito."""
        par = {a.nome.split()[0], b.nome.split()[0]}
        if a.nome.startswith("Roda boba") and b.nome.startswith("Roda boba"):
            return False                     # chapa, garfo e rodinha encostam de propósito
        if par == {"Motor", "Roda"} and not (a.nome.startswith("Roda boba") or b.nome.startswith("Roda boba")):
            return False
        if "Conector" in par and par & {"TCRT5000", "TCS34725", "HC-SR04"}:
            return False
        if "Protoboard" in par and par & {"ESP32-S3-DevKitC-1", "Ponte", "MPU6050"}:
            return False                     # módulos espetados na protoboard
        return True
    m = montar()
    apoio = "roda boba (rodízio de 1 polegada)" if RODA_BOBA else "patim (cabeça de parafuso)"
    print(f"== apoio da frente: {apoio}; TCRT a {Y_IR:.1f} mm e TCS a {Y_COR:.1f} mm à frente do eixo")
    conferir_e_exportar(m, SAIDA, NOME_SAIDA, rapido=rapido, filtro_interf=ignorar, pivo=(0.0, Y_EIXO),
                        excluir_vao=("Roda", "Bloco", "Placa base", "TCRT5000", "TCS34725"), sim=dados_simulacao())
    conta_estabilidade(m)
    conferir_roda_boba(m)
    if PROTOBOARD:
        # as outras peças são as do robô (3d/imprimir): aqui ficam só as do protótipo
        pasta = os.path.join(SAIDA, "imprimir")
        for nome in os.listdir(pasta):
            if not nome.startswith(("R5-11", "R5-12")):
                os.remove(os.path.join(pasta, nome))
        print(f"   protótipo: em {os.path.relpath(pasta)} ficam só R5-11 e R5-12 (o resto é igual ao do robô)")
    else:
        exportar_teste(os.path.join(SAIDA, "imprimir"))
