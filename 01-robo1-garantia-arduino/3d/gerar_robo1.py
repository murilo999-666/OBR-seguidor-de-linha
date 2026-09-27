"""Robô 1 - Garantia (Arduino Uno + kit do governo, 4 motores TT).

Gera as peças para imprimir, a montagem completa, as conferências e as imagens.

    python gerar_robo1.py            tudo (STL, GLB, conferências e imagens)
    python gerar_robo1.py --rapido   só STL, GLB e conferências

Saídas
    imprimir/R1-*.stl           peças na posição de impressão
    montagem/robo1_montado.glb  robô inteiro colorido (abre no site e no Windows)
    montagem/robo1_montado.stl  robô inteiro num STL só
    conferencia.json            tamanho, massa, folgas e interferências
    ../imagens/*.png            vistas, explodida e passos da montagem

Todas as cotas ficam no bloco PARÂMETROS. A cadeia de alturas sai do raio da
roda: eixo -> caixa do motor -> placa base -> colunas -> tampo. Mudou a roda,
roda de novo o script e tudo acompanha.
"""
from __future__ import annotations

import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "05-comum"))

from cad import componentes as C          # noqa: E402
from cad import pecas_comuns as P         # noqa: E402
from cad.geo import (caixa, cilindro, cilindro_base, extrudar_perfil, matriz,  # noqa: E402
                     menos, placa_arred, rasgo, uniao)
from cad.montagem import Montagem         # noqa: E402

# =============================================================== PARÂMETROS
COR_R1 = "#eb6834"          # laranja (PLA)

R_RODA = 32.5               # roda de 65 mm do kit (CONFERIR: há de 68 mm -> 34,0)
L_RODA = 26.0
ENTRE_EIXOS = 116.0         # distância entre o eixo da frente e o de trás
X_FACE_CAIXA = 55.0         # face externa da caixa de redução TT (lado da roda)
FOLGA_RODA = 2.0            # da caixa à face interna da roda
MEIA_ESP_TT = 9.4           # caixa TT tem 18,8 mm na direção do eixo
TT_MEIA_ALT = 11.2          # caixa TT tem 22,4 mm de altura

Z_EIXO = R_RODA
Z_BASE = Z_EIXO + TT_MEIA_ALT + 0.4      # fundo da placa base (0,4 mm acima da caixa)
E_PLACA = 3.0
Z_BASE_TOPO = Z_BASE + E_PLACA
ALT_COLUNA = 32.0
Z_TAMPO = Z_BASE_TOPO + ALT_COLUNA
Z_TAMPO_TOPO = Z_TAMPO + E_PLACA

LARG_PLACA = 112.0          # placas base e tampo (±56 mm, livre das rodas)
Y_BASE_TRAS, Y_BASE_FRENTE = -84.0, 86.0
Y_TAMPO_TRAS, Y_TAMPO_FRENTE = -76.0, 84.0

# sensores de chão
Y_IR = 84.0                 # linha dos 4 TCRT5000 (centro óptico)
PASSO_IR = 14.5             # módulos de 14 mm lado a lado
X_IR = tuple(PASSO_IR * k for k in (-1.5, -0.5, 0.5, 1.5))
Z_LEITURA_IR = 5.0          # face do TCRT5000 até o chão (bom entre 3 e 8 mm)
Y_COR = 45.0                # 2 TCS34725, 39 mm atrás da linha de IR
X_COR = (-18.5, 18.5)       # marcação verde fica a ±17,5..±22,5 mm do centro da linha
Z_LEITURA_COR = 8.0         # sensor de cor até o chão
Z_PATIM = 4.0               # fundo do bloco de sensores (patim) até o chão
XM_BLOCO = 33.0             # meia largura do bloco (berços dos motores começam em 33,5)
Y_BLOCO = (25.0, 99.0)      # trás e frente do bloco de sensores
# parafusos do bloco: 2 na frente (fora dos módulos) e 1 atrás, no vão entre os TCS34725
PARAF_BLOCO = ((-28.5, 94.0), (28.5, 94.0), (0.0, 37.0))
ALT_L298N = 5.0             # espaçadores M3 de 5 mm (a cabeça do parafuso do bloco fica embaixo)

