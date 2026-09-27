"""Montagem de um robô: peças posicionadas, conferências e exportação.

Tipos de item:
  "impressa"  peça impressa em 3D (vira STL em 3d/imprimir/)
  "comprada"  componente comprado ou do kit
  "fixacao"   parafuso, abraçadeira, fita (só visual)
  "contexto"  elementos da arena usados em imagens (não fazem parte do robô)

Cada item tem uma "etapa" (passo do manual de montagem) e um vetor de explosão
para a vista explodida.
"""
from __future__ import annotations

import json
import math
import os
import re
from dataclasses import dataclass, field

import numpy as np
import trimesh

from .componentes import Comp, Solido
from .geo import (aplicar, caixa_limite, hex_para_rgba, matriz, num_corpos,
                  para_trimesh, uniao)

MESA_MM = (250.0, 250.0)   # impressora da escola: mesa 25 x 25 cm (medida em 24/09)
DENSIDADE_PLA = 1.24       # g/cm3
ESPESSURA_CASCA = 0.9      # mm, média de paredes (1,6) e topo/fundo (0,8)
INFILL = 0.20


@dataclass
class Item:
    nome: str
    comp: Comp
    tipo: str = "comprada"
    etapa: int = 1
    explode: tuple = (0.0, 0.0, 0.0)
    codigo: str = ""
    grupo: str = ""
    impressao: dict = field(default_factory=dict)

    @property
    def man(self):
        return self.comp.uniao()


