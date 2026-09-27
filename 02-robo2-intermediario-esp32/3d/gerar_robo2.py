"""Robô 2 - Intermediário (ESP32 + TB6612FNG + 2 motores N20 300 rpm).

Gera as peças para imprimir, a montagem, as conferências (inclusive da garra
nas 3 posições) e as imagens.

    python gerar_robo2.py            tudo
    python gerar_robo2.py --rapido   só STL, GLB e conferências

Tração 2WD: duas rodas de 43 mm no meio e um patim na frente (o fundo do bloco
de sensores) que encosta no chão. O centro de massa fica um pouco à frente do
eixo, então o robô apoia nas duas rodas e no patim. Atrás tem um patim de
reserva, 2 mm acima do chão, que só encosta se o robô inclinar para trás.

Garra do Nível 2 (a área de resgate tem parede de 6 cm): braço em U com dois
servos. O servo de elevação gira o braço inteiro em torno de um eixo na frente
do tampo; o servo da pinça fecha o mordente móvel contra o fixo. A posição do
eixo sai de uma conta (resolver_pivo): ele fica à mesma distância da bola no
chão (pegar) e do ponto de soltar, acima da parede e além dela.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "05-comum"))

from cad import arena as A                # noqa: E402
from cad import componentes as C          # noqa: E402
from cad import pecas_comuns as P         # noqa: E402
from cad.geo import (caixa, cilindro, cilindro_base, extrudar_perfil, matriz,  # noqa: E402
                     menos, placa_arred, rasgo, retangulo_arred, uniao)
from cad.montagem import Montagem         # noqa: E402

# =============================================================== PARÂMETROS
COR_R2 = "#2a78d6"          # azul (PLA)

R_RODA, L_RODA = 21.5, 19.0          # roda 43 mm da lista (largura CONFERIR)
X_FACE_N20 = 58.0                    # face de saída da caixa do N20 (lado da roda)
FOLGA_RODA = 1.5
N20_COMP = 26.5
Z_EIXO = R_RODA
Y_EIXO = -10.0                       # eixo 10 mm atrás do meio: centro de massa fica à frente dele
Z_BASE = Z_EIXO + 5.0 + 0.3          # fundo da placa base: topo do N20 + folga
E_PLACA = 3.0
Z_BASE_TOPO = Z_BASE + E_PLACA
ALT_COLUNA = 32.0
Z_TAMPO = Z_BASE_TOPO + ALT_COLUNA
Z_TAMPO_TOPO = Z_TAMPO + E_PLACA

LARG_PLACA = 114.0
Y_BASE = (-100.0, 84.0)
Y_TAMPO = (-98.0, 92.0)

# sensores de chão: 5 TCRT5000 na frente e 2 TCS34725 atrás deles
Y_IR = 75.0
PASSO_IR = 14.5
X_IR = tuple(PASSO_IR * k for k in (-2, -1, 0, 1, 2))
Z_LEITURA_IR = 5.0
Y_COR = 36.0
X_COR = (-18.5, 18.5)
Z_LEITURA_COR = 8.0
Z_PATIM = 0.0                        # o patim da frente encosta no chão
XM_BLOCO = 42.2                      # mais largo na frente: parafusos fora dos módulos das pontas
Y_BLOCO = (22.0, 84.0)
PARAF_BLOCO = ((-39.9, 81.0), (39.9, 81.0), (0.0, 26.0))

# ultrassons: frente (obstáculo e parede) e lado direito (seguir parede)
Y_US_FRENTE, Z_US = 76.0, 45.0       # face de trás da placa do HC-SR04 da frente
Y_US_LADO = -48.0
X_SUP_LADO = 48.0                    # face de trás da placa do suporte lateral

X_COLUNA, Y_COLUNAS = 50.0, (56.0, -90.0)
Y_BATERIA = -28.0                    # bateria bem para a frente: centro de massa à frente do eixo
MPU_POS = (38.0, 10.0)
BUCK_POS = (-37.0, -30.0)

# garra
R_BOLA = 25.0                        # vítima de 50 mm (a de 40 também cabe)
PEGAR = (120.0, 22.0)                # centro da bola no chão, à frente do bloco
SOLTAR = (145.0, 95.0)               # centro da bola acima da parede de 60 mm
Z_PIVO = 78.0
Y_PIVO, L_BRACO, ANG_PEGAR, ANG_SOLTAR = P.resolver_pivo(PEGAR, SOLTAR, Z_PIVO)
ANG_CARREGAR = 100.0                 # dobrada para cima e para trás
X_BRACO = 42.0                       # braços do U em x = ±(42..47)
E_BRACO = 5.0
X_EIXO_SERVO = -X_BRACO + 1.0        # ponta do eixo do servo de elevação (horn encosta no braço)

POS_BOTAO = (-45.0, -74.0)       # a porca do botão (Ø20) precisa passar longe da coluna de trás
POS_CHAVE = (45.0, -80.0)
ALCA_LARG, ALCA_ALT, ALCA_ESP = 106.0, 48.0, 6.0
ALCA_Y = -8.0

# placa ilhada 7 x 9 cm: o ESP32 de 30 pinos tem as fileiras a 25,4 mm (1,0"), então
# ESP32 e TB6612 lado a lado não cabem numa 5 x 7 (ver eletrica/placa_ilhada.svg)
PLACA_ILHADA = (70.0, 90.0)
PLACA_ILHADA_C = (0.0, -48.0)
FUROS_PLACA_ILHADA = [(PLACA_ILHADA_C[0] + sx * 31.0, PLACA_ILHADA_C[1] + sy * 41.0)
                      for sx in (-1, 1) for sy in (-1, 1)]
Z_PLACA_ILHADA = Z_TAMPO_TOPO + 5.0

# servo de elevação: eixo em X apontando para fora (-X), corpo para dentro.
# Orelhas do SG90 ficam entre 15,7 e 18,2 mm da base do corpo.
SERVO_Y_CORPO = Y_PIVO - 5.2
X_FACE_SUPORTE = X_EIXO_SERVO + 30.0 - 15.7      # face onde as orelhas encostam
X_PE_SUPORTE = X_FACE_SUPORTE + 9.0
FUROS_SUPORTE_SERVO = [(X_PE_SUPORTE, SERVO_Y_CORPO - 14.0), (X_PE_SUPORTE, SERVO_Y_CORPO + 14.0)]
X_MANCAL = X_BRACO + E_BRACO + 0.5
FUROS_MANCAL = [(X_MANCAL + 5.5, Y_PIVO - 9.0), (X_MANCAL + 5.5, Y_PIVO + 9.0)]   # pé por fora do braço


# =================================================================== PEÇAS
def x_centro_motor(lado):
    return lado * (X_FACE_N20 - N20_COMP / 2)


def placa_base():
    """R2-01. Berços dos N20 embaixo, patim traseiro, topo liso (imprime de
    cabeça para baixo, sem suporte)."""
    y0, y1 = Y_BASE
    placa = placa_arred(LARG_PLACA, y1 - y0, E_PLACA, 6.0, 0, (y0 + y1) / 2, Z_BASE)
    partes, furos = [placa], []
    for lado in (-1, 1):
        par, fu = P.berco_n20(x_centro_motor(lado), Y_EIXO, Z_BASE, N20_COMP)
        partes.append(par)
        furos += fu
    # patim de trás: 2 mm acima do chão, rampa dos dois lados
    patim = extrudar_perfil([(-96.0, Z_BASE + 0.5), (-90.0, 2.0), (-76.0, 2.0), (-70.0, Z_BASE + 0.5)],
                            24.0, "yz", -12.0)
    partes.append(patim)
    for x in (-X_COLUNA, X_COLUNA):
        for y in Y_COLUNAS:
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 20))
    for x, y in PARAF_BLOCO:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 16))
    for x in (-19.0, 19.0):      # suporte do US da frente
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, Y_US_FRENTE + 1.6 + 3.0 - 7.0 - 1.0, Z_BASE - 1, 16))
    for y in (-19.0, 19.0):      # suporte do US do lado
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, X_SUP_LADO - 5.0, Y_US_LADO + y, Z_BASE - 1, 16))
    for x in (-23.5, 23.5):      # abraçadeiras da bateria
        for y in (Y_BATERIA - 20.0, Y_BATERIA + 20.0):
            furos.append(P.rasgo_abracadeira(x, y, Z_BASE - 1, E_PLACA + 2))
    furos.append(rasgo(24.0, 8.0, 10, 0, 62.0, Z_BASE - 1))            # fios dos sensores
    for lado in (-1, 1):
        furos.append(cilindro_base(4.0, 10, lado * 28.0, Y_EIXO, Z_BASE - 1, 24))  # fios dos motores
    furos.append(rasgo(16.0, 7.0, 10, -35.0, -76.0, Z_BASE - 1, 90))  # fios da bateria
    return menos(uniao(partes), furos)


def presilhas_n20():
    """R2-02 (2x). Presilhas que fecham os N20 por baixo."""
    return [P.presilha_n20(x_centro_motor(lado), Y_EIXO, Z_EIXO, N20_COMP) for lado in (-1, 1)]


def bloco_sensores():
    """R2-03. Bandeja dos 5 TCRT5000 e dos 2 TCS34725; o fundo é o patim da frente."""
    y0, y1 = Y_BLOCO
    xm = XM_BLOCO
    z_ir = Z_LEITURA_IR + 7.0
    z_cor = Z_LEITURA_COR + 0.8
    h = z_ir - Z_PATIM
    bandeja = caixa(2 * xm, y1 - y0, h, 0, (y0 + y1) / 2, Z_PATIM)
    chf = extrudar_perfil([(y1 - h, Z_PATIM), (y1 + 0.01, Z_PATIM), (y1 + 0.01, Z_PATIM + h)], 2 * xm + 2, "yz", -xm - 1)
    cht = extrudar_perfil([(y0 - 0.01, Z_PATIM), (y0 + h * 0.5, Z_PATIM), (y0 - 0.01, Z_PATIM + h * 0.5)],
                          2 * xm + 2, "yz", -xm - 1)
    bandeja = bandeja - chf - cht
    faixa_cor = (Y_COR - 13.0, Y_COR + 13.0)
    bandeja = bandeja - caixa(2 * xm + 2, faixa_cor[1] - faixa_cor[0], 20.0, 0, Y_COR, z_cor)
    yp0, yp1 = y0 + h * 0.5 + 2.0, y1 - h - 1.0
    paredes = [caixa(2.4, yp1 - yp0, Z_BASE - (Z_PATIM + 2.0), s * (xm - 1.2), (yp0 + yp1) / 2, Z_PATIM + 2.0)
               for s in (-1, 1)]
    ressaltos = []
    for x, y in PARAF_BLOCO:     # começa no topo da bandeja: nada aparece por baixo do chanfro
        z0 = (z_cor if faixa_cor[0] <= y <= faixa_cor[1] else z_ir) - 0.5
        ressaltos.append(cilindro_base(3.6, Z_BASE - z0, x, y, z0, 28))
    peca = uniao([bandeja] + paredes + ressaltos)
    furos = []
    for x in X_IR:
        furos.append(caixa(12.0, 7.0, 30, x, Y_IR, Z_PATIM - 5))
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 12, x, Y_IR - 13.0, z_ir - 8, 16))
    for x in X_COR:
        furos.append(caixa(14.0, 12.0, 30, x + 1.5, Y_COR, Z_PATIM - 5))
    for x, y in PARAF_BLOCO:
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 16, x, y, Z_BASE - 14, 16))
    return menos(peca, furos)


def suporte_us_lado():
    """R2-05. Suporte do HC-SR04 do lado direito (mesma peça do da frente, girada)."""
    s = P.suporte_hcsr04(0.0, Z_US, Z_BASE_TOPO, None)
    return s.rotate([0, 0, -90]).translate([X_SUP_LADO, Y_US_LADO, 0])


def tampo():
    """R2-06. Placa ilhada, suporte do servo de elevação, mancal, botão, chave e alça.

    A frente tem dois rasgos por onde os braços da garra descem para pegar a bola.
    """
    y0, y1 = Y_TAMPO
    t = placa_arred(LARG_PLACA, y1 - y0, E_PLACA, 6.0, 0, (y0 + y1) / 2, Z_TAMPO)
    partes, furos = [t], []
    for x, y in FUROS_PLACA_ILHADA:
        r, f = P.ressalto_parafuso(x, y, Z_TAMPO_TOPO, 5.0)
        partes.append(r)
        furos.append(f)
    for s in (-1, 1):            # rasgos dos braços da garra
        furos.append(caixa(E_BRACO + 3.0, 40.0, 10.0, s * (X_BRACO + E_BRACO / 2), y1, Z_TAMPO - 1))
    for x in (-X_COLUNA, X_COLUNA):
        for y in Y_COLUNAS:
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_TAMPO - 1, 20))
    furos += P.painel_furos_botao_chave(POS_BOTAO, POS_CHAVE, z0=Z_TAMPO - 1)
    for x in (-(ALCA_LARG / 2 - ALCA_ESP / 2), ALCA_LARG / 2 - ALCA_ESP / 2):
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, ALCA_Y, Z_TAMPO - 1, 16))
    for x, y in FUROS_SUPORTE_SERVO + FUROS_MANCAL:
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, y, Z_TAMPO - 1, 16))
    furos.append(rasgo(30.0, 7.0, 10, 0, 50.0, Z_TAMPO - 1))              # fios da frente
    for lado in (-1, 1):
        furos.append(rasgo(30.0, 7.0, 10, lado * 44.0, -40.0, Z_TAMPO - 1, 90))
    return menos(uniao(partes), furos)


def m_servo_elevacao():
    """Matriz do servo de elevação: x local -> +Y, y local -> +Z, z local -> -X."""
    M = np.eye(4)
    M[:3, :3] = np.array([[0, 0, -1], [1, 0, 0], [0, 1, 0]], float)
    M[:3, 3] = [X_EIXO_SERVO + 30.0, Y_PIVO - 5.2, Z_PIVO]
    return M


def suporte_servo_elevacao():
    """R2-07. Placa vertical que segura o servo de elevação pelas orelhas."""
    xf = X_FACE_SUPORTE
    alt = Z_PIVO + 12.0 - Z_TAMPO_TOPO
    placa = caixa(3.0, 40.0, alt, xf + 1.5, SERVO_Y_CORPO, Z_TAMPO_TOPO)
    pe = caixa(14.0, 40.0, 3.0, xf + 7.0, SERVO_Y_CORPO, Z_TAMPO_TOPO)
    janela = caixa(10.0, 22.8, 12.4, xf + 1.5, SERVO_Y_CORPO, Z_PIVO - 6.2)
    furos = [cilindro(0.85, 10.0, (xf + 1.5, SERVO_Y_CORPO + s * 13.9, Z_PIVO), "x", 12) for s in (-1, 1)]
    furos += [cilindro_base(P.FURO_M3_PASSANTE / 2, 8, x, y, Z_TAMPO_TOPO - 1, 16) for x, y in FUROS_SUPORTE_SERVO]
    return menos(uniao([placa, pe]), [janela] + furos)


def mancal():
    """R2-08. Mancal do lado direito: o braço gira num parafuso M3."""
    x0 = X_MANCAL
    placa = caixa(4.0, 26.0, Z_PIVO + 9.0 - Z_TAMPO_TOPO, x0 + 2.0, Y_PIVO, Z_TAMPO_TOPO)
    pe = caixa(9.5, 26.0, 3.0, x0 + 4.75, Y_PIVO, Z_TAMPO_TOPO)
    furo = cilindro(P.FURO_M3_ROSCA / 2, 10.0, (x0 + 2.0, Y_PIVO, Z_PIVO), "x", 16)
    furos = [cilindro_base(P.FURO_M3_PASSANTE / 2, 8, x, y, Z_TAMPO_TOPO - 1, 16) for x, y in FUROS_MANCAL]
    return menos(uniao([placa, pe]), [furo] + furos)


# ---------------------------------------------------------------- garra
# Referencial da garra: centro da bola na origem, braço indo para -Y até o
# pivô em (0, -L, 0); com o braço na horizontal, z local aponta para cima.
Y_BARRA = -(R_BOLA + 8.0)            # face da frente da barra (microchave cabe entre barra e bola)
X_DEDO = R_BOLA + 1.0                # face de dentro dos mordentes
DOB_DEDO = (-(R_BOLA + 8.0), -(R_BOLA + 1.0))   # eixo vertical do mordente móvel (x, y)
Z_HORN = 17.0                        # o mordente móvel pendura do horn, em cima
DEDO_Y = (Y_BARRA + 0.2, 10.0)       # mordentes vão da barra até 10 mm à frente do centro
DEDO_Z = 15.0                        # meia altura dos mordentes


def _placa_mordente(x0):
    """Placa do mordente no plano YZ, face de dentro em x0 (para +X ou -X)."""
    comp = DEDO_Y[1] - DEDO_Y[0]
    perfil = retangulo_arred(comp, 2 * DEDO_Z, 9.0)
    m = perfil.extrude(3.2)                    # (u=y, v=z, w=x)
    M = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)
    m = m.transform(M).translate([0, (DEDO_Y[0] + DEDO_Y[1]) / 2, 0])
    return m.translate([x0, 0, 0]) if x0 > 0 else m.translate([x0 - 3.2, 0, 0])


def garra_braco():
    """R2-09. Braço em U + barra + torre do servo da pinça, numa peça só.

    Imprime com o plano do U na mesa. A plataforma do servo fica em balanço:
    use suporte só embaixo dela (o resto sai sem suporte)."""
    L = L_BRACO
    y_ini, y_fim = -L - 7.0, Y_BARRA
    bracos = [caixa(E_BRACO, y_fim - y_ini, 10.0, s * (X_BRACO + E_BRACO / 2), (y_ini + y_fim) / 2, -5.0)
              for s in (-1, 1)]
    pontas = [cilindro(7.0, E_BRACO, (s * (X_BRACO + E_BRACO / 2), -L, 0), "x", 32) for s in (-1, 1)]
    barra = caixa(2 * (X_BRACO + E_BRACO), 8.0, 10.0, 0, Y_BARRA - 4.0, -5.0)
    xs, ys = DOB_DEDO
    # torre: plataforma na altura das orelhas do servo da pinça (servo de ponta-cabeça)
    y_c = ys - 5.2
    z_orelha = Z_HORN + 30.0 - 18.2
    alma = caixa(18.0, 8.0, z_orelha - 5.0, xs, Y_BARRA - 4.0, 5.0)
    plataforma = caixa(18.0, 34.0, 3.8, xs, y_c, z_orelha - 3.8)
    peca = uniao(bracos + pontas + [barra, alma, plataforma])
    furos = [cilindro(P.FURO_M3_PASSANTE / 2, 20.0, (s * (X_BRACO + E_BRACO / 2), -L, 0), "x", 16) for s in (-1, 1)]
    furos += [cilindro(0.9, 20.0, (-(X_BRACO + E_BRACO / 2), -L + dy, 0), "x", 12) for dy in (-7.0, 7.0)]
    furos.append(caixa(12.4, 22.8, 12.0, xs, y_c, z_orelha - 8.0))             # janela do corpo do servo
    furos += [cilindro_base(0.85, 10.0, xs, y_c + s * 13.9, z_orelha - 6.0, 12) for s in (-1, 1)]
    furos += [cilindro(P.FURO_M3_PASSANTE / 2, 20.0, (X_FIXO_FURO, Y_BARRA - 4.0, dz), "y", 16) for dz in (-3.0, 3.0)]
    return menos(peca, furos)


X_FIXO_FURO = X_DEDO - 3.5           # parafusos do mordente fixo (atravessam a barra em Y)


def garra_mordente_fixo():
    """R2-13. Mordente fixo (direita) com aba parafusada na frente da barra.

    Imprime com a aba na mesa e a placa em pé: sem suporte."""
    placa = _placa_mordente(X_DEDO)
    aba = caixa(X_DEDO + 3.2 - (X_DEDO - 8.0), 3.0, 18.0, (X_DEDO + 3.2 + X_DEDO - 8.0) / 2, Y_BARRA + 1.5, -9.0)
    peca = uniao([placa, aba])
    return menos(peca, [cilindro(P.FURO_M3_ROSCA / 2, 12.0, (X_FIXO_FURO, Y_BARRA + 1.5, dz), "y", 16)
                        for dz in (-3.0, 3.0)])


def garra_dedo():
    """R2-10. Mordente móvel (esquerda), pendurado no horn do servo da pinça.

    Imprime em pé (placa vertical); o reforço a 45 graus embaixo do cubo
    dispensa suporte."""
    xs, ys = DOB_DEDO
    cubo = cilindro_base(5.5, 4.0, xs, ys, Z_HORN - 4.0, 32)
    ponte = caixa(abs(xs) - X_DEDO, 7.0, 4.0, (xs - X_DEDO) / 2 - 1.6, ys + 1.0, Z_HORN - 4.0)
    placa = _placa_mordente(-X_DEDO)
    x_placa = -(X_DEDO + 3.2)
    balanco = x_placa - (xs - 5.5)
    reforco = extrudar_perfil([(x_placa + 0.5, Z_HORN - 4.0 - balanco), (x_placa + 0.5, Z_HORN - 4.0),
                               (xs - 5.5, Z_HORN - 4.0)], 8.0, "xz", ys - 4.0)
    peca = uniao([cubo, ponte, placa, reforco])
    return peca - cilindro_base(1.1, 10, xs, ys, Z_HORN - 6.0, 12)


def pose_garra(ang):
    """Matriz da garra: gira ang (graus) em torno do eixo X do pivô."""
    return matriz(0, Y_PIVO, Z_PIVO, rx=ang) @ matriz(0, L_BRACO, 0)


# =============================================================== MONTAGEM
def montar(pose="carregar", com_vitima=False):
    ang = {"carregar": ANG_CARREGAR, "pegar": ANG_PEGAR, "soltar": ANG_SOLTAR}[pose]
    m = Montagem("Robô 2 - Intermediário (ESP32)", COR_R2)
    m.descrever_etapa(1, "Motores N20 nos berços e presilhas (2 parafusos M3 x 10 cada)", "iso_baixo")
    m.descrever_etapa(2, "Rodas de 43 mm")
    m.descrever_etapa(3, "Sensores de chão no bloco e bloco embaixo da base", "iso_baixo")
    m.descrever_etapa(4, "Ultrassom da frente e do lado direito")
    m.descrever_etapa(5, "Bateria 2x 18650, step-down e MPU6050")
    m.descrever_etapa(6, "Colunas e tampo")
    m.descrever_etapa(7, "Placa ilhada 7x9 (ESP32, TB6612 e buzzer), botão e chave")
    m.descrever_etapa(8, "Servo de elevação, mancal e garra")
    m.descrever_etapa(9, "Alça")

    m.add_impressa("R2-01", "Placa base", placa_base(), 1, (0, 0, -30), (180, 0, 0),
                   "Imprimir de cabeça para baixo (berços para cima), sem suporte.")
    for lado, nome in ((-1, "esquerdo"), (1, "direito")):
        rz = 0 if lado > 0 else 180
        m.add(f"Motor N20 {nome}", C.motor_n20(), "comprada", 1, (lado * 30, 0, -25),
              matriz(lado * X_FACE_N20, Y_EIXO, Z_EIXO, rz=rz))
        xr = lado * (X_FACE_N20 + FOLGA_RODA + L_RODA / 2)
        m.add(f"Roda {nome}", C.roda_n20(2 * R_RODA, L_RODA), "comprada", 2, (lado * 45, 0, 0),
              matriz(xr, Y_EIXO, Z_EIXO))
    for k, pr in enumerate(presilhas_n20()):
        m.add_impressa("R2-02", f"Presilha do N20 {k + 1}", pr, 1, (0, 0, -45), (0, 0, 0),
                       "Imprimir com a face de baixo na mesa.")
    m.add_impressa("R2-03", "Bloco de sensores", bloco_sensores(), 3, (0, 25, -60), (0, 0, 0),
                   "Imprimir com o patim na mesa. Sem suporte.")
    for i, x in enumerate(X_IR):
        m.add(f"TCRT5000 {i + 1}", C.tcrt5000_modulo(), "comprada", 3, (0, 25, -40), matriz(x, Y_IR, Z_LEITURA_IR + 7.0))
    for lado, x in zip(("esquerdo", "direito"), X_COR):
        m.add(f"TCS34725 {lado}", C.tcs34725_modulo(), "comprada", 3, (0, 25, -40), matriz(x, Y_COR, Z_LEITURA_COR + 0.8))
    m.add_impressa("R2-04", "Suporte do ultrassom", P.suporte_hcsr04(Y_US_FRENTE + 1.6, Z_US, Z_BASE_TOPO, None),
                   4, (0, 40, 0), (-90, 0, 0), "Imprimir deitado, com a face da frente na mesa. Imprimir 2.")
    m.add("HC-SR04 frente", C.hc_sr04(), "comprada", 4, (0, 30, 0), matriz(0, Y_US_FRENTE, Z_US))
    m.add_impressa("R2-04", "Suporte do ultrassom 2", suporte_us_lado(), 4, (40, 0, 0), (-90, 0, 0),
                   "Mesma peça do suporte da frente.")
    m.add("HC-SR04 lado", C.hc_sr04(), "comprada", 4, (30, 0, 0), matriz(X_SUP_LADO - 1.6, Y_US_LADO, Z_US, rz=-90))
    m.add("Bateria 2x18650", C.bateria_2x18650(), "comprada", 5, (0, -10, 30), matriz(0, Y_BATERIA, Z_BASE_TOPO))
    m.add("Step-down", C.buck_lm2596(), "comprada", 5, (0, 0, 30), matriz(*BUCK_POS, Z_BASE_TOPO + 3.0))
    m.add("MPU6050", C.mpu6050(), "comprada", 5, (0, 0, 30), matriz(*MPU_POS, Z_BASE_TOPO + 1.0))
    for k, (x, y) in enumerate([(x, y) for x in (-X_COLUNA, X_COLUNA) for y in Y_COLUNAS]):
        m.add_impressa("R2-11", f"Coluna {k + 1}", P.coluna(ALT_COLUNA, 9.0, P.FURO_M3_ROSCA, x, y, Z_BASE_TOPO), 6,
                       (0, 0, 45), (0, 0, 0), "Imprimir em pé. Pode trocar por espaçador M3 x 30.")
    m.add_impressa("R2-06", "Tampo", tampo(), 6, (0, 0, 65), (0, 0, 0), "Face de baixo na mesa.")
    px, py = PLACA_ILHADA_C
    zc = Z_PLACA_ILHADA + 1.6 + 8.5          # placas encaixadas em barra fêmea de 8,5 mm
    m.add("Placa ilhada 7x9", C.placa_ilhada(*PLACA_ILHADA), "comprada", 7, (0, 0, 85), matriz(px, py, Z_PLACA_ILHADA))
    m.add("ESP32 DevKit V1", C.esp32_devkit_v1(), "comprada", 7, (0, 0, 95), matriz(px - 17.0, py + 10.0, zc))
    m.add("Ponte H TB6612FNG", C.tb6612(), "comprada", 7, (0, 0, 95), matriz(px + 17.0, py + 25.0, zc))
    m.add("Botão INICIAR 16 mm", C.botao_16mm("verde"), "comprada", 7, (0, 0, 85), matriz(*POS_BOTAO, Z_TAMPO_TOPO))
    m.add("Chave liga/desliga", C.chave_gangorra(), "comprada", 7, (0, 0, 85), matriz(*POS_CHAVE, Z_TAMPO_TOPO))
    m.add("Buzzer", C.buzzer_12mm(), "comprada", 7, (0, 0, 85), matriz(px + 24.0, py - 36.0, Z_PLACA_ILHADA + 1.6))
    m.add_impressa("R2-07", "Suporte do servo de elevação", suporte_servo_elevacao(), 8, (-20, 0, 55), (0, -90, 0),
                   "Imprimir deitado (placa vertical na mesa).")
    m.add("Servo de elevação (MG90S)", C.servo_sg90(metal=True), "comprada", 8, (-30, 0, 55), m_servo_elevacao())
    m.add_impressa("R2-08", "Mancal do braço", mancal(), 8, (20, 0, 55), (0, 90, 0), "Imprimir deitado.")
    Mg = pose_garra(ang)
    # rot de impressão: primeiro desfaz o giro da pose (-ang em X), depois deita a peça
    m.add_impressa("R2-09", "Garra: braço em U", garra_braco().transform(Mg[:3, :]), 8, (0, 30, 75),
                   (-ang, 0, 0), "Plano do U na mesa. Suporte só embaixo da plataforma do servo da pinça.",
                   grupo="garra")
    m.add_impressa("R2-13", "Garra: mordente fixo", garra_mordente_fixo().transform(Mg[:3, :]), 8, (25, 45, 75),
                   (90 - ang, 0, 0), "Aba na mesa, placa em pé. Sem suporte.", grupo="garra")
    m.add_impressa("R2-10", "Garra: mordente móvel", garra_dedo().transform(Mg[:3, :]), 8, (-15, 30, 85),
                   (-ang, 0, 0), "Em pé, borda de baixo na mesa. Sem suporte.", grupo="garra")
    xs, ys = DOB_DEDO
    Ms = Mg @ matriz(xs, ys - 5.2, Z_HORN + 30.0, rx=180, rz=90)     # servo de ponta-cabeça, eixo para baixo
    m.add("Servo da pinça (SG90)", C.servo_sg90(), "comprada", 8, (-15, 30, 95), Ms, grupo="garra")
    m.add("Microchave (bola na garra)", C.microchave(), "comprada", 8, (0, 30, 85),
          Mg @ matriz(0, Y_BARRA, 0, rx=-90), grupo="garra")
    # uma tira em cada mordente, na altura do centro da bola: a esfera encosta em
    # cada face num ponto só, então as duas tiras no mesmo mordente não fechariam
    for lado, nome in ((1, "fixo"), (-1, "móvel")):
        m.add(f"Contato de cobre (mordente {nome})", C.fita_cobre(0.3, 22.0, 10.0), "fixacao", 8, (0, 30, 85),
              Mg @ matriz(lado * (X_DEDO - 0.15), -6.0, 0.0), grupo="garra")
    m.add_impressa("R2-12", "Alça", P.alca_arco(ALCA_LARG, ALCA_ALT, ALCA_ESP, 12.0).translate([0, ALCA_Y, Z_TAMPO_TOPO]),
                   9, (0, 0, 110), (90, 0, 0), "Imprimir deitada (arco na mesa).")
    if com_vitima:
        m.add("Vítima viva", C.vitima("viva", 2 * R_BOLA), "contexto", 99, (0, 0, 0), Mg @ matriz(0, 0, -R_BOLA))
    return m


def imagens_extras(_m, pasta_img):
    """Garra pegando a vítima e entregando por cima da parede de 6 cm."""
    from cad import render as R
    for pose in ("pegar", "soltar"):
        mm = montar(pose, com_vitima=True)
        if pose == "soltar":
            # triângulo do Nível 2 com a hipotenusa encostada na frente do robô
            y_face = Y_BLOCO[1] + 0.5
            mm.add("Área de resgate", A.area_resgate_n2("verde", (0.0, y_face + 212.13), -135.0), "contexto", 99)
        R.renderizar(mm, os.path.join(pasta_img, f"robo2_garra_{pose}.png"), "lado", 1400, 1000, chao=True)
        R.renderizar(mm, os.path.join(pasta_img, f"robo2_garra_{pose}_iso.png"), "iso", 1400, 1000)


def conferir_garra():
    """A garra não pode bater em nada nas outras posições."""
    for pose in ("pegar", "soltar"):
        mm = montar(pose)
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


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    print(f"pivô y={Y_PIVO:.1f} z={Z_PIVO:.1f}, braço {L_BRACO:.1f} mm, pegar {ANG_PEGAR:.1f}°, soltar {ANG_SOLTAR:.1f}°")
    from cad.conferir import conferir_e_exportar  # noqa: E402
    ignorar = lambda a, b: not ({a.nome.split()[0], b.nome.split()[0]} == {"Motor", "Roda"})
    m = montar("carregar")
    conferir_e_exportar(m, AQUI, "robo2", rapido=rapido, filtro_interf=ignorar, pivo=(0.0, Y_EIXO),
                        extra_imagens=[imagens_extras], excluir_vao=("Roda", "Bloco", "Placa base"))
    conferir_garra()