Z_ULTRASSOM = 62.0          # centro dos transdutores do HC-SR04
Y_ULTRASSOM = 80.4          # face de trás da placa do HC-SR04
Y_FUROS_US = Y_ULTRASSOM + 1.6 + 3.0 - 7.0 - 1.0   # furos da aba do suporte (ver pecas_comuns)

X_COLUNA, Y_COLUNAS = 48.0, (76.0, -70.0)
Y_ABRACADEIRAS = (10.0, 20.0)   # distância do centro do robô até as 2 abraçadeiras de cada motor (na lata)


# =================================================================== PEÇAS
def pos_motores():
    """(nome, x_centro_caixa, y_eixo, rotz) dos 4 motores TT."""
    xc = X_FACE_CAIXA - MEIA_ESP_TT
    w = ENTRE_EIXOS / 2
    return [("dianteiro esquerdo", -xc, +w, 0), ("dianteiro direito", +xc, +w, 0),
            ("traseiro esquerdo", -xc, -w, 180), ("traseiro direito", +xc, -w, 180)]


def placa_base():
    """R1-01. Topo liso (imprime de cabeça para baixo, berços para cima)."""
    L = Y_BASE_FRENTE - Y_BASE_TRAS
    placa = placa_arred(LARG_PLACA, L, E_PLACA, 6.0, 0, (Y_BASE_FRENTE + Y_BASE_TRAS) / 2, Z_BASE)
    # aba da frente: segura os 2 parafusos da frente do bloco de sensores
    aba = placa_arred(88.0, 16.0, E_PLACA, 4.0, 0, PARAF_BLOCO[0][1] - 1.0, Z_BASE)
    partes = [placa, aba]
    furos = []
    x_int = X_FACE_CAIXA - 2 * MEIA_ESP_TT          # face interna da caixa (36,2)
    z_parede = Z_EIXO - TT_MEIA_ALT + 2.7           # parede desce até 2,7 mm acima do fundo da caixa
    for _, xc, yw, rz in pos_motores():
        s = -1 if xc < 0 else 1
        dy = 1 if rz == 0 else -1
        y_frente_caixa = yw + dy * 16.2
        y_fim_motor = yw - dy * 54.0
        y0, y1 = sorted((y_frente_caixa, y_fim_motor))
        # parede interna (lado de dentro da caixa): segura a caixa de lado
        xi = s * (x_int - 0.3 - 1.2)
        partes.append(caixa(2.4, y1 - y0, Z_BASE - z_parede, xi, (y0 + y1) / 2, z_parede))
        # o eixo do TT é duplo: a ponta de dentro (8,6 mm) passa por este furo
        furos.append(cilindro(5.0, 6.0, (xi, yw, Z_EIXO), "x", 28))
        # batente na ponta da caixa
        yb = y_frente_caixa + dy * (0.3 + 1.2)
        partes.append(caixa(X_FACE_CAIXA - x_int, 2.4, 10.0, s * (x_int + X_FACE_CAIXA) / 2, yb, Z_BASE - 10.0))
        # 2 abraçadeiras por motor, as duas na lata do motor (a caixa de redução
        # fica presa pelo batente e pela parede): rasgo por dentro da parede e
        # entalhe na borda da placa (a abraçadeira passa entre a caixa e a roda)
        for yt_abs in Y_ABRACADEIRAS:
            yt = dy * yt_abs
            furos.append(P.rasgo_abracadeira(s * (x_int - 5.0), yt, Z_BASE - 1, E_PLACA + 2, 90))
            furos.append(caixa(3.0, 5.0, E_PLACA + 2, s * (LARG_PLACA / 2), yt, Z_BASE - 1))
    # furos: colunas (passante M3), suporte do US, bloco de sensores, cabos, L298N, bateria
    for x in (-X_COLUNA, X_COLUNA):
        for y in Y_COLUNAS:
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 20))
    for x in (-19.0, 19.0):                                   # aba do suporte do HC-SR04
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, Y_FUROS_US, Z_BASE - 1, 16))
    for x, y in PARAF_BLOCO:                                  # bloco de sensores (3 parafusos)
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_BASE - 1, 16))
    furos.append(rasgo(22.0, 8.0, 10, 0, 66.0, Z_BASE - 1))       # fios dos sensores sobem
    for x in (-42.0, 42.0):
        furos.append(cilindro_base(4.0, 10, x, 0.0, Z_BASE - 1, 24))  # fios dos motores
    furos.append(rasgo(16.0, 7.0, 10, -30.0, -40.0, Z_BASE - 1, 90))  # fios da bateria (sobem até a chave)
    for x in (-18.5, 18.5):                                        # L298N (furos a 37 mm: CONFERIR)
        for y in (38.0 - 18.5, 38.0 + 18.5):
            furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 10, x, y, Z_BASE - 1, 16))
    for x in (-23.5, 23.5):                                        # 2 abraçadeiras da bateria
        for y in (-66.0, -16.0):
            furos.append(P.rasgo_abracadeira(x, y, Z_BASE - 1, E_PLACA + 2))
    return menos(uniao(partes), furos)