class Montagem:
    def __init__(self, nome, cor_impressa):
        self.nome = nome
        self.cor = cor_impressa
        self.itens: list[Item] = []
        self.etapas: dict[int, str] = {}
        self.vistas_etapa: dict[int, str] = {}

    # ------------------------------------------------------------- inserir
    def add(self, nome, comp, tipo="comprada", etapa=1, explode=(0, 0, 0), M=None, codigo="",
            grupo="", impressao=None):
        if M is not None:
            comp = comp.transformado(M)
        it = Item(nome, comp, tipo, etapa, tuple(explode), codigo, grupo, impressao or {})
        self.itens.append(it)
        return it

    def add_impressa(self, codigo, nome, man, etapa, explode=(0, 0, 0), rot_impressao=(0, 0, 0),
                     notas="", cor=None, grupo=""):
        """Peça impressa: man já no referencial do robô.

        rot_impressao = (rx, ry, rz) em graus: como a peça deita na mesa.
        """
        comp = Comp(nome, [Solido(man, cor or self.cor, nome)], 0.0, "impressa em PLA")
        imp = {"rot": tuple(rot_impressao), "notas": notas}
        return self.add(nome, comp, "impressa", etapa, explode, None, codigo, grupo, imp)

    def descrever_etapa(self, n, texto, vista="iso"):
        self.etapas[n] = texto
        self.vistas_etapa[n] = vista

    def itens_tipo(self, *tipos):
        return [i for i in self.itens if i.tipo in tipos]

    # --------------------------------------------------------- conferências
    @staticmethod
    def massa_impressa_g(man):
        v = man.volume()
        a = man.surface_area()
        casca = min(v, a * ESPESSURA_CASCA)
        return (casca + INFILL * (v - casca)) / 1000.0 * DENSIDADE_PLA

    def peca_para_impressao(self, it):
        """Peça na orientação de impressão, apoiada em z = 0 e centrada."""
        rx, ry, rz = it.impressao.get("rot", (0, 0, 0))
        m = it.man.rotate([rx, ry, rz])
        x0, y0, z0, x1, y1, z1 = caixa_limite(m)
        return m.translate([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])

    def impressas_unicas(self):
        """Uma entrada por código de peça: (item, quantidade)."""
        vistos, ordem = {}, []
        for it in self.itens_tipo("impressa"):
            if it.codigo not in vistos:
                vistos[it.codigo] = [it, 0]
                ordem.append(it.codigo)
            vistos[it.codigo][1] += 1
        return [tuple(vistos[c]) for c in ordem]

    @staticmethod
    def nome_base(it):
        """Nome sem o número do fim ("Coluna 3" -> "Coluna")."""
        return re.sub(r"\s+\d+$", "", it.nome)

    def relatorio_impressas(self):
        linhas = []
        for it, qtd in self.impressas_unicas():
            p = self.peca_para_impressao(it)
            x0, y0, z0, x1, y1, z1 = caixa_limite(p)
            tm = para_trimesh(p)
            cabe = (x1 - x0) <= MESA_MM[0] - 10 and (y1 - y0) <= MESA_MM[1] - 10
            linhas.append({
                "codigo": it.codigo, "nome": self.nome_base(it), "quantidade": qtd,
                "dim_mm": (round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1)),
                "volume_cm3": round(p.volume() / 1000.0, 1),
                "massa_g": round(self.massa_impressa_g(p), 1),
                "fechada": bool(tm.is_watertight),
                "corpos": num_corpos(p),
                "cabe_na_mesa": bool(cabe),
                "notas": it.impressao.get("notas", ""),
            })
        return linhas

    def interferencias(self, filtro=None, limite_mm3=1.0):
        """Volume de interseção entre pares de itens (exceto contexto).

        filtro(a, b) -> bool diz se o par deve ser conferido. Devolve lista de
        (nome_a, nome_b, volume_mm3) com volume acima do limite.
        """
        its = [i for i in self.itens if i.tipo in ("impressa", "comprada")]
        mans = [i.man for i in its]
        caixas = [caixa_limite(m) for m in mans]
        achados = []
        for a in range(len(its)):
            for b in range(a + 1, len(its)):
                if filtro and not filtro(its[a], its[b]):
                    continue
                A, B = caixas[a], caixas[b]
                if A[3] < B[0] or B[3] < A[0] or A[4] < B[1] or B[4] < A[1] or A[5] < B[2] or B[5] < A[2]:
                    continue
                v = (mans[a] ^ mans[b]).volume()
                if v > limite_mm3:
                    achados.append((its[a].nome, its[b].nome, round(v, 1)))
        return achados

    def caixa_total(self, tipos=("impressa", "comprada", "fixacao")):
        cs = [caixa_limite(i.man) for i in self.itens if i.tipo in tipos]
        c = np.array(cs)
        return (c[:, 0].min(), c[:, 1].min(), c[:, 2].min(), c[:, 3].max(), c[:, 4].max(), c[:, 5].max())

    def massa_total_g(self):
        m = 0.0
        for it in self.itens:
            if it.tipo == "impressa":
                m += self.massa_impressa_g(it.man)
            elif it.tipo in ("comprada", "fixacao"):
                m += it.comp.massa_g
        return m

    def centro_de_massa(self):
        """CG aproximado: cada item concentrado no centro da sua caixa limite."""
        soma, mt = np.zeros(3), 0.0
        for it in self.itens:
            if it.tipo == "impressa":
                m = self.massa_impressa_g(it.man)
            elif it.tipo in ("comprada", "fixacao"):
                m = it.comp.massa_g
            else:
                continue
            x0, y0, z0, x1, y1, z1 = caixa_limite(it.man)
            soma += m * np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
            mt += m
        return soma / mt

    # ------------------------------------------------------------ exportar
    def arquivo_stl(self, it, qtd):
        sufixo = f"_x{qtd}" if qtd > 1 else ""
        return f"{it.codigo}_{_slug(self.nome_base(it))}{sufixo}.stl"

    def exportar_stl(self, pasta, prefixo):
        os.makedirs(pasta, exist_ok=True)
        for antigo in os.listdir(pasta):          # não deixar STL velho para trás
            if antigo.lower().endswith(".stl"):
                os.remove(os.path.join(pasta, antigo))
        arquivos = []
        for it, qtd in self.impressas_unicas():
            p = self.peca_para_impressao(it)
            nome = self.arquivo_stl(it, qtd)
            para_trimesh(p).export(os.path.join(pasta, nome))
            arquivos.append(nome)
        return arquivos

    def cena_trimesh(self, tipos=("impressa", "comprada", "fixacao"), pose_override=None):
        cena = trimesh.Scene()
        for k, it in enumerate(self.itens):
            if it.tipo not in tipos:
                continue
            por_cor = {}
            for s in it.comp.solidos:
                por_cor.setdefault(s.cor, []).append(s.man)
            for j, (cor, ms) in enumerate(por_cor.items()):
                tm = para_trimesh(uniao(ms))
                tm.visual = trimesh.visual.ColorVisuals(tm, face_colors=hex_para_rgba(cor))
                cena.add_geometry(tm, node_name=f"i{k:03d}_{j}", geom_name=f"g{k:03d}_{j}")
        return cena

    def exportar_glb(self, caminho, tipos=("impressa", "comprada", "fixacao")):
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        self.cena_trimesh(tipos).export(caminho)

    def exportar_stl_montagem(self, caminho):
        """STL único do robô montado (para abrir em qualquer visualizador)."""
        ms = [i.man for i in self.itens if i.tipo in ("impressa", "comprada", "fixacao")]
        para_trimesh(uniao(ms)).export(caminho)

    def manifesto(self):
        itens = []
        for k, it in enumerate(self.itens):
            if it.tipo == "contexto":
                continue
            nos = [f"i{k:03d}_{j}" for j in range(len({s.cor for s in it.comp.solidos}))]
            x0, y0, z0, x1, y1, z1 = caixa_limite(it.man)
            itens.append({"nome": it.nome, "tipo": it.tipo, "etapa": it.etapa, "codigo": it.codigo,
                          "explode": list(map(float, it.explode)), "nos": nos,
                          "centro": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]})
        return {"robo": self.nome, "etapas": self.etapas, "itens": itens}


def _slug(txt):
    import unicodedata
    t = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode()
    t = "".join(c if c.isalnum() else "_" for c in t.lower())
    while "__" in t:
        t = t.replace("__", "_")
    return t.strip("_")
