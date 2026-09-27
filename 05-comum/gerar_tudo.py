"""Regenera tudo dos 4 robôs: 3D (STL, GLB, imagens), elétrica e documentos
derivados, e a imagem da família (os 4 lado a lado).

    python gerar_tudo.py            tudo (leva alguns minutos)
    python gerar_tudo.py --rapido   sem as imagens do 3D

A ordem importa: o 3D escreve 3d/conferencia.json (massa e medidas) e os
documentos usam esses números.
"""
from __future__ import annotations

import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
GERADORES = [
    ("01-robo1-garantia-arduino", "gerar_robo1.py"),
    ("02-robo2-intermediario-esp32", "gerar_robo2.py"),
    ("03-robo3-avancado-esp32s3", "gerar_robo3.py"),
    ("04-robo4-visao-raspberry-pi", "gerar_robo4.py"),
]


def familia(arquivo):
    """Os 4 robôs lado a lado, na mesma escala (imagem para o README e o site)."""
    sys.path.insert(0, AQUI)
    from cad import render as R
    from cad.geo import matriz
    from cad.montagem import Montagem
    import importlib.util
    mods = []
    for pasta, script in GERADORES:
        sp = importlib.util.spec_from_file_location(script[:-3], os.path.join(RAIZ, pasta, "3d", script))
        mod = importlib.util.module_from_spec(sp)
        sys.path.insert(0, os.path.join(RAIZ, pasta, "3d"))
        sp.loader.exec_module(mod)
        mods.append(mod)
    todos = Montagem("Família OBR", "#888888")
    for k, mod in enumerate(mods):
        m = mod.montar()
        dx = (1.5 - k) * 230.0          # robô 1 à esquerda de quem olha de frente
        for it in m.itens:
            if it.tipo == "contexto":
                continue
            todos.add(it.nome + f" #{k}", it.comp, it.tipo, it.etapa, it.explode, M=matriz(dx, 0, 0))
    R.renderizar(todos, arquivo, (0.32, 1.0, 0.42), 2400, 1000, zoom=1.9, chao=False)
    R.recortar_branco(arquivo)


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    for pasta, script in GERADORES:
        print(f"\n### {pasta}")
        subprocess.run([sys.executable, script] + (["--rapido"] if rapido else []),
                       cwd=os.path.join(RAIZ, pasta, "3d"), check=True)
    subprocess.run([sys.executable, "gerar_documentos.py"], cwd=AQUI, check=True)
    if not rapido:
        familia(os.path.join(RAIZ, "imagens", "familia_4_robos.png"))
        print("familia_4_robos.png ok")