def bloco_sensores():
    """R1-02. Bandeja dos sensores de chão, presa embaixo da placa base.

    Os módulos apoiam por cima da bandeja e o corpo do sensor passa por um furo:
    a própria bandeja vira a "saia" que tapa a luz ambiente. O fundo é o patim
    (4 mm acima do chão), com chanfro de 45° na frente e atrás para subir
    lombada (até 10 mm) e rampa sem enroscar.
    """
    y0, y1 = Y_BLOCO
    xm = XM_BLOCO
    z_ir = Z_LEITURA_IR + 7.0                  # face de baixo da placa do TCRT5000
    z_cor = Z_LEITURA_COR + 0.8                # face de baixo da placa do TCS34725
    bandeja = caixa(2 * xm, y1 - y0, z_ir - Z_PATIM, 0, (y0 + y1) / 2, Z_PATIM)
    # chanfros de 45° (perfil no plano YZ, extrudado em X)
    h = z_ir - Z_PATIM
    chf = extrudar_perfil([(y1 - h, Z_PATIM), (y1 + 0.01, Z_PATIM), (y1 + 0.01, Z_PATIM + h)], 2 * xm + 2, "yz", -xm - 1)
    cht = extrudar_perfil([(y0 - 0.01, Z_PATIM), (y0 + h, Z_PATIM), (y0 - 0.01, Z_PATIM + h)], 2 * xm + 2, "yz", -xm - 1)
    bandeja = bandeja - chf - cht
    # degrau mais baixo na zona dos sensores de cor
    rebaixo = caixa(2 * xm + 2, 26.0, 20.0, 0, Y_COR, z_cor)
    bandeja = bandeja - rebaixo
    paredes = [caixa(2.4, y1 - y0 - 2 * h, Z_BASE - (Z_PATIM + 2.0), s * (xm - 1.2), (y0 + y1) / 2, Z_PATIM + 2.0)
               for s in (-1, 1)]
    ressaltos = [cilindro_base(3.6, Z_BASE - Z_PATIM - 2.0, x, y, Z_PATIM + 2.0, 28) for x, y in PARAF_BLOCO]
    peca = uniao([bandeja] + paredes + ressaltos)
    furos = []
    for x in X_IR:     # corpo do TCRT5000 (10,2 x 5,8) passa pela bandeja
        furos.append(caixa(12.0, 7.0, 30, x, Y_IR, Z_PATIM - 5))
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 12, x, Y_IR - 13.0, z_ir - 8, 16))
    for x in X_COR:    # janela do TCS34725 (sensor + LED) = saia de luz
        furos.append(caixa(14.0, 12.0, 30, x + 1.5, Y_COR, Z_PATIM - 5))
    for x, y in PARAF_BLOCO:
        furos.append(cilindro_base(P.FURO_M3_ROSCA / 2, 16, x, y, Z_BASE - 14, 16))
    for sx in (-1, 1):   # ponta de dentro do eixo duplo dos motores TT da frente
        furos.append(cilindro(5.0, 8.0, (sx * (xm - 1.2), ENTRE_EIXOS / 2, Z_EIXO), "x", 28))
    return menos(peca, furos)


