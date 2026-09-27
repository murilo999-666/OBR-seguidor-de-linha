"""Conferências de um robô montado contra as regras da OBR 2026 e exportação.

Limites que saem do manual (v1.1, jul/2026) e do manual da arena (v1.2):
  - Passagem: 250 x 250 mm por fora, madeira de 10 mm -> ~230 mm livres de
    largura e ~240 mm de altura (manual da arena, p. 8).
  - Pontes: altura livre mínima de 250 mm (+-2) (manual, p. 23).
  - Entrada da sala de resgate: 250 a 300 mm (p. 38).
  - Linha pode passar a 115 mm de parede, pilar ou obstáculo (p. 24; 100 mm
    na Nacional): o que gira em volta do robô além disso pode raspar.
  - Lombada até 10 mm (p. 29); desnível entre ladrilhos até 3 mm (p. 22).
Metas de projeto (com folga): largura <= 190 mm, altura <= 200 mm.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np

from .geo import caixa_limite, para_trimesh
from .montagem import MESA_MM

LIM = {
    "passagem_largura_livre": 230.0, "passagem_altura_livre": 240.0,
    "meta_largura": 190.0, "meta_altura": 200.0,
    "linha_ate_parede": 115.0, "linha_ate_parede_nacional": 100.0,
    "lombada_max": 10.0,
}


def raio_de_giro(mont, pivo=(0.0, 0.0)):
    """Maior distância, no plano, de um ponto do robô ao centro de giro."""
    px, py = pivo
    rmax, quem = 0.0, ""
    for it in mont.itens:
        if it.tipo not in ("impressa", "comprada"):
            continue
        v = np.asarray(para_trimesh(it.man).vertices)
        r = np.sqrt((v[:, 0] - px) ** 2 + (v[:, 1] - py) ** 2).max()
        if r > rmax:
            rmax, quem = float(r), it.nome
    return rmax, quem


def vao_livre(mont, excluir=("Roda",), zmax=60.0):
    """Menor altura de qualquer peça (exceto rodas e o que for pedido) ao chão."""
    zmin, quem = 1e9, ""
    for it in mont.itens:
        if it.tipo not in ("impressa", "comprada"):
            continue
        if any(it.nome.startswith(e) for e in excluir):
            continue
        z0 = caixa_limite(it.man)[2]
        if z0 < zmin:
            zmin, quem = z0, it.nome
    return zmin, quem


def conferir(mont, pivo=(0.0, 0.0), excluir_vao=("Roda",)):
    x0, y0, z0, x1, y1, z1 = mont.caixa_total()
    larg, comp, alt = x1 - x0, y1 - y0, z1 - z0
    rg, rg_quem = raio_de_giro(mont, pivo)
    vz, vz_quem = vao_livre(mont, excluir_vao)
    cg = mont.centro_de_massa()
    res = {
        "robo": mont.nome,
        "dimensoes_mm": {"largura": round(larg, 1), "comprimento": round(comp, 1), "altura": round(alt, 1)},
        "massa_estimada_g": round(mont.massa_total_g(), 0),
        "centro_de_massa_mm": [round(float(c), 1) for c in cg],
        "raio_de_giro_mm": {"valor": round(rg, 1), "peca_mais_longe": rg_quem, "pivo": list(pivo)},
        "menor_altura_ao_chao_mm": {"valor": round(vz, 1), "peca": vz_quem},
        "regras": {
            "cabe_na_passagem_230x240": larg <= LIM["passagem_largura_livre"] and alt <= LIM["passagem_altura_livre"],
            "dentro_da_meta_190x200": larg <= LIM["meta_largura"] and alt <= LIM["meta_altura"],
            "gira_sem_raspar_parede_a_115mm": rg <= LIM["linha_ate_parede"],
            "gira_sem_raspar_parede_a_100mm": rg <= LIM["linha_ate_parede_nacional"],
        },
    }
    return res


def conferir_e_exportar(mont, pasta_3d, nome, rapido=False, pivo=(0.0, 0.0), extra_imagens=None,
                        excluir_vao=("Roda",), filtro_interf=None):
    pasta_robo = os.path.dirname(pasta_3d)
    pasta_img = os.path.join(pasta_robo, "imagens")
    res = conferir(mont, pivo, excluir_vao)
    res["pecas_impressas"] = mont.relatorio_impressas()
    res["interferencias"] = mont.interferencias(filtro_interf)
    res["arquivos_stl"] = mont.exportar_stl(os.path.join(pasta_3d, "imprimir"), nome)
    os.makedirs(os.path.join(pasta_3d, "montagem"), exist_ok=True)
    mont.exportar_glb(os.path.join(pasta_3d, "montagem", f"{nome}_montado.glb"))
    mont.exportar_stl_montagem(os.path.join(pasta_3d, "montagem", f"{nome}_montado.stl"))
    with open(os.path.join(pasta_3d, "montagem", f"{nome}_pecas.json"), "w", encoding="utf-8") as f:
        json.dump(mont.manifesto(), f, ensure_ascii=False, indent=1)
    with open(os.path.join(pasta_3d, "conferencia.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=float)
    _imprimir_resumo(res)
    if not rapido:
        from . import render as R
        R.renderizar(mont, os.path.join(pasta_img, f"{nome}_iso.png"), "iso")
        R.renderizar(mont, os.path.join(pasta_img, f"{nome}_iso_tras.png"), "iso_tras")
        R.renderizar(mont, os.path.join(pasta_img, f"{nome}_frente.png"), "frente", chao=False)
        R.renderizar(mont, os.path.join(pasta_img, f"{nome}_lado.png"), "lado", chao=False)
        R.renderizar(mont, os.path.join(pasta_img, f"{nome}_cima.png"), "cima", chao=False)
        R.renderizar(mont, os.path.join(pasta_img, f"{nome}_baixo.png"), "baixo", chao=False)
        R.renderizar_explodida(mont, os.path.join(pasta_img, f"{nome}_explodida.png"))
        R.renderizar_pecas(mont, os.path.join(pasta_img, f"{nome}_pecas_para_imprimir.png"))
        for n in sorted(mont.etapas):
            R.renderizar_etapa(mont, n, os.path.join(pasta_img, "montagem", f"{nome}_passo_{n:02d}.png"),
                               vista=mont.vistas_etapa.get(n, "iso"))
        for fn in (extra_imagens or []):
            fn(mont, pasta_img)
    return res


def _imprimir_resumo(res):
    d = res["dimensoes_mm"]
    print(f"== {res['robo']}")
    print(f"   {d['largura']} x {d['comprimento']} x {d['altura']} mm (L x C x A), massa ~{res['massa_estimada_g']:.0f} g,"
          f" CG {res['centro_de_massa_mm']}")
    print(f"   raio de giro {res['raio_de_giro_mm']['valor']} mm ({res['raio_de_giro_mm']['peca_mais_longe']}),"
          f" menor altura ao chão {res['menor_altura_ao_chao_mm']['valor']} mm ({res['menor_altura_ao_chao_mm']['peca']})")
    for k, v in res["regras"].items():
        print(f"   {'OK ' if v else 'NÃO'} {k}")
    for p in res["pecas_impressas"]:
        flag = "" if (p["fechada"] and p["corpos"] == 1 and p["cabe_na_mesa"]) else "   <-- VER"
        print(f"   {p['codigo']:6s} {p['quantidade']}x {p['nome']:26s} {p['dim_mm']} mm {p['massa_g']:6.1f} g"
              f" fechada={p['fechada']} corpos={p['corpos']} mesa={p['cabe_na_mesa']}{flag}")
    if res["interferencias"]:
        print("   INTERFERÊNCIAS:")
        for a, b, v in res["interferencias"]:
            print(f"     {a}  x  {b}: {v} mm3")
    else:
        print("   sem interferência entre peças")
