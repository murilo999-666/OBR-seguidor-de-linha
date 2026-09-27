"""Primitivas de geometria sobre o manifold3d.

Tudo em milímetros. Convenção dos robôs: X para a direita, Y para a frente,
Z para cima, chão em Z = 0.

As funções devolvem objetos manifold3d.Manifold, que já saem fechados
(watertight) das operações booleanas. Não limpar a malha depois da booleana:
o trimesh "conserta" faces e abre a malha (pegadinha já vista no projeto do sumô).
"""
from __future__ import annotations

import math

import manifold3d as m3
import numpy as np
import trimesh

SEG = 40  # segmentos padrão de um círculo (bom para render e para STL)


# --------------------------------------------------------------------- básicos
def caixa(sx, sy, sz, cx=0.0, cy=0.0, z0=0.0):
    """Caixa com centro em (cx, cy) no plano e base em z0."""
    return m3.Manifold.cube([sx, sy, sz]).translate([cx - sx / 2, cy - sy / 2, z0])


def caixa_c(sx, sy, sz, c=(0.0, 0.0, 0.0)):
    """Caixa centrada no ponto c."""
    return m3.Manifold.cube([sx, sy, sz], center=True).translate(list(c))


def retangulo_arred(sx, sy, r):
    """Seção 2D retangular com cantos arredondados, centrada na origem."""
    r = max(0.01, min(r, sx / 2 - 0.01, sy / 2 - 0.01))
    base = m3.CrossSection.square([sx - 2 * r, sy - 2 * r], center=True)
    return base.offset(r, m3.JoinType.Round, 2.0, SEG)


def placa_arred(sx, sy, sz, r, cx=0.0, cy=0.0, z0=0.0):
    """Placa (caixa com cantos verticais arredondados)."""
    return retangulo_arred(sx, sy, r).extrude(sz).translate([cx, cy, z0])


def cilindro(r, h, c=(0.0, 0.0, 0.0), eixo="z", seg=SEG, r2=None):
    """Cilindro centrado em c, com o eixo em x, y ou z."""
    m = m3.Manifold.cylinder(h, r, r if r2 is None else r2, seg, True)
    if eixo == "x":
        m = m.rotate([0, 90, 0])
    elif eixo == "y":
        m = m.rotate([90, 0, 0])
    return m.translate(list(c))


def cilindro_base(r, h, cx=0.0, cy=0.0, z0=0.0, seg=SEG, r2=None):
    """Cilindro vertical com base em z0."""
    return m3.Manifold.cylinder(h, r, r if r2 is None else r2, seg, False).translate([cx, cy, z0])


def esfera(r, c=(0.0, 0.0, 0.0), seg=SEG):
    return m3.Manifold.sphere(r, seg).translate(list(c))


def poligono(pontos):
    """Seção 2D a partir de uma lista de pontos (x, y), sentido anti-horário."""
    return m3.CrossSection([[list(map(float, p)) for p in pontos]])


def extrudar_perfil(pontos, espessura, plano="xy", deslocamento=0.0):
    """Extruda um perfil 2D.

    plano="xy": perfil em (x, y), extrusão em +z a partir de `deslocamento`.
    plano="yz": perfil em (y, z), extrusão em +x a partir de `deslocamento`.
    plano="xz": perfil em (x, z), extrusão em +y a partir de `deslocamento`.
    """
    m = poligono(pontos).extrude(espessura)
    if plano == "xy":
        return m.translate([0, 0, deslocamento])
    if plano == "yz":
        # (u, v, w) -> (x=w, y=u, z=v)
        return m.transform(np.array([[0, 0, 1, deslocamento], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    if plano == "xz":
        # (u, v, w) -> (x=u, y=w, z=v)
        return m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, deslocamento], [0, 1, 0, 0]], float))
    raise ValueError(plano)


def uniao(lista):
    lista = [m for m in lista if m is not None and not m.is_empty()]
    if not lista:
        return m3.Manifold()
    if len(lista) == 1:
        return lista[0]
    return m3.Manifold.batch_boolean(lista, m3.OpType.Add)


