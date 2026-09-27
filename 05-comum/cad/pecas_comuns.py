"""Peças impressas e detalhes que se repetem entre os robôs.

Folgas e furos num lugar só (regra da skill 3d-modeling):
  FURO_M3_PASSANTE  3,4 mm  parafuso M3 passa livre
  FURO_M3_ROSCA     2,5 mm  parafuso M3 abre rosca no PLA (autoatarraxante)
  FOLGA             0,3 mm  encaixe de componente em bolso impresso
Paredes em múltiplos do bico de 0,4 mm.
"""
from __future__ import annotations

import math

import manifold3d as m3
import numpy as np

from .geo import (caixa, caixa_c, casco, cilindro, cilindro_base, extrudar_perfil,
                  furo_vertical, menos, placa_arred, poligono, rasgo, retangulo_arred,
                  uniao)

FURO_M3_PASSANTE = 3.4
FURO_M3_ROSCA = 2.5
FURO_M2_ROSCA = 1.7
FOLGA = 0.3
PAREDE = 2.4          # 6 perímetros de 0,4
PAREDE_FINA = 1.6     # 4 perímetros
ABRACADEIRA = (1.8, 4.6)   # rasgo para abraçadeira de nylon 2,5 mm (largura, comprimento)


def coluna(altura, d_ext=9.0, d_furo=FURO_M3_ROSCA, cx=0.0, cy=0.0, z0=0.0):
    """Coluna espaçadora com furo para parafuso M3 autoatarraxante nas duas pontas."""
    c = cilindro_base(d_ext / 2, altura, cx, cy, z0, 32)
    return c - cilindro_base(d_furo / 2, altura + 2, cx, cy, z0 - 1, 20)


def ressalto_parafuso(cx, cy, z0, altura, d_ext=6.5, d_furo=FURO_M3_ROSCA):
    """Ressalto cilíndrico sobre uma placa (para apoiar placa de circuito)."""
    return cilindro_base(d_ext / 2, altura, cx, cy, z0, 28), cilindro_base(d_furo / 2, altura + 4, cx, cy, z0 - 3, 16)


def rasgo_abracadeira(cx, cy, z0, h, angulo=0.0):
    w, l = ABRACADEIRA
    return rasgo(l, w, h, cx, cy, z0, angulo)


def alca_arco(largura_ext, altura, espessura, profundidade, raio_int=10.0, pe=14.0,
              furo=FURO_M3_ROSCA):
    """Alça em arco (obrigatória pela regra). Perfil no plano XZ, extrudado em Y.

    Referencial: pés apoiados em z = 0, centrada em x = 0 e y = 0.
    largura_ext: largura externa em X; altura: altura total em Z; espessura:
    espessura do arco; profundidade: largura da alça em Y. Cada pé tem um furo
    vertical para parafuso M3 vindo de baixo.
    """
    w, h, e = largura_ext, altura, espessura
    ext = retangulo_arred(w, 2 * h, raio_int + e).translate([0, 0])
    inn = retangulo_arred(w - 2 * e, 2 * (h - e), raio_int).translate([0, 0])
    perfil = (ext - inn) ^ m3.CrossSection.square([w + 2, h + 2]).translate([-(w + 2) / 2, 0])
    arco = perfil.extrude(profundidade).translate([0, 0, -profundidade / 2])
    # perfil está em (x, y=altura); gira para (x, z) com extrusão em y
    arco = arco.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float))
    pes = uniao([caixa(pe, profundidade, 4.0, s * (w / 2 - pe / 2), 0, 0) for s in (-1, 1)])
    alca = uniao([arco, pes])
    furos = [cilindro_base(furo / 2, 14.0, s * (w / 2 - e / 2 - 0.0), 0, -1.0, 16) for s in (-1, 1)]
    return menos(alca, furos)


