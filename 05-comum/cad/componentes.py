"""Componentes comprados, modelados para visualização e para checar encaixe.

Cada função devolve um Comp: uma lista de sólidos coloridos no referencial local
do componente, mais a massa e a FONTE de cada cota. Quando a cota vem de módulo
genérico de marketplace, a fonte diz "CONFERIR" e a peça impressa que segura o
componente foi desenhada com folga (bandeja, rasgo ou abraçadeira), não com furo
exato. Regra da skill 3d-modeling: não inventar cota de componente.

Referencial de cada componente está descrito na docstring da função.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .geo import (aplicar, caixa, caixa_c, cilindro, cilindro_base, esfera,
                  extrudar_perfil, matriz, menos, placa_arred, poligono, uniao)
import manifold3d as m3

# ----------------------------------------------------------------- cores
COR = {
    "pcb_verde": "#1f7a3d", "pcb_azul": "#1d5fa6", "pcb_preto": "#202020",
    "pcb_roxo": "#5b2d8c", "pcb_vermelho": "#b3261e", "uno": "#008c95",
    "fenolite": "#c79a55", "metal": "#b9bcc0", "metal_escuro": "#7b7f86",
    "prata": "#d9dde2", "preto": "#1c1c1c", "cinza": "#5a5a5a", "branco": "#f1f1ef",
    "amarelo_tt": "#f2c230", "borracha": "#262626", "azul_bateria": "#2f6fd6",
    "vermelho": "#d23b2e", "verde": "#1aa34a", "azul_servo": "#2a5fbf",
    "cobre": "#c8733a", "ouro": "#d8b04a", "laranja": "#ee7a22", "bege": "#e9e2cf",
    "lipo": "#2b2b2b", "lipo_faixa": "#e7b416", "vidro": "#9ab7c9",
}


@dataclass
class Solido:
    man: object
    cor: str
    nome: str = ""


@dataclass
class Comp:
    nome: str
    solidos: list
    massa_g: float = 0.0
    fonte: str = ""
    ancoras: dict = field(default_factory=dict)

    def transformado(self, M):
        """Cópia com todos os sólidos e âncoras transformados pela matriz 4x4 M."""
        M = np.asarray(M, float)
        sol = [Solido(aplicar(s.man, M), s.cor, s.nome) for s in self.solidos]
        anc = {}
        for k, p in self.ancoras.items():
            if isinstance(p, tuple) and len(p) == 3 and all(isinstance(c, (int, float)) for c in p):
                v = M @ np.array([p[0], p[1], p[2], 1.0])
                anc[k] = tuple(float(c) for c in v[:3])
            else:
                anc[k] = p          # listas de furos ficam no referencial do componente
        return Comp(self.nome, sol, self.massa_g, self.fonte, anc)

    def uniao(self):
        return uniao([s.man for s in self.solidos])


def _pinos(n, passo, x0, y0, z0, altura, eixo="x", cor=COR["ouro"]):
    """Fileira de pinos quadrados 0,64 mm (só visual)."""
    ms = []
    for i in range(n):
        dx, dy = (i * passo, 0) if eixo == "x" else (0, i * passo)
        ms.append(caixa(0.64, 0.64, altura, x0 + dx, y0 + dy, z0))
    return Solido(uniao(ms), cor, "pinos")


def _barra_pinos(n, passo, x0, y0, z0, eixo="x"):
    """Barra de pinos macho: base plástica preta + pinos.

    z0 >= 0: barra em cima da placa, pinos para cima (ex.: L298N, Uno).
    z0 < 0: barra embaixo da placa, pinos para baixo (placa que encaixa em barra
    fêmea na placa ilhada, ex.: ESP32, TB6612).
    """
    comp = (n - 1) * passo + 2.54
    if eixo == "x":
        base = caixa(comp, 2.54, 2.5, x0 + (n - 1) * passo / 2, y0, z0)
    else:
        base = caixa(2.54, comp, 2.5, x0, y0 + (n - 1) * passo / 2, z0)
    if z0 >= 0:
        pinos = _pinos(n, passo, x0, y0, z0 - 1.6, 1.6 + 8.5, eixo)
    else:
        pinos = _pinos(n, passo, x0, y0, z0 - 6.0, 6.0 + 2.5 + 1.5, eixo)
    return [Solido(base, COR["preto"], "barra"), pinos]


# ================================================================ MOTORES
def motor_tt():
    """Motor TT amarelo 1:48 (kit do governo).

    Referencial: origem no centro do eixo de saída. Eixo de saída ao longo de X
    (duplo, sai dos dois lados). A caixa se estende para -Y (lado do motor).
    Cotas: 70 x 22 x 18,8 mm e 29 g (Adafruit 3777 / Stemedu, 1:48, 200 rpm a 6 V).
    Posição do eixo (16,2 mm da ponta da caixa) medida num modelo STL de chassi
    2WD usado no projeto do sumô. Eixo Ø5,4 com duas faces planas.
    """
    s = []
    cx = caixa(18.8, 41.0, 22.4, 0, 16.2 - 20.5, -11.2)          # caixa de redução
    s.append(Solido(cx, COR["amarelo_tt"], "caixa"))
    lata = cilindro(10.0, 26.2, (0, -24.8 - 13.1, 0), "y", 36)   # motor 130
    lata = lata ^ caixa(15.0, 30.0, 22.0, 0, -37.9, -11.0)       # lados achatados
    s.append(Solido(lata, COR["prata"], "motor"))
    tampa = cilindro(5.0, 3.0, (0, -52.5, 0), "y", 24)
    s.append(Solido(tampa, COR["metal_escuro"], "tampa"))
    eixo = cilindro(2.7, 36.0, (0, 0, 0), "x", 24) ^ caixa(36.0, 3.7, 6.0, 0, 0, -3.0)
    s.append(Solido(eixo, COR["branco"], "eixo"))
    return Comp("Motor TT 1:48", s, 29.0,
                "Adafruit 3777 / Stemedu (70x22x18,8 mm, 29 g); eixo a 16,2 mm da ponta medido em STL",
                {"eixo": (0, 0, 0), "frente_caixa": (0, 16.2, 0), "fim_motor": (0, -54.0, 0)})


def roda_tt(d=65.0, largura=26.0):
    """Roda de kit para motor TT (pneu de borracha + cubo amarelo).

    Referencial: centro da roda na origem, eixo em X. Cotas típicas de kit
    (65 x 26 mm, ~30 g): CONFERIR o diâmetro da roda da escola (há de 65 e 68 mm).
    """
    r = d / 2
    pneu = cilindro(r, largura, (0, 0, 0), "x", 64) - cilindro(r - 7.5, largura + 2, (0, 0, 0), "x", 48)
    cubo = cilindro(r - 7.5, largura - 6, (0, 0, 0), "x", 48)
    furos = uniao([cilindro(4.2, largura, (0, (r - 13.5) * math.cos(a), (r - 13.5) * math.sin(a)), "x", 16)
                   for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)])
    cubo = cubo - furos
    return Comp("Roda 65 mm (kit)", [Solido(pneu, COR["borracha"], "pneu"), Solido(cubo, COR["amarelo_tt"], "cubo")],
                30.0, "Kit escolar típico: 65 x 26 mm, CONFERIR", {"centro": (0, 0, 0)})


def motor_n20(encoder=False):
    """Micromotor N20 com caixa de redução metálica (6 V, 300 rpm, 100:1).

    Referencial: origem no centro da face de saída da caixa. Eixo de saída em +X,
    corpo em -X. Seção 12 (Y) x 10 (Z).
    Cotas e dados: RoboCore "Micro Motor com Caixa de Redução 6V 300RPM":
    35 x 10 x 12 mm, ~15 g, eixo D de 3 mm; 300 rpm e 120 mA em vazio,
    1,6 A e 1,7 kgf.cm com eixo travado (6 V).
    """
    s = []
    cx = caixa(9.5, 12.0, 10.0, -4.75, 0, -5.0)
    s.append(Solido(cx, COR["metal"], "caixa"))
    lata = cilindro(6.0, 15.0, (-9.5 - 7.5, 0, 0), "x", 32) ^ caixa(15.0, 12.0, 10.0, -17.0, 0, -5.0)
    s.append(Solido(lata, COR["prata"], "motor"))
    tampa = caixa(2.0, 10.0, 9.0, -25.5, 0, -4.5)
    s.append(Solido(tampa, COR["preto"], "tampa"))
    eixo = cilindro(1.5, 10.0, (5.0, 0, 0), "x", 16) ^ caixa(10.0, 3.0, 2.5, 5.0, 0, -1.5)
    s.append(Solido(eixo, COR["metal_escuro"], "eixo"))
    comp_total = 26.5
    if encoder:
        enc = cilindro(6.0, 1.0, (-28.0, 0, 0), "x", 24)
        pcb = caixa(1.2, 17.0, 14.0, -30.0, 0, -7.0)
        s += [Solido(enc, COR["preto"], "disco"), Solido(pcb, COR["pcb_verde"], "encoder")]
        comp_total = 31.0
    return Comp("Motor N20 6 V 300 rpm", s, 15.0,
                "RoboCore: 35x10x12 mm, 15 g, 300 rpm, 1,7 kgf.cm e 1,6 A travado a 6 V",
                {"eixo": (0, 0, 0), "fim": (-comp_total, 0, 0)})


def roda_n20(d=43.0, largura=19.0):
    """Roda de borracha 43 mm com furo D para N20 (anúncio AliExpress da lista).

    Referencial: centro na origem, eixo em X. Largura típica 18-19 mm: CONFERIR.
    """
    r = d / 2
    pneu = cilindro(r, largura, (0, 0, 0), "x", 56) - cilindro(r - 5.0, largura + 2, (0, 0, 0), "x", 40)
    cubo = cilindro(r - 5.0, largura - 3, (0, 0, 0), "x", 40)
    cubo = cubo - uniao([cilindro(3.2, largura, (0, 9.0 * math.cos(a), 9.0 * math.sin(a)), "x", 16)
                         for a in np.linspace(0, 2 * math.pi, 5, endpoint=False)])
    return Comp("Roda 43 mm para N20", [Solido(pneu, COR["borracha"], "pneu"), Solido(cubo, COR["branco"], "cubo")],
                9.0, "Anúncio da lista da escola (43 mm, furo D 3 mm); largura CONFERIR", {"centro": (0, 0, 0)})


# ========================================================= PLACAS DE CONTROLE
UNO_FUROS = [(14.0, 2.5), (15.3, 50.7), (66.1, 7.6), (66.1, 35.5)]


def arduino_uno():
    """Arduino Uno R3.

    Referencial: canto inferior esquerdo da placa (lado do USB em x = 0), face de
    baixo da placa em z = 0. Placa 68,6 x 53,3 x 1,6 mm.
    Furos Ø3,2 nas posições do desenho oficial do Arduino (UNO_FUROS).
    """
    s = []
    pcb = caixa(68.6, 53.3, 1.6, 34.3, 26.65, 0)
    pcb = menos(pcb, [cilindro_base(1.6, 4, x, y, -1, 16) for x, y in UNO_FUROS])
    s.append(Solido(pcb, COR["uno"], "placa"))
    s.append(Solido(caixa(16.0, 12.0, 11.0, -6.2 + 8.0, 44.1, 1.6), COR["prata"], "usb-b"))
    s.append(Solido(caixa(13.5, 9.0, 11.0, -1.8 + 6.75, 7.8, 1.6), COR["preto"], "p4"))
    s.append(Solido(caixa(35.0, 7.6, 4.0, 47.0, 24.0, 1.6), COR["preto"], "atmega"))
    s.append(Solido(caixa(33.5, 2.5, 8.5, 45.5, 50.8, 1.6), COR["preto"], "barra digital"))
    s.append(Solido(caixa(33.5, 2.5, 8.5, 45.5, 2.5, 1.6), COR["preto"], "barra analog/alim"))
    s.append(Solido(caixa(6.0, 6.0, 3.0, 9.0, 30.0, 1.6), COR["metal"], "reset"))
    return Comp("Arduino Uno R3", s, 25.0, "Desenho oficial Arduino Uno R3 (68,6 x 53,3 mm, furos)",
                {"furos": UNO_FUROS})


def esp32_devkit_v1():
    """ESP32 DevKit V1 (DOIT, 30 pinos, WROOM-32).

    Referencial: centro da placa, face de baixo em z = 0, comprimento em Y com o
    USB para -Y. Fileiras de pinos a 25,4 mm (x = ±12,7). CONFERIR: há clones
    com fileiras a 22,86 mm; a placa ilhada usa barra fêmea, então só muda a
    posição da segunda fileira.
    """
    s = []
    s.append(Solido(caixa(28.3, 51.4, 1.6, 0, 0, 0), COR["pcb_preto"], "placa"))
    s.append(Solido(caixa(18.0, 25.5, 0.9, 0, 12.9, 1.6), COR["pcb_preto"], "modulo"))
    s.append(Solido(caixa(15.4, 17.8, 2.4, 0, 9.0, 2.5), COR["prata"], "blindagem"))
    s.append(Solido(caixa(7.5, 5.5, 3.0, 0, -24.0, 1.6), COR["prata"], "micro-usb"))
    for x in (-6.0, 6.0):
        s.append(Solido(caixa(4.0, 3.0, 1.8, x, -20.0, 1.6), COR["preto"], "botao"))
    for x in (-12.7, 12.7):
        s += _barra_pinos(15, 2.54, x, -17.78, -2.5, "y")
    return Comp("ESP32 DevKit V1 (30 pinos)", s, 8.0,
                "Placa DOIT 30 pinos típica (51,4 x 28,3 mm); fileiras a 25,4 mm CONFERIR", {})


def esp32_s3_devkitc1():
    """ESP32-S3-DevKitC-1 v1.1 (N16R8).

    Referencial: centro da placa, face de baixo em z = 0, comprimento em Y com os
    dois USB-C para -Y. Placa 25,40 x 62,74 mm, fileiras a 22,86 mm, 22 pinos por
    lado. Cotas do desenho oficial Espressif DXF_ESP32-S3-DevKitC-1_V1.1_20220429.
    """
    s = []
    L = 62.74
    s.append(Solido(caixa(25.4, L, 1.6, 0, 0, 0), COR["pcb_preto"], "placa"))
    s.append(Solido(caixa(18.0, 25.5, 0.9, 0, L / 2 - 12.75 + 2.0, 1.6), COR["pcb_preto"], "modulo"))
    s.append(Solido(caixa(15.8, 17.6, 2.3, 0, L / 2 - 16.5, 2.5), COR["prata"], "blindagem"))
    for x in (-6.35, 6.35):
        s.append(Solido(caixa(8.9, 7.3, 3.2, x, -L / 2 + 3.0, 1.6), COR["prata"], "usb-c"))
    y1 = L / 2 - 1.40  # centro do primeiro pino, 1,40 mm da borda da antena (DXF)
    for x in (-11.43, 11.43):
        s += _barra_pinos(22, 2.54, x, y1 - 21 * 2.54, -2.5, "y")
    return Comp("ESP32-S3-DevKitC-1", s, 10.0,
                "Espressif DXF v1.1: 25,40 x 62,74 mm, fileiras a 22,86 mm", {})


def raspberry_pi(modelo=5, cooler=True):
    """Raspberry Pi 4 ou 5 (mesma furação).

    Referencial: canto inferior esquerdo da placa (lado das portas USB/Ethernet
    em x = 85), face de baixo em z = 0. Placa 85 x 56 mm, furos M2,5 a 3,5 mm das
    bordas, 58 x 49 mm entre centros (desenho mecânico oficial).
    """
    s = []
    furos = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
    pcb = menos(caixa(85.0, 56.0, 1.4, 42.5, 28.0, 0), [cilindro_base(1.375, 4, x, y, -1, 16) for x, y in furos])
    s.append(Solido(pcb, COR["pcb_verde"], "placa"))
    ys = (10.25, 29.0, 47.0) if modelo == 5 else (9.0, 27.0, 45.75)
    for i, y in enumerate(ys):
        eth = (i == 0) if modelo == 5 else (i == 2)
        if eth:
            s.append(Solido(caixa(21.0, 16.0, 13.5, 76.5, y, 1.4), COR["prata"], "ethernet"))
        else:
            s.append(Solido(caixa(17.5, 14.5, 16.0, 78.0, y, 1.4), COR["prata"], "usb"))
    s.append(Solido(caixa(51.0, 5.0, 8.5, 32.5, 53.0, 1.4), COR["preto"], "gpio"))
    s.append(Solido(caixa(9.0, 7.5, 3.3, 11.2, 3.2, 1.4), COR["prata"], "usb-c"))
    for x in (25.8, 39.2):
        s.append(Solido(caixa(7.5, 6.5, 3.0, x, 3.0, 1.4), COR["prata"], "micro-hdmi"))
    if cooler and modelo == 5:
        s.append(Solido(caixa(46.0, 36.0, 9.0, 30.0, 27.0, 1.4 + 1.2), COR["preto"], "cooler ativo"))
        s.append(Solido(cilindro_base(14.0, 1.0, 30.0, 27.0, 11.6, 32), COR["cinza"], "ventoinha"))
    elif cooler:
        s.append(Solido(caixa(14.0, 14.0, 6.0, 30.0, 32.0, 2.5), COR["metal"], "dissipador"))
    return Comp(f"Raspberry Pi {modelo}", s, 46.0 + (20.0 if cooler and modelo == 5 else 0),
                "Desenho mecânico oficial Raspberry Pi 4/5 (85 x 56 mm, furos 58 x 49)", {"furos": furos})


# ============================================================ POTÊNCIA
def l298n():
    """Módulo ponte H L298N (vermelho, com dissipador).

    Referencial: centro da placa, face de baixo em z = 0. 43 x 43 mm, furos Ø3
    a 37 mm entre centros, altura ~27 mm. Cotas de anúncio típico: CONFERIR
    (o projeto do seguidor de competição já esbarrou nessas 4 cotas).
    """
    s = []
    furos = [(-18.5, -18.5), (18.5, -18.5), (-18.5, 18.5), (18.5, 18.5)]
    pcb = menos(caixa(43.0, 43.0, 1.6, 0, 0, 0), [cilindro_base(1.6, 4, x, y, -1, 16) for x, y in furos])
    s.append(Solido(pcb, COR["pcb_vermelho"], "placa"))
    dis = uniao([caixa(2.0, 16.0, 25.0, x, 6.0, 1.6) for x in np.linspace(-10.5, 10.5, 7)] +
                [caixa(23.0, 16.0, 3.0, 0, 6.0, 1.6)])
    s.append(Solido(dis, COR["preto"], "dissipador"))
    for x in (-18.0, 18.0):
        s.append(Solido(caixa(7.5, 10.0, 10.0, x, 4.0, 1.6), COR["azul_servo"], "borne motor"))
    s.append(Solido(caixa(15.0, 7.5, 10.0, -8.0, -17.5, 1.6), COR["azul_servo"], "borne alimentacao"))
    s += _barra_pinos(6, 2.54, 3.0, -17.0, 1.6)
    return Comp("Ponte H L298N", s, 30.0, "Anúncio típico: 43 x 43 x 27 mm, furos a 37 mm, CONFERIR",
                {"furos": furos})


def tb6612():
    """Módulo ponte H TB6612FNG (1,2 A por canal, 3,2 A de pico).

    Referencial: centro da placa, face de baixo em z = 0. Placa 20,3 x 20,3 mm com
    2 fileiras de 8 pinos a 17,78 mm (0,7"). CONFERIR no módulo da escola.
    """
    s = [Solido(caixa(20.3, 20.3, 1.6, 0, 0, 0), COR["pcb_vermelho"], "placa"),
         Solido(caixa(7.8, 5.6, 1.5, 0, 0, 1.6), COR["preto"], "TB6612")]
    for x in (-8.89, 8.89):
        s += _barra_pinos(8, 2.54, x, -8.89, -2.5, "y")
    return Comp("Ponte H TB6612FNG", s, 2.0, "Módulo genérico 20,3 x 20,3 mm, 2x8 pinos a 0,7\": CONFERIR", {})


def bateria_2x18650():
    """Suporte 2S para duas 18650 lado a lado, com as células.

    Referencial: centro do suporte, fundo em z = 0, comprimento em Y.
    Cotas típicas 77 x 41 x 20 mm: CONFERIR (se o suporte da escola for em linha,
    150 x 21 mm, a bandeja muda: parâmetro no gerador do robô).
    """
    s = []
    base = caixa(41.0, 77.0, 20.0, 0, 0, 0)
    cav = uniao([cilindro(9.5, 66.0, (x, 0, 11.0), "y", 32) for x in (-9.8, 9.8)])
    base = menos(base, [cav, caixa(38.0, 66.0, 12.0, 0, 0, 12.0)])
    s.append(Solido(base, COR["preto"], "suporte"))
    for x in (-9.8, 9.8):
        s.append(Solido(cilindro(9.2, 65.0, (x, 0, 11.0), "y", 32), COR["azul_bateria"], "18650"))
    return Comp("2x 18650 + suporte 2S", s, 15.0 + 2 * 45.0,
                "Suporte típico lado a lado 77 x 41 x 20 mm, CONFERIR; célula 18650 ~45 g", {})


def lipo_2s(comprimento=72.0, largura=35.0, altura=18.0, massa=85.0, rotulo="1300 mAh"):
    """Bateria LiPo 2S (7,4 V). Referencial: centro, fundo em z = 0, comprimento em Y.

    Dimensões dependem da capacidade: parâmetros. CONFERIR a bateria de vocês.
    """
    corpo = placa_arred(largura, comprimento, altura, 2.0)
    faixa = caixa(largura + 0.4, 18.0, altura + 0.2, 0, 0, 0.0)
    s = [Solido(corpo, COR["lipo"], "LiPo"), Solido(faixa, COR["lipo_faixa"], "rotulo")]
    s.append(Solido(caixa(4.0, 12.0, 3.0, -6.0, -comprimento / 2 - 6.0, altura / 2 - 1.5), COR["vermelho"], "fio +"))
    s.append(Solido(caixa(4.0, 12.0, 3.0, 0.0, -comprimento / 2 - 6.0, altura / 2 - 1.5), COR["preto"], "fio -"))
    s.append(Solido(caixa(10.0, 6.0, 5.0, 8.0, -comprimento / 2 - 3.0, altura / 2 - 2.5), COR["branco"], "balanceador"))
    return Comp(f"LiPo 2S {rotulo}", s, massa, f"LiPo 2S {rotulo} típica ({comprimento:.0f}x{largura:.0f}x{altura:.0f} mm): CONFERIR", {})


def buck_lm2596():
    """Regulador step-down LM2596 (3 A). Referencial: centro, fundo em z = 0,
    comprimento em Y. 43 x 21 x 14 mm típico: CONFERIR."""
    s = [Solido(caixa(21.0, 43.0, 1.6, 0, 0, 0), COR["pcb_azul"], "placa"),
         Solido(caixa(12.0, 12.0, 7.0, 3.0, 2.0, 1.6), COR["preto"], "indutor"),
         Solido(cilindro_base(4.0, 11.0, -5.0, -12.0, 1.6, 24), COR["preto"], "cap entrada"),
         Solido(cilindro_base(4.0, 11.0, -5.0, 14.0, 1.6, 24), COR["preto"], "cap saida"),
         Solido(caixa(4.5, 9.5, 10.0, 6.5, -14.0, 1.6), COR["azul_servo"], "trimpot")]
    return Comp("Step-down LM2596", s, 12.0, "Módulo típico 43 x 21 x 14 mm, CONFERIR", {})


def buck_5a():
    """Step-down de 5 A (XL4005) para o Raspberry Pi. Referencial: centro, fundo em
    z = 0, comprimento em Y. ~54 x 23,5 x 18 mm: CONFERIR.

    A mesma placa é vendida com XL4015, mas o XL4015 pede 8 a 36 V na entrada e a
    LiPo 2S passa a maior parte da rodada abaixo de 8 V. O XL4005 aceita 5 a 32 V
    (queda mínima de 0,6 V): com a LiPo vazia (6,6 V) ainda dá 5,1 V."""
    s = [Solido(caixa(23.5, 54.0, 1.6, 0, 0, 0), COR["pcb_azul"], "placa"),
         Solido(caixa(17.0, 17.0, 8.0, 2.0, 4.0, 1.6), COR["preto"], "indutor"),
         Solido(cilindro_base(5.0, 16.0, -5.5, -17.0, 1.6, 24), COR["preto"], "cap"),
         Solido(cilindro_base(5.0, 16.0, -5.5, 19.0, 1.6, 24), COR["preto"], "cap"),
         Solido(caixa(9.0, 12.0, 9.0, 5.0, -17.0, 1.6), COR["metal"], "dissipador")]
    return Comp("Step-down 5 A (XL4005)", s, 20.0, "Módulo típico ~54 x 23,5 x 18 mm, CONFERIR", {})


# ================================================================ SENSORES
def tcrt5000_modulo():
    """Módulo TCRT5000 do kit (sensor de linha IR com LM393).

    Referencial: origem no centro óptico do sensor, na face de baixo da placa
    (z = 0). A placa se estende para -Y (32 mm) e o sensor desce 7 mm (face de
    leitura em z = -7). Placa 32 x 14 mm típica: CONFERIR.
    """
    s = [Solido(caixa(14.0, 32.0, 1.6, 0, -16.0 + 5.0, 0), COR["pcb_azul"], "placa")]
    sensor = uniao([caixa(5.6, 5.6, 7.0, -2.8, 0, -7.0), caixa(5.6, 5.6, 7.0, 2.8, 0, -7.0)])
    s.append(Solido(sensor, COR["preto"], "TCRT5000"))
    s.append(Solido(caixa(4.0, 5.0, 1.5, 0, -12.0, 1.6), COR["preto"], "LM393"))
    s.append(Solido(caixa(6.5, 6.5, 4.5, 0, -4.0, 1.6), COR["azul_servo"], "trimpot"))
    s += _barra_pinos(4, 2.54, -3.81, -24.0, 1.6)
    return Comp("Módulo TCRT5000", s, 3.0, "Módulo genérico de kit ~32 x 14 mm, CONFERIR",
                {"leitura": (0, 0, -7.0)})


def tcs34725_modulo():
    """Módulo de cor TCS34725 (com LED branco). Sensor virado para -Z.

    Referencial: origem no centro do sensor, face de baixo da placa em z = 0.
    Placa 20,4 x 20,4 mm (padrão Adafruit copiado pelos genéricos): CONFERIR.
    """
    s = [Solido(caixa(20.4, 20.4, 1.6, 0, 0, 0), COR["pcb_roxo"], "placa"),
         Solido(caixa(2.4, 2.0, 0.8, 0, 0, -0.8), COR["preto"], "TCS34725"),
         Solido(caixa(3.0, 3.0, 1.4, 5.0, 0, -1.4), COR["branco"], "LED")]
    s += _barra_pinos(7, 2.54, -7.62, 8.5, 1.6)
    return Comp("Sensor de cor TCS34725", s, 1.5, "Placa padrão Adafruit 20,4 x 20,4 mm, CONFERIR",
                {"leitura": (0, 0, -0.8)})


def qtr8a_clone(passo=7.0, comprimento=64.0, largura=14.0):
    """Barra QTR-8A (clone). Sensores virados para -Z.

    Referencial: centro da barra, face de baixo da placa em z = 0, barra ao longo
    de X. Passo de 7 mm MEDIDO por você em 24/09 (a original Pololu tem 9,525 mm);
    tamanho da placa CONFERIR.
    """
    s = [Solido(caixa(comprimento, largura, 1.6, 0, 0, 0), COR["pcb_preto"], "placa")]
    sens = uniao([caixa(3.6, 2.9, 1.7, (i - 3.5) * passo, -1.5, -1.7) for i in range(8)])
    s.append(Solido(sens, COR["cinza"], "QRE1113"))
    s += _barra_pinos(11, 2.54, -12.7, 5.0, 1.6)
    return Comp("Barra QTR-8A (clone)", s, 3.5, f"Passo {passo} mm medido; placa {comprimento}x{largura} CONFERIR",
                {"leitura": (0, -1.5, -1.7)})


def mpu6050():
    """GY-521 (MPU6050). Referencial: centro, fundo em z = 0. 21 x 15,6 mm."""
    s = [Solido(caixa(21.0, 15.6, 1.6, 0, 0, 0), COR["pcb_azul"], "placa"),
         Solido(caixa(4.0, 4.0, 0.9, 0, 0, 1.6), COR["preto"], "MPU6050")]
    s += _barra_pinos(8, 2.54, -8.89, -6.3, 1.6)
    return Comp("MPU6050 (GY-521)", s, 2.0, "GY-521 típico 21 x 15,6 mm", {})


def hc_sr04():
    """Ultrassom HC-SR04. Transdutores olhando para +Y.

    Referencial: centro da placa, face de trás em y = 0, placa no plano XZ.
    45 x 20 mm, transdutores Ø16 com centros a 26 mm (datasheet comum).
    """
    s = [Solido(caixa(45.0, 1.6, 20.0, 0, -0.8 + 1.6, -10.0), COR["pcb_azul"], "placa")]
    for x in (-13.0, 13.0):
        s.append(Solido(cilindro(8.0, 12.0, (x, 1.6 + 6.0, 0), "y", 32), COR["prata"], "transdutor"))
        s.append(Solido(cilindro(6.2, 0.6, (x, 13.3, 0), "y", 24), COR["cinza"], "tela"))
    s.append(Solido(caixa(10.0, 4.0, 2.5, 0, 3.6, 6.5), COR["prata"], "cristal"))
    pins = uniao([caixa(0.64, 8.0, 0.64, x, -4.0, -8.5) for x in (-3.81, -1.27, 1.27, 3.81)])
    s.append(Solido(pins, COR["ouro"], "pinos"))
    return Comp("Ultrassom HC-SR04", s, 9.0, "Datasheet comum: 45 x 20 x 15 mm, transdutores a 26 mm",
                {"frente": (0, 13.6, 0)})


def vl53l0x():
    """Sensor laser ToF VL53L0X (GY-VL53L0XV2, laser classe 1). Olha para +Y.

    Referencial: sensor no centro, face de trás da placa em y = 0, placa no
    plano XZ. 25 x 12,7 mm (Eletrogate).
    """
    s = [Solido(caixa(25.0, 1.6, 12.7, 0, 0.8, -6.35), COR["pcb_roxo"], "placa"),
         Solido(caixa(4.4, 1.0, 2.4, 0, 1.6 + 0.5, -1.2), COR["preto"], "VL53L0X")]
    return Comp("Laser ToF VL53L0X", s, 1.5, "Eletrogate GY-VL53L0XV2: 25 x 12,7 x 3,5 mm, 1,5 g", {"frente": (0, 2.6, 0)})


def tca9548a():
    """Multiplexador I2C TCA9548A. Referencial: centro, fundo em z = 0. 31 x 21 mm (Usinainfo)."""
    s = [Solido(caixa(21.0, 31.0, 1.6, 0, 0, 0), COR["pcb_azul"], "placa"),
         Solido(caixa(4.5, 7.8, 1.2, 0, 0, 1.6), COR["preto"], "TCA9548A")]
    for x in (-8.89, 8.89):               # pinos para cima (liga com jumper fêmea)
        s += _barra_pinos(12, 2.54, x, -13.97, 1.6, "y")
    return Comp("Multiplexador I2C TCA9548A", s, 3.5, "Usinainfo: 31 x 21 x 3 mm, 3,5 g", {})


def camera_pi():
    """Câmera OV5647 com lente grande-angular de 160° (desenho da Seeed para o
    módulo HBV-RPI1509B-160 V11).

    Referencial: centro da lente na face da frente da placa (y = 0), lente
    olhando +Y, placa no plano XZ. Placa 25 (x) x 24 (z) mm: a lente fica a
    8,5 mm da borda de cima e o conector FPC na borda de baixo, do lado da
    lente. Furos de 2,2 mm em x = ±10,5 e z = +6,5 / −7,0. Altura total 18 mm
    (lente de 14 mm de diâmetro). CONFERIR: cada fabricante põe lente e furos
    num lugar um pouco diferente.
    """
    s = [Solido(caixa(25.0, 1.0, 24.0, 0, -0.5, -3.5), COR["pcb_verde"], "placa"),
         Solido(caixa(13.0, 8.5, 13.0, 0, 4.25, 0.0), COR["preto"], "suporte lente"),
         Solido(cilindro(7.0, 8.5, (0, 12.75, 0), "y", 40), COR["preto"], "lente"),
         Solido(cilindro(5.0, 0.4, (0, 17.2, 0), "y", 32), COR["vidro"], "vidro"),
         Solido(caixa(22.0, 2.7, 5.6, 0, 1.35, -12.7), COR["bege"], "conector FPC")]
    return Comp("Câmera OV5647 160°", s, 6.0,
                "Seeed HBV-RPI1509B-160 V11: 25 x 24 x 18 mm, furos a 21 x 13,5 mm; CONFERIR", {})


# ============================================================ ATUADORES
def servo_sg90(metal=False):
    """Micro servo SG90 (ou MG90S, mesmas cotas).

    Referencial: centro da base do corpo em (0, 0, 0), corpo 22,2 (X) x 11,8 (Y)
    x 22,7 (Z). Orelhas 32,2 mm no total, com a face de cima em z = 18,2. Eixo
    de saída em (5,9 mm da ponta) -> x = +5,2, topo do eixo em z = 30.
    Cotas: datasheet TowerPro SG90.
    """
    cor = COR["preto"] if metal else COR["azul_servo"]
    corpo = caixa(22.2, 11.8, 22.7, 0, 0, 0)
    orelhas = caixa(32.2, 11.8, 2.5, 0, 0, 15.7)
    furos = [cilindro_base(1.0, 4, x, 0, 15.0, 12) for x in (-13.9, 13.9)]
    corpo = menos(uniao([corpo, orelhas]), furos)
    ressalto = cilindro_base(5.9, 4.0, 5.2, 0, 22.7, 32)
    eixo = cilindro_base(2.4, 3.3, 5.2, 0, 26.7, 16)
    s = [Solido(corpo, cor, "corpo"), Solido(ressalto, cor, "ressalto"), Solido(eixo, COR["branco"], "eixo")]
    nome = "Servo MG90S (engrenagem metálica)" if metal else "Micro servo SG90"
    return Comp(nome, s, 13.4 if metal else 9.0,
                "Datasheet TowerPro SG90/MG90S: 22,2 x 11,8 x 22,7 mm, orelhas 32,2 mm",
                {"eixo": (5.2, 0, 30.0)})


# ============================================================ INTERFACE
def chave_gangorra():
    """Chave liga/desliga tipo gangorra KCD11 (furo 13 x 8,5 mm no painel).

    Referencial: centro do furo no painel, face de cima do painel em z = 0.
    """
    s = [Solido(caixa(15.0, 10.5, 2.0, 0, 0, 0), COR["preto"], "moldura"),
         Solido(caixa(12.5, 8.0, 12.0, 0, 0, -12.0), COR["preto"], "corpo"),
         Solido(caixa(10.0, 6.5, 3.0, 0, 1.2, 2.0), COR["vermelho"], "tecla")]
    return Comp("Chave liga/desliga (KCD11)", s, 2.0, "KCD11 típica: furo 13 x 8,5 mm", {})


def botao_16mm(cor="verde"):
    """Botão de pulso de painel 16 mm (o botão de INICIAR, bem visível).

    Referencial: centro do furo, face de cima do painel em z = 0. Furo Ø16.
    """
    s = [Solido(cilindro_base(9.5, 1.8, 0, 0, 0, 40), COR["metal"], "anel"),
         Solido(cilindro_base(6.0, 4.0, 0, 0, 1.8, 40), COR[cor], "botao"),
         Solido(cilindro_base(7.9, 16.0, 0, 0, -16.0, 40), COR["metal_escuro"], "corpo"),
         Solido(cilindro_base(10.0, 3.0, 0, 0, -6.0, 6), COR["metal"], "porca")]
    return Comp("Botão de pulso 16 mm", s, 8.0, "Botão de painel 16 mm (furo Ø16)", {})


def buzzer_12mm():
    """Buzzer ativo 12 mm. Referencial: centro da base, z = 0 na base."""
    b = cilindro_base(6.0, 9.5, 0, 0, 0, 32) - cilindro_base(1.0, 3, 0, 0, 7.0, 12)
    return Comp("Buzzer ativo 12 mm", [Solido(b, COR["preto"], "buzzer")], 2.0, "Buzzer ativo 12 x 9,5 mm", {})


def microchave():
    """Microchave com alavanca (detecta bola na garra). Referencial: centro, fundo em z = 0."""
    s = [Solido(caixa(12.8, 5.8, 6.5, 0, 0, 0), COR["preto"], "corpo"),
         Solido(caixa(13.0, 4.0, 0.4, 2.0, 0, 7.5), COR["metal"], "alavanca")]
    return Comp("Microchave com alavanca", s, 1.0, "Microchave KW11 típica 12,8 x 5,8 x 6,5 mm", {})


def placa_ilhada(sx=50.0, sy=70.0):
    """Placa ilhada (perfurada). Referencial: centro, fundo em z = 0."""
    p = caixa(sx, sy, 1.6, 0, 0, 0)
    return Comp(f"Placa ilhada {sx/10:.0f}x{sy/10:.0f} cm", [Solido(p, COR["fenolite"], "placa")], 12.0,
                "Placa ilhada padrão (passo 2,54 mm)", {})


def mini_protoboard():
    """Mini protoboard 170 furos (distribuição de 5 V e GND no robô 1).
    Referencial: centro, fundo em z = 0. 47 x 35 x 8,5 mm."""
    return Comp("Mini protoboard 170 furos", [Solido(caixa(35.0, 47.0, 8.5, 0, 0, 0), COR["branco"], "protoboard")],
                10.0, "Mini protoboard 170 furos 47 x 35 x 8,5 mm", {})


def fita_cobre(sx, sy, sz):
    """Pedaço de fita de cobre (contatos que medem a condutividade da vítima).
    Referencial: centro do pedaço."""
    return Comp("Fita de cobre", [Solido(caixa_c(sx, sy, sz), COR["cobre"], "cobre")], 0.2,
                "Fita de cobre adesiva 5-10 mm", {})


# ============================================================ VÍTIMAS
def vitima(tipo="viva", d=50.0):
    """Vítima da OBR: esfera de 4-5 cm, até 80 g. Viva = prata condutora;
    morta = preta isolante (manual 2026 v1.1, p. 42)."""
    cor = COR["prata"] if tipo == "viva" else COR["preto"]
    return Comp(f"Vítima {tipo}", [Solido(esfera(d / 2, (0, 0, d / 2), 40), cor, "vitima")], 80.0,
                "Manual OBR 2026 v1.1 p. 42", {})