def tampo():
    """R1-03. Andar de cima: Uno, mini protoboard, botão, chave e alça."""
    L = Y_TAMPO_FRENTE - Y_TAMPO_TRAS
    t = placa_arred(LARG_PLACA, L, E_PLACA, 6.0, 0, (Y_TAMPO_FRENTE + Y_TAMPO_TRAS) / 2, Z_TAMPO)
    partes, furos = [t], []
    for x, y in UNO_FUROS_ROBO:
        r, f = P.ressalto_parafuso(x, y, Z_TAMPO_TOPO, 4.0)
        partes.append(r)
        furos.append(f)
    for x in (-X_COLUNA, X_COLUNA):
        for y in Y_COLUNAS:
            furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_TAMPO - 1, 20))
    furos += P.painel_furos_botao_chave(POS_BOTAO, POS_CHAVE, z0=Z_TAMPO - 1)
    for x in (-ALCA_X, ALCA_X):           # pés da alça (parafuso M3 vem de baixo)
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, ALCA_Y, Z_TAMPO - 1, 16))
    furos.append(rasgo(30.0, 7.0, 10, 0, 76.0, Z_TAMPO - 1))              # fios da frente
    for x in (-42.0, 42.0):
        furos.append(rasgo(30.0, 7.0, 10, x, -30.0, Z_TAMPO - 1, 90))     # fios laterais
    furos.append(cilindro_base(2.0, 10, 0, 64.0, Z_TAMPO - 1, 16))        # fio do buzzer
    return menos(uniao(partes), furos)


# Uno no tampo: USB para trás (em y = -62), placa centrada em x.
# Referencial do Uno: x ao longo dos 68,6 mm, y ao longo dos 53,3 mm.
UNO_Y_USB = -62.0
UNO_FUROS_ROBO = [(26.65 - y, UNO_Y_USB + x) for x, y in C.UNO_FUROS]
POS_BOTAO = (-36.0, 66.0)
POS_CHAVE = (36.0, 66.0)
ALCA_LARGURA, ALCA_ALTURA, ALCA_ESP = 106.0, 52.0, 6.0
ALCA_X, ALCA_Y = ALCA_LARGURA / 2 - ALCA_ESP / 2, -6.0   # furo no meio da perna do arco


def alca():
    """R1-04. Alça em arco (a regra exige alça para o juiz pegar o robô)."""
    a = P.alca_arco(ALCA_LARGURA, ALCA_ALTURA, ALCA_ESP, 12.0)
    return a.translate([0, ALCA_Y, Z_TAMPO_TOPO])


def suporte_ultrassom():
    """R1-05. Placa com 2 furos para o HC-SR04, parafusada na aba da base."""
    return P.suporte_hcsr04(Y_ULTRASSOM + 1.6, Z_ULTRASSOM, Z_BASE_TOPO, None)


def colunas():
    """R1-06. 4 colunas de 32 mm (ou espaçadores M3 x 30 de latão/nylon)."""
    return [P.coluna(ALT_COLUNA, 9.0, P.FURO_M3_ROSCA, x, y, Z_BASE_TOPO)
            for x in (-X_COLUNA, X_COLUNA) for y in Y_COLUNAS]