def suporte_hcsr04(y_tras, z_centro, base_z, base_y0, espessura=3.0, flange=14.0):
    """Suporte do ultrassom HC-SR04: placa vertical com 2 furos Ø16,6 para os
    transdutores (o sensor encaixa por trás) + aba horizontal parafusada na base.

    y_tras: face de trás da placa vertical (onde a placa do sensor encosta).
    """
    L = 52.0
    placa = caixa(L, espessura, 26.0, 0, y_tras + espessura / 2, z_centro - 13.0)
    furos = [cilindro(8.3, espessura + 2, (x, y_tras + espessura / 2, z_centro), "y", 40) for x in (-13.0, 13.0)]
    aba = caixa(L, flange, 3.0, 0, y_tras + espessura - flange / 2, base_z)
    # nervuras nas pontas (rigidez), fora da área dos transdutores
    # triângulo com o lado alto encostado na placa vertical (y = y_tras)
    nerv = uniao([extrudar_perfil([(0, 0), (flange - espessura, 0), (flange - espessura, 12.0)], 3.0, "yz",
                                  deslocamento=0).translate([x, y_tras - (flange - espessura), base_z + 3.0])
                  for x in (-L / 2, L / 2 - 3.0)])
    peca = uniao([placa, aba, nerv])
    furos_base = [cilindro_base(FURO_M3_PASSANTE / 2, 6, x, y_tras + espessura - flange / 2 - 1.0, base_z - 1, 16)
                  for x in (-19.0, 19.0)]
    # janela para o cristal (HC-49) que fica na frente da placa, entre os transdutores
    cristal = caixa(13.0, espessura + 2, 6.0, 0, y_tras + espessura / 2, z_centro + 4.5)
    return menos(peca, furos + furos_base + [cristal])


N20_SECAO = (12.0, 10.0)      # largura (horizontal) x altura do N20 (RoboCore)
N20_PAREDE = 5.0              # paredes do berço (cabe o parafuso M3 no meio)


def berco_n20(x_centro, y_eixo, z_topo, comprimento=26.5, folga=FOLGA):
    """Berço de micromotor N20 embaixo de uma placa (motor deitado ao longo de X).

    Duas paredes (na frente e atrás do motor, em ±Y) descem da face de baixo da
    placa (z_topo) até a metade do motor. Uma presilha (peça separada) fecha por
    baixo com 2 parafusos M3, um em cada parede, no meio do comprimento.
    Devolve (paredes, furos_para_subtrair).
    """
    larg = N20_SECAO[0] + 2 * folga
    alt = N20_SECAO[1] + folga
    z_eixo = z_topo - alt / 2
    comp = comprimento + 2.0
    # +0,5 mm para dentro da placa: face que só encosta não une (sai peça em pedaços)
    paredes = uniao([caixa(comp, N20_PAREDE, alt / 2 + 0.5, x_centro, y_eixo + s * (larg / 2 + N20_PAREDE / 2), z_eixo)
                     for s in (-1, 1)])
    furos = [cilindro_base(FURO_M3_ROSCA / 2, 12, x_centro, y_eixo + s * (larg / 2 + N20_PAREDE / 2), z_eixo - 3.0, 16)
             for s in (-1, 1)]
    return paredes, furos


def presilha_n20(x_centro, y_eixo, z_eixo, comprimento=26.5, folga=FOLGA):
    """Presilha que fecha o N20 por baixo (peça separada, 2 parafusos M3 x 10).

    Referencial do robô. Imprime com a face de baixo na mesa.
    """
    larg = N20_SECAO[0] + 2 * folga
    comp = comprimento + 2.0
    largura = larg + 2 * N20_PAREDE
    z_fundo_motor = z_eixo - N20_SECAO[1] / 2 - folga / 2
    base = caixa(comp, largura, 2.4, x_centro, y_eixo, z_fundo_motor - 2.4)
    furos = [cilindro_base(FURO_M3_PASSANTE / 2, 8, x_centro, y_eixo + s * (larg / 2 + N20_PAREDE / 2),
                           z_fundo_motor - 5.0, 16) for s in (-1, 1)]
    return menos(base, furos)


def resolver_pivo(A, B, z_pivo):
    """Pivô (y, z) de um braço que passa pelos pontos A e B (em y, z).

    O pivô fica à mesma distância de A (pegar a bola no chão) e de B (soltar
    por cima da parede de 6 cm). Devolve (y_pivo, comprimento, ang_A, ang_B)
    com ângulos em graus a partir da horizontal para a frente.
    """
    (ya, za), (yb, zb) = A, B
    y = (yb ** 2 - ya ** 2 + (z_pivo - zb) ** 2 - (z_pivo - za) ** 2) / (2 * (yb - ya))
    L = math.hypot(ya - y, za - z_pivo)
    return y, L, math.degrees(math.atan2(za - z_pivo, ya - y)), math.degrees(math.atan2(zb - z_pivo, yb - y))


def painel_furos_botao_chave(pos_botao, pos_chave, h=10.0, z0=-2.0):
    """Recortes no tampo para o botão de 16 mm e a chave KCD11 (13 x 8,5)."""
    bx, by = pos_botao
    kx, ky = pos_chave
    return [cilindro_base(8.15, h, bx, by, z0, 48), caixa(13.2, 8.7, h, kx, ky, z0)]