def menos(base, lista):
    lista = [m for m in lista if m is not None and not m.is_empty()]
    if not lista:
        return base
    return base - uniao(lista)


def casco(lista):
    return m3.Manifold.batch_hull(lista)


# ------------------------------------------------------------------ furos
def furo_vertical(d, h, cx=0.0, cy=0.0, z0=-1.0, seg=24):
    """Furo passante vertical (para subtrair). d já com a folga."""
    return cilindro_base(d / 2, h, cx, cy, z0, seg)


def furo_gota(d, comprimento, c=(0.0, 0.0, 0.0), eixo="x", seg=24):
    """Furo horizontal em forma de gota: imprime redondo sem suporte.

    A ponta da gota aponta para +z (direção de impressão).
    """
    r = d / 2
    circ = m3.CrossSection.circle(r, seg)
    ponta = poligono([(-r * math.cos(math.radians(45)), r * math.sin(math.radians(45))),
                      (0, r * math.sqrt(2)),
                      (r * math.cos(math.radians(45)), r * math.sin(math.radians(45))),
                      (0, 0)])
    perfil = m3.CrossSection.batch_hull([circ, ponta])
    m = perfil.extrude(comprimento).translate([0, 0, -comprimento / 2])
    # perfil em (u, v) com v para cima; extrusão em w
    if eixo == "x":
        M = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)
    elif eixo == "y":
        M = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float)
    else:
        raise ValueError("furo_gota é para furo horizontal (eixo x ou y)")
    return m.transform(M).translate(list(c))


def rasgo(comprimento, largura, h, cx=0.0, cy=0.0, z0=-1.0, angulo=0.0):
    """Rasgo oblongo vertical (para abraçadeira ou ajuste de parafuso)."""
    r = largura / 2
    s = m3.CrossSection.square([max(0.01, comprimento - largura), largura], center=True)
    s = s.offset(r * 0.999, m3.JoinType.Round, 2.0, 24) if comprimento > largura else m3.CrossSection.circle(r, 24)
    return s.rotate(angulo).extrude(h).translate([cx, cy, z0])


# ------------------------------------------------------------ transformações
def rotacionar(man, rx=0.0, ry=0.0, rz=0.0):
    return man.rotate([rx, ry, rz])


def matriz(tx=0.0, ty=0.0, tz=0.0, rx=0.0, ry=0.0, rz=0.0):
    """Matriz 4x4: rotaciona em X, depois Y, depois Z (graus) e translada."""
    ax, ay, az = (math.radians(a) for a in (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Ry = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Rz = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    M = np.eye(4)
    M[:3, :3] = Rz @ Ry @ Rx
    M[:3, 3] = [tx, ty, tz]
    return M


def aplicar(man, M):
    return man.transform(np.asarray(M, float)[:3, :])


def rot_eixo(man, angulo, eixo_ponto, eixo_dir="x"):
    """Gira em torno de um eixo paralelo a x, y ou z passando por eixo_ponto."""
    p = np.asarray(eixo_ponto, float)
    m = man.translate(list(-p))
    if eixo_dir == "x":
        m = m.rotate([angulo, 0, 0])
    elif eixo_dir == "y":
        m = m.rotate([0, angulo, 0])
    else:
        m = m.rotate([0, 0, angulo])
    return m.translate(list(p))


# ------------------------------------------------------------ conversões
def para_trimesh(man):
    mesh = man.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(vertices=v, faces=f, process=False)


def volume_cm3(man):
    return man.volume() / 1000.0


def caixa_limite(man):
    """(xmin, ymin, zmin, xmax, ymax, zmax)"""
    return tuple(float(v) for v in man.bounding_box())


def num_corpos(man):
    return len(man.decompose())


def hex_para_rgba(cor, alfa=255):
    cor = cor.lstrip("#")
    return [int(cor[0:2], 16), int(cor[2:4], 16), int(cor[4:6], 16), alfa]