# =============================================================== MONTAGEM
def montar():
    m = Montagem("Robô 1 - Garantia (Arduino)", COR_R1)
    m.descrever_etapa(1, "Motores TT nos berços da placa base, 2 abraçadeiras por motor")
    m.descrever_etapa(2, "Rodas")
    m.descrever_etapa(3, "Sensores de chão no bloco e bloco embaixo da placa base", "iso_baixo")
    m.descrever_etapa(4, "Suporte do ultrassom e HC-SR04")
    m.descrever_etapa(5, "Ponte H L298N, bateria (2x 18650) e MPU6050 em cima da base")
    m.descrever_etapa(6, "Colunas")
    m.descrever_etapa(7, "Tampo com Arduino Uno, mini protoboard, botão, chave e buzzer")
    m.descrever_etapa(8, "Alça")

    m.add_impressa("R1-01", "Placa base", placa_base(), 1, (0, 0, -35), (180, 0, 0),
                   "Imprimir de cabeça para baixo (berços para cima), sem suporte. 4 paredes, 25%.")
    xr = X_FACE_CAIXA + FOLGA_RODA + L_RODA / 2
    for nome, xc, yw, rz in pos_motores():
        s = -1 if xc < 0 else 1
        m.add(f"Motor TT {nome}", C.motor_tt(), "comprada", 1, (s * 40, 0, -40),
              matriz(xc, yw, Z_EIXO, rz=rz))
        m.add(f"Roda {nome}", C.roda_tt(2 * R_RODA, L_RODA), "comprada", 2, (s * 70, 0, 0),
              matriz(s * xr, yw, Z_EIXO))
    m.add_impressa("R1-02", "Bloco de sensores", bloco_sensores(), 3, (0, 20, -70), (0, 0, 0),
                   "Imprimir com o patim (fundo) na mesa. Sem suporte.")
    for i, x in enumerate(X_IR):
        m.add(f"TCRT5000 {i + 1}", C.tcrt5000_modulo(), "comprada", 3, (0, 20, -45),
              matriz(x, Y_IR, Z_LEITURA_IR + 7.0))
    for lado, x in zip(("esquerdo", "direito"), X_COR):
        m.add(f"TCS34725 {lado}", C.tcs34725_modulo(), "comprada", 3, (0, 20, -45),
              matriz(x, Y_COR, Z_LEITURA_COR + 0.8))
    m.add_impressa("R1-05", "Suporte do ultrassom", suporte_ultrassom(), 4, (0, 45, 10), (-90, 0, 0),
                   "Imprimir deitado, com a face da frente na mesa.")
    m.add("HC-SR04", C.hc_sr04(), "comprada", 4, (0, 30, 10), matriz(0, Y_ULTRASSOM, Z_ULTRASSOM))
    m.add("Ponte H L298N", C.l298n(), "comprada", 5, (0, 0, 35), matriz(0, 38.0, Z_BASE_TOPO + ALT_L298N, rz=90))
    m.add("Bateria 2x18650", C.bateria_2x18650(), "comprada", 5, (0, -10, 35), matriz(0, -40.0, Z_BASE_TOPO))
    m.add("MPU6050", C.mpu6050(), "comprada", 5, (0, 0, 35), matriz(0, 8.0, Z_BASE_TOPO + 1.0))
    for k, c in enumerate(colunas()):
        m.add_impressa("R1-06", f"Coluna {k + 1}", c, 6, (0, 0, 55), (0, 0, 0),
                       "Imprimir em pé. Pode trocar por espaçador M3 x 30.")
    m.add_impressa("R1-03", "Tampo", tampo(), 7, (0, 0, 75), (0, 0, 0), "Imprimir com a face de baixo na mesa.")
    m.add("Arduino Uno R3", C.arduino_uno(), "comprada", 7, (0, 0, 95),
          matriz(26.65, UNO_Y_USB, Z_TAMPO_TOPO + 4.0, rz=90))
    m.add("Mini protoboard", C.mini_protoboard(), "comprada", 7, (0, 0, 95), matriz(0, 34.0, Z_TAMPO_TOPO))
    m.add("Botão INICIAR 16 mm", C.botao_16mm("verde"), "comprada", 7, (0, 0, 95),
          matriz(POS_BOTAO[0], POS_BOTAO[1], Z_TAMPO_TOPO))
    m.add("Chave liga/desliga", C.chave_gangorra(), "comprada", 7, (0, 0, 95),
          matriz(POS_CHAVE[0], POS_CHAVE[1], Z_TAMPO_TOPO))
    m.add("Buzzer", C.buzzer_12mm(), "comprada", 7, (0, 0, 95), matriz(0, 64.0, Z_TAMPO_TOPO))
    m.add_impressa("R1-04", "Alça", alca(), 8, (0, 0, 120), (90, 0, 0), "Imprimir deitada (arco na mesa), sem suporte.")
    return m


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    m = montar()
    from cad.conferir import conferir_e_exportar  # noqa: E402
    # roda encaixada no eixo do motor é interferência de propósito (encaixe por pressão)
    ignorar = lambda a, b: not ({a.nome.split()[0], b.nome.split()[0]} == {"Motor", "Roda"}
                                and a.nome.split()[-2:] == b.nome.split()[-2:])
    conferir_e_exportar(m, AQUI, "robo1", rapido=rapido, filtro_interf=ignorar)
