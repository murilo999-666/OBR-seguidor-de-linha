"""Elementos da arena da OBR 2026 para as imagens (tipo "contexto").

Cotas do Manual de Construção da Arena v1.2 (mar/2026) e do Manual de Regras
v1.1 (jul/2026):
  - ladrilho 300 x 300 mm, linha preta de 10 a 20 mm;
  - área de resgate do Nível 2: triângulo retângulo com catetos de 300 mm,
    parede de 60 mm de altura e 9 mm de espessura, centro oco (p. 13 da arena);
  - passagem: 250 x 250 mm por fora, madeira de 10 mm, 60 mm de profundidade (p. 8);
  - obstáculo: de 30 x 50 x 150 mm a 100 x 120 x 250 mm (p. 15-16).
"""
from __future__ import annotations

import math

from .componentes import COR, Comp, Solido
from .geo import caixa, extrudar_perfil, menos, poligono, uniao

COR_ARENA = {"piso": "#f4f3ee", "linha": "#141414", "verde": "#1f9e4a", "vermelho": "#d23a2e",
             "laranja": "#f08a24", "parede": "#fafafa"}


def ladrilho(cx=0.0, cy=0.0, linha="reta_y", largura_linha=19.0):
    """Ladrilho de 300 x 300 com uma linha (reta no eixo Y por padrão)."""
    piso = caixa(300, 300, 3.0, cx, cy, -3.0)
    s = [Solido(piso, COR_ARENA["piso"], "piso")]
    if linha == "reta_y":
        s.append(Solido(caixa(largura_linha, 300, 0.3, cx, cy, 0.0), COR_ARENA["linha"], "linha"))
    return Comp("Ladrilho", s, 0, "Manual OBR 2026")


def area_resgate_n2(cor="verde", canto=(0.0, 0.0), rot=0.0):
    """Área de resgate do Nível 2 (triângulo com parede de 60 mm).

    O canto de 90° fica em `canto`; os catetos seguem +X e +Y (antes de girar).
    """
    ext = poligono([(0, 0), (300, 0), (0, 300)])
    t = 9.0
    k = t * (1 + math.sqrt(2))
    inn = poligono([(t, t), (300 - k, t), (t, 300 - k)])
    parede = (ext - inn).extrude(60.0)
    m = parede.rotate([0, 0, rot]).translate([canto[0], canto[1], 0])
    return Comp(f"Área de resgate {cor}", [Solido(m, COR_ARENA[cor], "area")], 0, "Arena v1.2 p. 13")


def parede_sala(comprimento, cx, cy, rot=0.0, altura=100.0):
    """Parede da sala de resgate (mínimo 10 cm, branca)."""
    m = caixa(comprimento, 12.0, altura, 0, 0, 0).rotate([0, 0, rot]).translate([cx, cy, 0])
    return Comp("Parede", [Solido(m, COR_ARENA["parede"], "parede")], 0, "Manual OBR 2026 p. 38")


def passagem(cy=0.0):
    """Passagem laranja (250 x 250 por fora, 10 mm de madeira, 60 de profundidade)."""
    u = uniao([caixa(10, 60, 250, -120, cy, 0), caixa(10, 60, 250, 120, cy, 0), caixa(250, 60, 10, 0, cy, 240)])
    return Comp("Passagem", [Solido(u, COR_ARENA["laranja"], "passagem")], 0, "Arena v1.2 p. 8")


def piso(sx, sy, cx=0.0, cy=0.0):
    return Comp("Piso", [Solido(caixa(sx, sy, 3.0, cx, cy, -3.0), COR_ARENA["piso"], "piso")], 0, "")
