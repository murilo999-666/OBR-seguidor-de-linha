"""Robô 3 - Avançado (ESP32-S3 + barra QTR-8A + 4 motores N20 + 2 TB6612FNG).

Gera as peças para imprimir, a montagem, as conferências (inclusive da garra
nas 3 posições) e as imagens. O robô 4 (Raspberry Pi) usa esta mesma base: o
gerador dele importa este arquivo e acrescenta o andar do Pi e a câmera.

    python gerar_robo3.py            tudo
    python gerar_robo3.py --rapido   só STL, GLB e conferências

Diferenças para o robô 2 (e o porquê):
  - 4 motores N20 (tração 4x4): mais força na rampa de 25° e na gangorra, e
    nenhum patim encostando no chão.
  - Barra QTR-8A (8 sensores a 7 mm) em vez de módulos soltos.
  - 2 TCS34725 no chão a 18 mm atrás da barra: quando a barra vê a faixa do
    cruzamento, os sensores de cor estão em cima da marcação verde (ela ocupa
    os 25 mm antes do cruzamento). O robô decide sem precisar andar mais.
  - 1 TCS34725 olhando para a frente (lê a cor da parede do triângulo verde ou
    vermelho quando o para-choque encosta) e 2 lasers VL53L0X (frente baixo,
    para achar a vítima; lado direito, para seguir parede). Os 5 sensores I2C
    têm o mesmo endereço (0x29) e ficam atrás de um multiplexador TCA9548A.
  - Garra com os dois mordentes móveis, ligados por um par de engrenagens:
    a bola sempre fica centrada.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "05-comum"))

import manifold3d as m3                    # noqa: E402

from cad import arena as A                # noqa: E402
from cad import componentes as C          # noqa: E402
from cad import pecas_comuns as P         # noqa: E402
from cad.geo import (caixa, cilindro, cilindro_base, extrudar_perfil, matriz,  # noqa: E402
                     menos, placa_arred, poligono, rasgo, retangulo_arred, uniao)
from cad.montagem import Montagem         # noqa: E402

# =============================================================== PARÂMETROS
COR_R3 = "#1baf7a"          # verde (PLA)

R_RODA, L_RODA = 21.5, 19.0
X_FACE_N20 = 58.0
FOLGA_RODA = 1.5
N20_COMP = 26.5
ENTRE_EIXOS = 90.0          # eixos em y = ±45
Z_EIXO = R_RODA
Z_BASE = Z_EIXO + 5.0 + 0.3
E_PLACA = 3.0
Z_BASE_TOPO = Z_BASE + E_PLACA
ALT_COLUNA = 32.0
Z_TAMPO = Z_BASE_TOPO + ALT_COLUNA
Z_TAMPO_TOPO = Z_TAMPO + E_PLACA

LARG_PLACA = 114.0
Y_BASE = (-95.0, 90.0)
Y_TAMPO = (-95.0, 100.0)

# bloco de sensores da frente
Y_QTR = 80.0                 # linha de sensores da barra QTR
Z_LEITURA_QTR = 4.0          # QTR-8A: ideal 3 mm, máximo 6 mm
Y_COR = Y_QTR - 18.0         # TCS34725 do chão, 18 mm atrás da barra
X_COR = (-18.5, 18.5)
Z_LEITURA_COR = 8.0
Z_PATIM = 3.0                # fundo do bloco (4x4 não precisa de patim encostando)
Y_BLOCO = (48.0, 92.0)
XM_BLOCO = 41.0
PARAF_BLOCO = ((-37.5, 86.0), (37.5, 86.0), (0.0, 52.0))
Z_VL_FRENTE = 18.0           # laser da frente na altura da vítima (abaixo da placa base)
POS_COR_FRENTE = (-39.0, 43.5)   # sensor de cor da frente (x, z), na borda da placa base
TCA_POS = (37.0, 36.0)           # multiplexador perto dos 5 sensores I2C

Y_US_FRENTE, Z_US = 80.0, 45.0   # HC-SR04 da frente (acha obstáculo transparente)
Y_VL_LADO = 0.0

X_COLUNA, Y_COLUNAS = 50.0, (62.0, -86.0)
LIPO = dict(comprimento=72.0, largura=35.0, altura=18.0, massa=85.0, rotulo="1300 mAh")
Y_LIPO = -4.0
BUCK_POS = (-37.0, -30.0)
MPU_POS = (0.0, 40.0)

# garra (mesmo cálculo do robô 2, deslocado para a frente deste chassi)
R_BOLA = 25.0
Y_PARACHOQUE = Y_BLOCO[1]
PEGAR = (Y_PARACHOQUE + 36.0, 22.0)
SOLTAR = (Y_PARACHOQUE + 61.0, 95.0)
Z_PIVO = 78.0
Y_PIVO, L_BRACO, ANG_PEGAR, ANG_SOLTAR = P.resolver_pivo(PEGAR, SOLTAR, Z_PIVO)
ANG_CARREGAR = 100.0
X_BRACO, E_BRACO = 42.0, 5.0
X_EIXO_SERVO = -X_BRACO + 1.0

POS_BOTAO = (-36.0, -78.0)
POS_CHAVE = (36.0, -78.0)
ALCA_LARG, ALCA_ALT, ALCA_ESP, ALCA_Y = 106.0, 48.0, 6.0, 4.0

PLACA_ILHADA_C = (0.0, -44.0)
FUROS_PLACA_ILHADA = [(sx * 21.0, PLACA_ILHADA_C[1] + sy * 31.0) for sx in (-1, 1) for sy in (-1, 1)]
Z_PLACA_ILHADA = Z_TAMPO_TOPO + 5.0

SERVO_Y_CORPO = Y_PIVO - 5.2
X_FACE_SUPORTE = X_EIXO_SERVO + 30.0 - 15.7
X_PE_SUPORTE = X_FACE_SUPORTE + 9.0
FUROS_SUPORTE_SERVO = [(X_PE_SUPORTE, SERVO_Y_CORPO - 14.0), (X_PE_SUPORTE, SERVO_Y_CORPO + 14.0)]
X_MANCAL = X_BRACO + E_BRACO + 0.5
FUROS_MANCAL = [(X_MANCAL + 5.5, Y_PIVO - 9.0), (X_MANCAL + 5.5, Y_PIVO + 9.0)]


# ================================================================= CHASSI
def motores():
    """(nome, lado, y_eixo)"""
    w = ENTRE_EIXOS / 2
    return [("dianteiro esquerdo", -1, w), ("dianteiro direito", 1, w),
            ("traseiro esquerdo", -1, -w), ("traseiro direito", 1, -w)]


def x_centro_motor(lado):
    return lado * (X_FACE_N20 - N20_COMP / 2)


def placa_base():
    """R3-01. 4 berços de N20 embaixo e topo liso (imprime de cabeça para baixo)."""
    y0, y1 = Y_BASE
    placa = placa_arred(LARG_PLACA, y1 - y0, E_PLACA, 8.0, 0, (y0 + y1) / 2, Z_BASE)
    partes, furos = [placa], []
    for _, lado, yw in motores():
        par, fu = P.berco_n20(x_centro_motor(lado), yw, Z_BASE, N20_COMP)
        partes.append(par)
        furos += fu
        furos.append(cilindro_base(3.5, 10, lado * 22.0, yw - np.sign(yw) * 14.0, Z_BASE - 1, 20))  # fios
    for x in (-X_COLUNA, X_COLUNA):
        for y in Y_COLUNAS:
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 20))
    for x, y in PARAF_BLOCO:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 16))
    for x in (-19.0, 19.0):
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, Y_US_FRENTE + 1.6 + 3.0 - 7.0 - 1.0, Z_BASE - 1, 16))
    for x in (-21.0, 21.0):      # velcro/abraçadeira da LiPo
        for y in (Y_LIPO - 22.0, Y_LIPO + 22.0):
            furos.append(P.rasgo_abracadeira(x, y, Z_BASE - 1, E_PLACA + 2))
    furos.append(rasgo(24.0, 8.0, 10, 0, 62.0, Z_BASE - 1))            # fios dos sensores
    furos.append(rasgo(16.0, 7.0, 10, -30.0, -60.0, Z_BASE - 1, 90))  # fios da bateria
    for dy in (-6.0, 6.0):       # suporte do laser do lado
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, LARG_PLACA / 2 - 9.0, Y_VL_LADO + dy * 2.5, Z_BASE - 1, 16))
    for s in (-1, 1):            # suporte do sensor de cor da frente
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, POS_COR_FRENTE[0] + s * 8.0, Y_BASE[1] - 10.0, Z_BASE - 1, 16))
    return menos(uniao(partes), furos)


def presilhas_n20():
    """R3-02 (4x). Presilhas dos N20."""
    return [P.presilha_n20(x_centro_motor(lado), yw, Z_EIXO, N20_COMP) for _, lado, yw in motores()]


def bloco_sensores():
    """R3-03. Barra QTR, 2 TCS34725 do chão, e o para-choque com o laser e o
    sensor de cor da frente. Imprime com o fundo na mesa, sem suporte."""
    y0, y1 = Y_BLOCO
    xm = XM_BLOCO
    z_qtr = Z_LEITURA_QTR + 1.7             # face de baixo da placa da barra
    z_cor = Z_LEITURA_COR + 0.8
    h = 9.0
    bandeja = caixa(2 * xm, y1 - y0, h, 0, (y0 + y1) / 2, Z_PATIM)
    chf = extrudar_perfil([(y1 - h, Z_PATIM), (y1 + 0.01, Z_PATIM), (y1 + 0.01, Z_PATIM + h)], 2 * xm + 2, "yz", -xm - 1)
    cht = extrudar_perfil([(y0 - 0.01, Z_PATIM), (y0 + h * 0.6, Z_PATIM), (y0 - 0.01, Z_PATIM + h * 0.6)],
                          2 * xm + 2, "yz", -xm - 1)
    bandeja = bandeja - chf - cht
    # degraus: zona da barra QTR e zona dos sensores de cor
    faixa_qtr = (Y_QTR - 8.5, Y_QTR + 6.0)        # termina antes do para-choque (ele apoia na bandeja)
    faixa_cor = (Y_COR - 12.0, Y_COR + 12.0)
    bandeja = bandeja - caixa(2 * xm + 2, faixa_qtr[1] - faixa_qtr[0], 20.0, 0, sum(faixa_qtr) / 2, z_qtr)
    bandeja = bandeja - caixa(2 * xm + 2, faixa_cor[1] - faixa_cor[0], 20.0, 0, sum(faixa_cor) / 2, z_cor)
    # para-choque: parede vertical na frente, onde ficam o VL53L0X e o TCS34725 da frente
    para = caixa(2 * xm - 10.0, 3.0, Z_BASE - 0.5 - (Z_PATIM + h * 0.5), 0, y1 - 1.5 - 3.0, Z_PATIM + h * 0.5)
    yw0 = y0 + 9.5                                # paredes começam depois dos berços dos motores da frente
    paredes = [caixa(2.4, (y1 - 6.0) - yw0, Z_BASE - (Z_PATIM + 2.0), s * (xm - 1.2),
                     ((y1 - 6.0) + yw0) / 2, Z_PATIM + 2.0) for s in (-1, 1)]
    ressaltos = []
    for x, y in PARAF_BLOCO:
        ressaltos.append(cilindro_base(3.6, Z_BASE - (Z_PATIM + h * 0.6), x, y, Z_PATIM + h * 0.6, 28))
    peca = uniao([bandeja, para] + paredes + ressaltos)
    furos = [caixa(60.0, 6.0, 30, 0, Y_QTR, Z_PATIM - 5)]            # janela dos 8 sensores da barra
    furos += [cilindro_base(1.1, 12, x, Y_QTR - 1.5, z_qtr - 6, 12) for x in (-29.0, 29.0)]   # M2 da barra
    for x in X_COR:
        furos.append(caixa(14.0, 12.0, 30, x + 1.5, Y_COR, Z_PATIM - 5))
    for x, y in PARAF_BLOCO:
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 16, x, y, Z_BASE - 14, 16))
    # janela do laser no para-choque
    furos.append(caixa(6.0, 10.0, 4.0, 0, y1 - 3.0, Z_VL_FRENTE - 2.0))
    return menos(peca, furos)


def suporte_cor_frente():
    """R3-14. Suporte do TCS34725 da frente, na borda da placa base, ao lado do
    ultrassom. Com o para-choque encostado na parede do triângulo, o sensor
    fica a poucos milímetros dela e lê verde ou vermelho."""
    x, z = POS_COR_FRENTE
    y_face = Y_BASE[1] - 1.0
    aba = caixa(24.0, 14.0, 3.0, x, y_face - 7.0 + 1.5, Z_BASE_TOPO)
    placa = caixa(24.0, 3.0, z + 12.0 - Z_BASE_TOPO, x, y_face - 1.5, Z_BASE_TOPO)
    furos = [caixa(14.0, 5.0, 12.0, x + 1.5, y_face - 1.5, z - 6.0)]           # janela do sensor + LED
    furos += [cilindro(0.9, 6.0, (x + s * 7.62, y_face - 1.5, z + 8.5), "y", 12) for s in (-1, 1)]
    furos += [cilindro_base(P.FURO_M3_PASSANTE / 2, 6, x + s * 8.0, y_face - 9.0, Z_BASE_TOPO - 1, 16) for s in (-1, 1)]
    return menos(uniao([aba, placa]), furos)


def suporte_laser_lado():
    """R3-04. Suporte em L do VL53L0X do lado direito (seguir parede)."""
    x0 = LARG_PLACA / 2 - 4.0
    aba = caixa(14.0, 26.0, 3.0, x0 - 5.0, Y_VL_LADO, Z_BASE_TOPO)
    placa = caixa(3.0, 26.0, 22.0, x0 + 0.5, Y_VL_LADO, Z_BASE_TOPO)
    furos = [cilindro_base(P.FURO_M3_PASSANTE / 2, 6, LARG_PLACA / 2 - 9.0, Y_VL_LADO + dy * 2.5, Z_BASE_TOPO - 1, 16)
             for dy in (-6.0, 6.0)]
    furos += [cilindro(1.1, 8.0, (x0 + 0.5, Y_VL_LADO + s * 9.5, Z_BASE_TOPO + 15.0), "x", 12) for s in (-1, 1)]
    furos.append(caixa(8.0, 6.0, 4.0, x0 + 0.5, Y_VL_LADO, Z_BASE_TOPO + 13.0))
    return menos(uniao([aba, placa]), furos)


def tampo(com_pi=False):
    """R3-05. Placa ilhada, servos, mancal, botão, chave e alça (e colunas do Pi no robô 4)."""
    y0, y1 = Y_TAMPO
    t = placa_arred(LARG_PLACA, y1 - y0, E_PLACA, 14.0, 0, (y0 + y1) / 2, Z_TAMPO)
    partes, furos = [t], []
    for x, y in FUROS_PLACA_ILHADA:
        r, f = P.ressalto_parafuso(x, y, Z_TAMPO_TOPO, 5.0)
        partes.append(r)
        furos.append(f)
    for s in (-1, 1):
        furos.append(caixa(E_BRACO + 3.0, 36.0, 10.0, s * (X_BRACO + E_BRACO / 2), y1, Z_TAMPO - 1))
    for x in (-X_COLUNA, X_COLUNA):
        for y in Y_COLUNAS:
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_TAMPO - 1, 20))
    if not com_pi:               # no robô 4 o botão e a chave sobem para o andar do Pi (ficam visíveis)
        furos += P.painel_furos_botao_chave(POS_BOTAO, POS_CHAVE, z0=Z_TAMPO - 1)
    for x in (-(ALCA_LARG / 2 - ALCA_ESP / 2), ALCA_LARG / 2 - ALCA_ESP / 2):
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, ALCA_Y, Z_TAMPO - 1, 16))
    for x, y in FUROS_SUPORTE_SERVO + FUROS_MANCAL:
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, y, Z_TAMPO - 1, 16))
    furos.append(rasgo(30.0, 7.0, 10, 0, 40.0, Z_TAMPO - 1))
    for lado in (-1, 1):
        furos.append(rasgo(30.0, 7.0, 10, lado * 44.0, -40.0, Z_TAMPO - 1, 90))
    if com_pi:
        for x, y in FUROS_COLUNAS_PI:
            furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, y, Z_TAMPO - 1, 16))
        for x, y in FUROS_CAMERA:        # parafuso vem de baixo e rosqueia na cunha
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_TAMPO - 1, 16))
    return menos(uniao(partes), furos)


# robô 4 usa estes furos (definidos aqui para o tampo ser um só)
FUROS_COLUNAS_PI = [(sx * 44.0, y) for sx in (-1, 1) for y in (-64.0, -18.0)]
FUROS_CAMERA = [(-53.0, 55.0)]     # robô 4: parafuso da cunha da câmera (por fora do braço esquerdo)


def m_servo_elevacao():
    M = np.eye(4)
    M[:3, :3] = np.array([[0, 0, -1], [1, 0, 0], [0, 1, 0]], float)
    M[:3, 3] = [X_EIXO_SERVO + 30.0, Y_PIVO - 5.2, Z_PIVO]
    return M


def suporte_servo_elevacao():
    """R3-06. Placa vertical que segura o servo de elevação (MG90S) pelas orelhas."""
    xf = X_FACE_SUPORTE
    placa = caixa(3.0, 40.0, Z_PIVO + 7.0 - Z_TAMPO_TOPO, xf + 1.5, SERVO_Y_CORPO, Z_TAMPO_TOPO)
    pe = caixa(14.0, 40.0, 3.0, xf + 7.0, SERVO_Y_CORPO, Z_TAMPO_TOPO)
    janela = caixa(10.0, 22.8, 12.4, xf + 1.5, SERVO_Y_CORPO, Z_PIVO - 6.2)
    furos = [cilindro(0.85, 10.0, (xf + 1.5, SERVO_Y_CORPO + s * 13.9, Z_PIVO), "x", 12) for s in (-1, 1)]
    furos += [cilindro_base(P.FURO_M3_PASSANTE / 2, 8, x, y, Z_TAMPO_TOPO - 1, 16) for x, y in FUROS_SUPORTE_SERVO]
    return menos(uniao([placa, pe]), [janela] + furos)


def mancal():
    """R3-07. Mancal do lado direito (o braço gira num parafuso M3)."""
    x0 = X_MANCAL
    placa = caixa(4.0, 26.0, Z_PIVO + 9.0 - Z_TAMPO_TOPO, x0 + 2.0, Y_PIVO, Z_TAMPO_TOPO)
    pe = caixa(9.5, 26.0, 3.0, x0 + 4.75, Y_PIVO, Z_TAMPO_TOPO)
    furo = cilindro(P.FURO_M3_ROSCA / 2, 10.0, (x0 + 2.0, Y_PIVO, Z_PIVO), "x", 16)
    furos = [cilindro_base(P.FURO_M3_PASSANTE / 2, 8, x, y, Z_TAMPO_TOPO - 1, 16) for x, y in FUROS_MANCAL]
    return menos(uniao([placa, pe]), [furo] + furos)


# ================================================================== GARRA
# Referencial da garra: centro da bola na origem, braço indo para -Y até o
# pivô em (0, -L, 0). Engrenagens de 20 dentes, módulo 1 (Ø20 primitivo),
# em x = ±10, em cima da barra; o servo da pinça gira a da esquerda.
Y_BARRA = -(R_BOLA + 8.0)
Y_ENG = Y_BARRA - 4.0
X_ENG = 10.0
Z_ENG = (6.0, 11.0)           # espessura das engrenagens
X_DEDO = R_BOLA + 1.0
DEDO_Y = (-30.0, 10.0)
DEDO_Z = 15.0


def engrenagem(dentes=20, modulo=1.0, espessura=5.0, furo=0.0):
    """Engrenagem de dentes trapezoidais (imprime bem em módulo 1)."""
    rp = dentes * modulo / 2
    ra, rr = rp + modulo, rp - 1.25 * modulo
    pts = []
    for i in range(dentes):
        a0 = 2 * math.pi * i / dentes
        passo = 2 * math.pi / dentes
        for frac, r in ((0.0, rr), (0.18, rr), (0.32, ra), (0.68, ra), (0.82, rr)):
            a = a0 + frac * passo
            pts.append((r * math.cos(a), r * math.sin(a)))
    g = poligono(pts).extrude(espessura)
    if furo:
        g = g - cilindro_base(furo / 2, espessura + 2, 0, 0, -1, 24)
    return g


def _placa_mordente(x0):
    comp = DEDO_Y[1] - DEDO_Y[0]
    m = retangulo_arred(comp, 2 * DEDO_Z, 9.0).extrude(3.2)
    M = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)
    m = m.transform(M).translate([0, (DEDO_Y[0] + DEDO_Y[1]) / 2, 0])
    return m.translate([x0, 0, 0]) if x0 > 0 else m.translate([x0 - 3.2, 0, 0])


def garra_braco():
    """R3-08. Braço em U + barra + torre do servo da pinça + furo do eixo da
    engrenagem direita. Plano do U na mesa; suporte só embaixo da plataforma."""
    L = L_BRACO
    y_ini, y_fim = -L - 7.0, Y_BARRA
    bracos = [caixa(E_BRACO, y_fim - y_ini, 10.0, s * (X_BRACO + E_BRACO / 2), (y_ini + y_fim) / 2, -5.0)
              for s in (-1, 1)]
    pontas = [cilindro(7.0, E_BRACO, (s * (X_BRACO + E_BRACO / 2), -L, 0), "x", 32) for s in (-1, 1)]
    barra = caixa(2 * (X_BRACO + E_BRACO), 8.0, 10.0, 0, Y_BARRA - 4.0, -5.0)
    # servo da pinça de ponta-cabeça sobre a engrenagem esquerda; a plataforma
    # das orelhas sai de um poste no braço esquerdo, por trás das engrenagens
    y_c = Y_ENG - 5.2
    z_orelha = Z_HORN + 30.0 - 18.2
    x_esq = -(X_BRACO + E_BRACO)
    poste = caixa(E_BRACO, 12.0, z_orelha - 5.0 + 0.5, -(X_BRACO + E_BRACO / 2), y_c - 11.0, 4.5)
    plataforma = caixa(-x_esq - 1.0, 34.0, 3.8, (x_esq - 1.0) / 2, y_c, z_orelha - 3.8)
    arruela = cilindro_base(3.0, Z_ENG[0] - 5.0 + 0.5, X_ENG, Y_ENG, 4.5, 20)   # apoio da engrenagem direita
    peca = uniao(bracos + pontas + [barra, poste, plataforma, arruela])
    furos = [cilindro(P.FURO_M3_PASSANTE / 2, 20.0, (s * (X_BRACO + E_BRACO / 2), -L, 0), "x", 16) for s in (-1, 1)]
    furos += [cilindro(0.9, 20.0, (-(X_BRACO + E_BRACO / 2), -L + dy, 0), "x", 12) for dy in (-7.0, 7.0)]
    furos.append(caixa(12.4, 22.8, 12.0, -X_ENG, y_c, z_orelha - 8.0))
    furos += [cilindro_base(0.85, 10.0, -X_ENG, y_c + s * 13.9, z_orelha - 6.0, 12) for s in (-1, 1)]
    furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 30.0, X_ENG, Y_ENG, -8.0, 16))    # eixo M3 da engrenagem direita
    return menos(peca, furos)


Z_HORN = Z_ENG[1] + 2.0              # horn do servo em cima da engrenagem esquerda


def garra_mordente(lado):
    """R3-09 (esquerdo, no horn do servo) e R3-10 (direito, no eixo M3).

    Engrenagem + braço + placa do mordente numa peça. A engrenagem e o braço
    ficam no mesmo plano: a peça imprime de ponta-cabeça, com a face de cima
    da engrenagem na mesa e a placa do mordente em pé. Sem suporte."""
    xe = lado * X_ENG
    esp = Z_ENG[1] - Z_ENG[0]
    eng = engrenagem(20, 1.0, esp).rotate([0, 0, 9.0 if lado > 0 else 0.0]).translate([xe, Y_ENG, Z_ENG[0]])
    x_placa = lado * (X_DEDO + 1.6)
    braco = uniao([caixa(6.0, abs(DEDO_Y[0] - Y_ENG) + 3.0, esp, xe + lado * 4.0, (DEDO_Y[0] + Y_ENG) / 2, Z_ENG[0]),
                   caixa(abs(x_placa - xe) + 2.0, 6.0, esp, (x_placa + xe) / 2, DEDO_Y[0] + 3.0, Z_ENG[0])])
    placa = _placa_mordente(lado * X_DEDO)
    placa = placa ^ caixa(20.0, 80.0, Z_ENG[1] + DEDO_Z, lado * (X_DEDO + 1.6), 0, -DEDO_Z)   # topo da placa = topo da engrenagem
    peca = uniao([eng, braco, placa])
    furo = cilindro_base(1.1 if lado < 0 else P.FURO_M3_PASSANTE / 2, 20, xe, Y_ENG, 0.0, 16)
    return peca - furo


def pose_garra(ang):
    return matriz(0, Y_PIVO, Z_PIVO, rx=ang) @ matriz(0, L_BRACO, 0)


def add_garra(m, ang, etapa, com_vitima=False):
    Mg = pose_garra(ang)
    m.add_impressa("R3-08", "Garra: braço em U", garra_braco().transform(Mg[:3, :]), etapa, (0, 30, 75),
                   (-ang, 0, 0), "Plano do U na mesa. Suporte só embaixo da plataforma do servo.", grupo="garra")
    m.add_impressa("R3-09", "Garra: mordente esquerdo", garra_mordente(-1).transform(Mg[:3, :]), etapa,
                   (-20, 35, 85), (180 - ang, 0, 0), "De ponta-cabeça: engrenagem na mesa, placa em pé.", grupo="garra")
    m.add_impressa("R3-10", "Garra: mordente direito", garra_mordente(1).transform(Mg[:3, :]), etapa,
                   (20, 35, 85), (180 - ang, 0, 0), "De ponta-cabeça: engrenagem na mesa, placa em pé.", grupo="garra")
    Ms = Mg @ matriz(-X_ENG, Y_ENG - 5.2, Z_HORN + 30.0, rx=180, rz=90)
    m.add("Servo da pinça (SG90)", C.servo_sg90(), "comprada", etapa, (-15, 30, 100), Ms, grupo="garra")
    m.add("Microchave (bola na garra)", C.microchave(), "comprada", etapa, (0, 30, 85),
          Mg @ matriz(0, Y_BARRA, -3.0, rx=-90), grupo="garra")
    # uma tira em cada mordente, na altura do centro da bola: a esfera encosta em
    # cada face num ponto só, então as duas tiras no mesmo mordente não fechariam
    for lado, nome in ((1, "direito"), (-1, "esquerdo")):
        m.add(f"Contato de cobre (mordente {nome})", C.fita_cobre(0.3, 22.0, 10.0), "fixacao", etapa, (0, 30, 85),
              Mg @ matriz(lado * (X_DEDO - 0.15), -6.0, 0.0), grupo="garra")
    if com_vitima:
        tipo = com_vitima if isinstance(com_vitima, str) else "viva"
        m.add(f"Vítima {tipo}", C.vitima(tipo, 2 * R_BOLA), "contexto", 99, (0, 0, 0), Mg @ matriz(0, 0, -R_BOLA))
    return Mg


# =============================================================== MONTAGEM
def montar(pose="carregar", com_vitima=False, nome="Robô 3 - Avançado (ESP32-S3)", cor=COR_R3, prefixo="R3",
           com_pi=False, lipo=None):
    ang = {"carregar": ANG_CARREGAR, "pegar": ANG_PEGAR, "soltar": ANG_SOLTAR}[pose]
    m = Montagem(nome, cor)
    m.descrever_etapa(1, "4 motores N20 nos berços e presilhas", "iso_baixo")
    m.descrever_etapa(2, "Rodas de 43 mm")
    m.descrever_etapa(3, "Barra QTR, sensores de cor e laser no bloco; bloco embaixo da base", "iso_baixo")
    m.descrever_etapa(4, "Ultrassom da frente e laser do lado")
    m.descrever_etapa(5, "LiPo 2S, step-down, MPU6050 e multiplexador TCA9548A")
    m.descrever_etapa(6, "Colunas e tampo")
    m.descrever_etapa(7, "Placa ilhada (ESP32-S3 e 2x TB6612), botão, chave e buzzer")
    m.descrever_etapa(8, "Servo de elevação, mancal e garra")
    m.descrever_etapa(9, "Alça")

    def cod(n):
        return f"{prefixo}-{n}"

    m.add_impressa(cod("01"), "Placa base", placa_base(), 1, (0, 0, -30), (180, 0, 0),
                   "De cabeça para baixo (berços para cima), sem suporte.")
    for nome_m, lado, yw in motores():
        rz = 0 if lado > 0 else 180
        m.add(f"Motor N20 {nome_m}", C.motor_n20(), "comprada", 1, (lado * 30, 0, -25),
              matriz(lado * X_FACE_N20, yw, Z_EIXO, rz=rz))
        m.add(f"Roda {nome_m}", C.roda_n20(2 * R_RODA, L_RODA), "comprada", 2, (lado * 45, 0, 0),
              matriz(lado * (X_FACE_N20 + FOLGA_RODA + L_RODA / 2), yw, Z_EIXO))
    for k, pr in enumerate(presilhas_n20()):
        m.add_impressa(cod("02"), f"Presilha do N20 {k + 1}", pr, 1, (0, 0, -45), (0, 0, 0), "Face de baixo na mesa.")
    m.add_impressa(cod("03"), "Bloco de sensores", bloco_sensores(), 3, (0, 25, -60), (0, 0, 0),
                   "Fundo na mesa, sem suporte.")
    # barra girada 180°: a fileira de pinos fica para trás, longe do para-choque
    m.add("Barra QTR-8A", C.qtr8a_clone(), "comprada", 3, (0, 25, -40),
          matriz(0, Y_QTR - 1.5, Z_LEITURA_QTR + 1.7, rz=180))
    for lado, x in zip(("esquerdo", "direito"), X_COR):
        m.add(f"TCS34725 chão {lado}", C.tcs34725_modulo(), "comprada", 3, (0, 25, -40),
              matriz(x, Y_COR, Z_LEITURA_COR + 0.8))
    y1 = Y_BLOCO[1]
    y_atras_para = y1 - 6.0               # face de trás da parede do para-choque
    m.add("VL53L0X frente", C.vl53l0x(), "comprada", 3, (0, 45, -20), matriz(0, y_atras_para - 2.8, Z_VL_FRENTE))
    m.add_impressa(cod("11"), "Suporte do ultrassom", P.suporte_hcsr04(Y_US_FRENTE + 1.6, Z_US, Z_BASE_TOPO, None),
                   4, (0, 40, 0), (-90, 0, 0), "Deitado, face da frente na mesa.")
    m.add("HC-SR04 frente", C.hc_sr04(), "comprada", 4, (0, 30, 0), matriz(0, Y_US_FRENTE, Z_US))
    m.add_impressa(cod("04"), "Suporte do laser do lado", suporte_laser_lado(), 4, (35, 0, 0), (0, 0, 0),
                   "Aba na mesa, sem suporte.")
    m.add("VL53L0X lado", C.vl53l0x(), "comprada", 4, (30, 0, 0),
          matriz(LARG_PLACA / 2 - 4.0 + 2.0, Y_VL_LADO, Z_BASE_TOPO + 15.0, rz=-90))
    m.add_impressa(cod("14"), "Suporte do sensor de cor da frente", suporte_cor_frente(), 4, (-10, 35, 0), (-90, 0, 0),
                   "Deitado, face da frente na mesa.")
    m.add("TCS34725 frente", C.tcs34725_modulo(), "comprada", 4, (-10, 30, 0),
          matriz(POS_COR_FRENTE[0], Y_BASE[1] - 1.0 - 3.0, POS_COR_FRENTE[1], rx=90))
    lp = lipo or LIPO
    m.add("LiPo 2S", C.lipo_2s(**lp), "comprada", 5, (0, -10, 30), matriz(0, Y_LIPO, Z_BASE_TOPO))
    m.add("Step-down 5 V (servos e ESP32)", C.buck_lm2596(), "comprada", 5, (0, 0, 30), matriz(*BUCK_POS, Z_BASE_TOPO + 3.0))
    m.add("MPU6050", C.mpu6050(), "comprada", 5, (0, 0, 30), matriz(*MPU_POS, Z_BASE_TOPO + 1.0))
    for k, (x, y) in enumerate([(x, y) for x in (-X_COLUNA, X_COLUNA) for y in Y_COLUNAS]):
        m.add_impressa(cod("12"), f"Coluna {k + 1}", P.coluna(ALT_COLUNA, 9.0, P.FURO_M3_ROSCA, x, y, Z_BASE_TOPO), 6,
                       (0, 0, 45), (0, 0, 0), "Em pé. Pode trocar por espaçador M3 x 30.")
    m.add_impressa(cod("05"), "Tampo", tampo(com_pi), 6, (0, 0, 65), (0, 0, 0), "Face de baixo na mesa.")
    px, py = PLACA_ILHADA_C
    zc = Z_PLACA_ILHADA + 1.6 + 8.5
    m.add("Placa ilhada 5x7", C.placa_ilhada(50, 70), "comprada", 7, (0, 0, 85), matriz(px, py, Z_PLACA_ILHADA))
    m.add("ESP32-S3-DevKitC-1", C.esp32_s3_devkitc1(), "comprada", 7, (0, 0, 95), matriz(px - 11.0, py - 2.0, zc))
    m.add("Ponte H TB6612FNG esquerda", C.tb6612(), "comprada", 7, (0, 0, 95), matriz(px + 13.5, py + 13.0, zc))
    m.add("Ponte H TB6612FNG direita", C.tb6612(), "comprada", 7, (0, 0, 95), matriz(px + 13.5, py - 13.0, zc))
    m.add("Multiplexador TCA9548A", C.tca9548a(), "comprada", 5, (0, 0, 30), matriz(*TCA_POS, Z_BASE_TOPO + 3.0))
    if not com_pi:
        m.add("Botão INICIAR 16 mm", C.botao_16mm("verde"), "comprada", 7, (0, 0, 85), matriz(*POS_BOTAO, Z_TAMPO_TOPO))
        m.add("Chave liga/desliga", C.chave_gangorra(), "comprada", 7, (0, 0, 85), matriz(*POS_CHAVE, Z_TAMPO_TOPO))
    m.add("Buzzer", C.buzzer_12mm(), "comprada", 7, (0, 0, 85), matriz(0, -88.0, Z_TAMPO_TOPO))
    m.add_impressa(cod("06"), "Suporte do servo de elevação", suporte_servo_elevacao(), 8, (-20, 0, 55), (0, -90, 0),
                   "Deitado (placa vertical na mesa).")
    m.add("Servo de elevação (MG90S)", C.servo_sg90(metal=True), "comprada", 8, (-30, 0, 55), m_servo_elevacao())
    m.add_impressa(cod("07"), "Mancal do braço", mancal(), 8, (20, 0, 55), (0, 90, 0), "Deitado.")
    add_garra(m, ang, 8, com_vitima)
    for it in m.itens:                       # códigos da garra seguem o prefixo do robô
        if it.codigo.startswith("R3-") and prefixo != "R3":
            it.codigo = prefixo + it.codigo[2:]
    m.add_impressa(cod("13"), "Alça", P.alca_arco(ALCA_LARG, ALCA_ALT, ALCA_ESP, 12.0).translate([0, ALCA_Y, Z_TAMPO_TOPO]),
                   9, (0, 0, 110), (90, 0, 0), "Deitada (arco na mesa).")
    return m


def imagens_garra(montar_fn, prefixo_img, vitima="viva"):
    """Garra pegando e soltando. Vítima viva vai para a área verde, morta para a vermelha."""
    area = "verde" if vitima == "viva" else "vermelho"

    def _f(_m, pasta_img):
        from cad import render as R
        for pose in ("pegar", "soltar"):
            mm = montar_fn(pose, com_vitima=vitima)
            if pose == "soltar":
                y_face = Y_PARACHOQUE + 0.5
                mm.add("Área de resgate", A.area_resgate_n2(area, (0.0, y_face + 212.13), -135.0), "contexto", 99)
            R.renderizar(mm, os.path.join(pasta_img, f"{prefixo_img}_garra_{pose}.png"), "lado", 1400, 1000)
            R.renderizar(mm, os.path.join(pasta_img, f"{prefixo_img}_garra_{pose}_iso.png"), "iso", 1400, 1000)
    return _f


def conferir_garra(montar_fn):
    for pose in ("pegar", "soltar"):
        mm = montar_fn(pose)
        gar = [i for i in mm.itens if i.grupo == "garra"]
        resto = [i for i in mm.itens if i.grupo != "garra" and i.tipo in ("impressa", "comprada")]
        bateu = []
        for a in gar:
            for b in resto:
                v = (a.man ^ b.man).volume()
                if v > 1.0:
                    bateu.append((a.nome, b.nome, round(v, 1)))
        z_min = min(float(i.man.bounding_box()[2]) for i in gar)
        print(f"   garra em '{pose}': {'sem colisão' if not bateu else bateu}; ponto mais baixo da garra z={z_min:.1f} mm")


def filtro_interf(a, b):
    """Roda no eixo do motor e engrenagens engrenadas são encostos de propósito."""
    na, nb = a.nome.split()[0], b.nome.split()[0]
    if {na, nb} == {"Motor", "Roda"}:
        return False
    if "mordente" in a.nome and "mordente" in b.nome:
        return False
    return True


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    print(f"pivô y={Y_PIVO:.1f} z={Z_PIVO:.1f}, braço {L_BRACO:.1f} mm, pegar {ANG_PEGAR:.1f}°, soltar {ANG_SOLTAR:.1f}°")
    from cad.conferir import conferir_e_exportar  # noqa: E402
    m = montar("carregar")
    conferir_e_exportar(m, AQUI, "robo3", rapido=rapido, filtro_interf=filtro_interf,
                        extra_imagens=[imagens_garra(montar, "robo3", vitima="morta")], excluir_vao=("Roda", "Bloco"))
    conferir_garra(montar)
