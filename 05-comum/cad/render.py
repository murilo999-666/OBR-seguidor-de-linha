"""Imagens dos robôs com pyvista (VTK), sem janela.

- renderizar(): robô montado numa vista (iso, frente, lado, cima...)
- renderizar_etapa(): passo do manual de montagem. Peças dos passos anteriores
  em cinza claro, peças do passo atual em cor, peças dos passos seguintes
  escondidas.
- renderizar_explodida(): cada peça deslocada pelo seu vetor de explosão.
"""
from __future__ import annotations

import os

import numpy as np
import pyvista as pv

from .geo import caixa_limite, para_trimesh, uniao

pv.OFF_SCREEN = True


def recortar_branco(arquivo, margem=40):
    """Corta o branco em volta da imagem (para imagens sem chão)."""
    from PIL import Image, ImageChops
    im = Image.open(arquivo).convert("RGB")
    fundo = Image.new("RGB", im.size, (255, 255, 255))
    caixa = ImageChops.difference(im, fundo).getbbox()
    if caixa:
        x0, y0, x1, y1 = caixa
        im.crop((max(0, x0 - margem), max(0, y0 - margem), min(im.width, x1 + margem),
                 min(im.height, y1 + margem))).save(arquivo)

FANTASMA = "#d5d6d8"
FUNDO = "white"

VISTAS = {
    # direção de onde a câmera olha (do alvo para a câmera)
    "iso": (-1.0, 1.25, 0.95),        # frente-esquerda, de cima
    "iso_tras": (1.1, -1.2, 0.95),    # trás-direita
    "iso_dir": (1.25, 1.0, 0.85),     # frente-direita
    "iso_baixo": (-1.0, 1.3, -0.55),  # frente-esquerda, de baixo (sensores de chão)
    "frente": (0.0, 1.0, 0.0),
    "tras": (0.0, -1.0, 0.0),
    "lado": (-1.0, 0.0, 0.0),
    "lado_dir": (1.0, 0.0, 0.0),
    "cima": (0.0, 0.0001, 1.0),
    "baixo": (0.0, 0.0001, -1.0),
}
ORTOGRAFICAS = {"frente", "tras", "lado", "lado_dir", "cima", "baixo"}


def _malha(man):
    return pv.wrap(para_trimesh(man))


def _plotter(largura, altura):
    pl = pv.Plotter(off_screen=True, window_size=(largura, altura), lighting="light_kit")
    pl.set_background(FUNDO)
    try:
        pl.enable_anti_aliasing("ssaa")
    except Exception:
        pass
    return pl


def _add(pl, man, cor, opacidade=1.0, contorno=False):
    m = _malha(man)
    pl.add_mesh(m, color=cor, opacity=opacidade, smooth_shading=True, split_sharp_edges=True,
                feature_angle=35, specular=0.25, specular_power=18, ambient=0.18, diffuse=0.85)
    if contorno:
        try:
            ed = m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False,
                                         manifold_edges=False)
            if ed.n_points:
                pl.add_mesh(ed, color="#3a3a3a", line_width=1.0, opacity=0.55)
        except Exception:
            pass


def _camera(pl, caixa, vista, zoom=1.0, alvo=None):
    x0, y0, z0, x1, y1, z1 = caixa
    c = np.array(alvo if alvo is not None else [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    tam = max(x1 - x0, y1 - y0, z1 - z0)
    d = np.array(VISTAS[vista] if isinstance(vista, str) else vista, float)
    d /= np.linalg.norm(d)
    pl.camera.focal_point = tuple(c)
    pl.camera.position = tuple(c + d * tam * 3.2)
    pl.camera.up = (0, 1, 0) if vista in ("cima", "baixo") else (0, 0, 1)
    if isinstance(vista, str) and vista in ORTOGRAFICAS:
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = tam * 0.62 / zoom
    else:
        pl.camera.view_angle = 24
        pl.reset_camera_clipping_range()
        pl.camera.zoom(1.0 * zoom)


def _chao(pl, caixa, cor="#f2f2ef"):
    x0, y0, z0, x1, y1, z1 = caixa
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    s = max(x1 - x0, y1 - y0) * 1.6
    plano = pv.Plane(center=(cx, cy, -0.3), direction=(0, 0, 1), i_size=s, j_size=s)
    pl.add_mesh(plano, color=cor, ambient=0.6, diffuse=0.4, specular=0.0)


def renderizar(mont, arquivo, vista="iso", largura=1600, altura=1200, tipos=("impressa", "comprada", "fixacao"),
               contexto=True, chao=True, zoom=1.0, desloc=None, destaque=None, alvo=None, contorno=True):
    """desloc: dict nome_item -> matriz 4x4 extra (poses da garra etc.)."""
    pl = _plotter(largura, altura)
    caixa = mont.caixa_total()
    for it in mont.itens:
        if it.tipo == "contexto" and not contexto:
            continue
        if it.tipo not in tipos and it.tipo != "contexto":
            continue
        M = (desloc or {}).get(it.nome)
        for s in it.comp.solidos:
            man = s.man if M is None else s.man.transform(np.asarray(M, float)[:3, :])
            cor = s.cor
            if destaque is not None and it.nome not in destaque and it.tipo != "contexto":
                cor = FANTASMA
            _add(pl, man, cor, contorno=contorno and it.tipo == "impressa")
    if chao and not (isinstance(vista, str) and vista in ("baixo", "iso_baixo")):
        _chao(pl, caixa)
    _camera(pl, caixa, vista, zoom, alvo)
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    pl.screenshot(arquivo)
    pl.close()
    return arquivo


def renderizar_etapa(mont, n, arquivo, vista="iso", largura=1400, altura=1050, zoom=1.0):
    """Novas peças coloridas, as montadas antes em cinza. A câmera enquadra só o
    que já existe neste passo (com o chão), para os passos do começo não saírem
    minúsculos num quadro feito para o robô inteiro."""
    pl = _plotter(largura, altura)
    bbs = np.array([s.man.bounding_box() for it in mont.itens if it.tipo != "contexto" and it.etapa <= n
                    for s in it.comp.solidos], float)
    x0, y0, z0 = bbs[:, :3].min(axis=0)
    x1, y1, z1 = bbs[:, 3:].max(axis=0)
    com_chao = vista not in ("baixo", "iso_baixo")
    caixa = (x0, y0, min(z0, 0.0) if com_chao else z0, x1, y1, z1)
    for it in mont.itens:
        if it.tipo == "contexto" or it.etapa > n:
            continue
        for s in it.comp.solidos:
            if it.etapa == n:
                _add(pl, s.man, s.cor, contorno=it.tipo == "impressa")
            else:
                _add(pl, s.man, FANTASMA)
    if com_chao:
        _chao(pl, caixa)
    _camera(pl, caixa, vista, zoom)
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    pl.screenshot(arquivo)
    pl.close()
    return arquivo


def renderizar_explodida(mont, arquivo, fator=1.0, vista="iso", largura=1600, altura=1300, zoom=0.9):
    pl = _plotter(largura, altura)
    todos = []
    for it in mont.itens:
        if it.tipo == "contexto":
            continue
        v = np.array(it.explode, float) * fator
        for s in it.comp.solidos:
            man = s.man.translate(list(v))
            todos.append(man)
            _add(pl, man, s.cor, contorno=it.tipo == "impressa")
    caixa = caixa_limite(uniao(todos))
    _camera(pl, caixa, vista, zoom)
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    pl.screenshot(arquivo)
    pl.close()
    return arquivo


def renderizar_pecas(mont, arquivo, largura=1600, altura=1000, colunas=4):
    """Uma de cada peça impressa, lado a lado, na orientação de impressão."""
    pecas = [mont.peca_para_impressao(i) for i, _ in mont.impressas_unicas()]
    pl = _plotter(largura, altura)
    x, y, linha_h, col = 0.0, 0.0, 0.0, 0
    todos = []
    for p in pecas:
        x0, y0, z0, x1, y1, z1 = caixa_limite(p)
        w, h = x1 - x0, y1 - y0
        q = p.translate([x - x0, y - y0, 0])
        todos.append(q)
        _add(pl, q, mont.cor, contorno=True)
        x += w + 15
        linha_h = max(linha_h, h)
        col += 1
        if col >= colunas:
            col, x, y = 0, 0.0, y - linha_h - 15
            linha_h = 0.0
    caixa = caixa_limite(uniao(todos))
    _chao(pl, caixa)
    _camera(pl, caixa, "iso", 1.05)
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    pl.screenshot(arquivo)
    pl.close()
    return arquivo
