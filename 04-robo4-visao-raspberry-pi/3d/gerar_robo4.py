"""Robô 4 - Visão (Raspberry Pi 5 + câmera grande-angular + base do robô 3).

É o robô 3 inteiro (mesmo chassi, mesma garra, mesmos sensores) com:
  - um andar em cima para o Raspberry Pi 5 (visão computacional em Python);
  - câmera OV5647 grande-angular (160°) no canto dianteiro esquerdo;
  - um segundo step-down (XL4005, 5 A, aceita a LiPo 2S até vazia) só para o Pi;
  - LiPo 2S maior (2200 mAh), porque o Pi gasta ~5-7 W.
O ESP32-S3 continua cuidando de motores, servos e sensores; o Pi decide e
manda comandos pelo cabo USB (o mesmo que grava o ESP32).

Por que a câmera fica no canto e não no meio: a garra gira em torno de um eixo
na frente do tampo, e a barra do braço em U varre o meio da frente do robô.
Qualquer câmera entre os dois braços (x = -42..42 mm) fica no caminho em algum
ângulo. Por fora do braço esquerdo (x < -47,5 mm) a garra nunca chega. Com a
lente de 160° a câmera vê a linha e a sala inteira mesmo estando fora do centro
(o programa só precisa saber onde fica o "meio" na imagem).

    python gerar_robo4.py            tudo
    python gerar_robo4.py --rapido   só STL, GLB e conferências
"""
from __future__ import annotations

import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "05-comum"))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "03-robo3-avancado-esp32s3", "3d"))

import gerar_robo3 as R3                   # noqa: E402
from cad import componentes as C          # noqa: E402
from cad import pecas_comuns as P         # noqa: E402
from cad.geo import (caixa, cilindro, cilindro_base, extrudar_perfil, matriz, menos,  # noqa: E402
                     placa_arred, uniao)

COR_R4 = "#eda100"          # âmbar (PLA)

LIPO_R4 = dict(comprimento=105.0, largura=34.0, altura=18.0, massa=120.0, rotulo="2200 mAh")
MPU_POS_R4 = (-37.0, 30.0)
BUCK_PI_POS = (38.0, -41.0)

# andar do Raspberry Pi (em cima da placa ilhada)
ALT_COLUNA_PI = 35.0
Z_PI_BASE = R3.Z_TAMPO_TOPO + ALT_COLUNA_PI
E_PI = 3.0
PI_ANDAR = dict(largura=96.0, y0=-92.0, y1=-6.0)   # termina antes dos pés da alça
PI_CENTRO = (0.0, -49.0)
POS_BOTAO_R4 = (-38.0, -82.0)     # botão e chave no andar de cima: o juiz vê de longe
POS_CHAVE_R4 = (38.0, -82.0)
ALT_ESPACADOR_PI = 6.0       # espaçadores M2,5 x 6 mm (latão ou nylon)
PI_TX, PI_TY = PI_CENTRO[0] - 28.0, PI_CENTRO[1] + 42.5    # Pi girado -90°: portas USB/Ethernet para trás

# câmera no canto dianteiro esquerdo, por fora do braço da garra
CAM_POS = (-60.0, 74.0, 92.0)    # centro da lente (mais para a frente, a lente de 18 mm passa do raio de giro de 115 mm)
CAM_INCL = 40.0                  # graus para baixo


def furos_pi_robo():
    """Furos do Pi (desenho oficial 58 x 49) no referencial do robô (Pi girado -90°)."""
    return [(y + PI_TX, -x + PI_TY) for x, y in ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5))]


def andar_pi():
    """R4-15. Placa do andar do Raspberry Pi, apoiada em 4 colunas de 35 mm."""
    a = PI_ANDAR
    placa = placa_arred(a["largura"], a["y1"] - a["y0"], E_PI, 8.0, 0, (a["y0"] + a["y1"]) / 2, Z_PI_BASE)
    partes, furos = [placa], []
    for x, y in furos_pi_robo():
        partes.append(cilindro_base(3.0, 2.0, x, y, Z_PI_BASE + E_PI - 0.5, 20))
        furos.append(cilindro_base(1.35, 10, x, y, Z_PI_BASE - 1, 16))           # M2,5 passante
    for x, y in R3.FUROS_COLUNAS_PI:
        furos.append(cilindro_base(P.FURO_M3_PASSANTE / 2, 10, x, y, Z_PI_BASE - 1, 20))
    furos.append(caixa(40.0, 12.0, 10, 0, -84.0, Z_PI_BASE - 1))                  # cabos USB para o ESP32
    furos += P.painel_furos_botao_chave(POS_BOTAO_R4, POS_CHAVE_R4, z0=Z_PI_BASE - 1)
    furos.append(caixa(14.0, 30.0, 10, -34.0, -37.0, Z_PI_BASE - 1))              # cabo da câmera e da alimentação
    # grelha de ventilação embaixo do cooler do Pi
    for i in range(-3, 4):
        furos.append(caixa(3.0, 30.0, 10, i * 7.0, PI_CENTRO[1], Z_PI_BASE - 1))
    return menos(uniao(partes), furos)


def colunas_pi():
    """R4-16 (4x). Colunas do andar do Pi."""
    return [P.coluna(ALT_COLUNA_PI, 9.0, P.FURO_M3_ROSCA, x, y, R3.Z_TAMPO_TOPO) for x, y in R3.FUROS_COLUNAS_PI]


def suporte_camera():
    """R4-17. Cunha da câmera no canto do tampo, por fora do braço esquerdo da garra.

    A face da frente da cunha é o plano inclinado (40° para baixo) onde a
    câmera parafusa; um bolso deixa passar o conector do cabo flat. A cunha
    apoia na faixa do tampo em x = -57..-48,5 (o resto fica em balanço) e
    prende com 1 parafuso M3 vindo de baixo + cola. Imprime deitada de lado
    (perfil na mesa), sem suporte."""
    cx, cy, cz = CAM_POS
    Mc = matriz(cx, cy, cz, rx=-CAM_INCL)

    def p(y_loc, z_loc):
        v = Mc @ np.array([0.0, y_loc, z_loc, 1.0])
        return (float(v[1]), float(v[2]))

    topo, base = p(-1.2, 12.0), p(-1.2, -15.5)          # face da frente (0,2 mm atrás da placa, desce além dela)
    y_tras = base[0] - 16.0
    z0 = R3.Z_TAMPO_TOPO
    perfil = [(y_tras, z0), (base[0], z0), base, topo, (y_tras, topo[1])]
    cunha = extrudar_perfil(perfil, 25.0, "yz", cx - 12.5)
    bolso = caixa(24.0, 8.0, 14.0, 0, -3.0, -22.0).transform(Mc[:3, :])       # conector FPC (z -14..-9,5) + cabo
    # furos da câmera (M2): x = ±10,5 e z = +6,5 / −7,0 em relação à lente (datasheet da Seeed; CONFERIR)
    furos_cam = uniao([cilindro(1.0, 10.0, (dx, -3.0, dz), "y", 12) for dx in (-10.5, 10.5) for dz in (6.5, -7.0)])
    furos_cam = furos_cam.transform(Mc[:3, :])
    furos = [cilindro_base(P.FURO_M3_ROSCA / 2, 14, x, y, z0 - 1, 16) for x, y in R3.FUROS_CAMERA]
    return menos(cunha, [bolso, furos_cam] + furos)


def montar(pose="carregar", com_vitima=False):
    m = R3.montar(pose, com_vitima, nome="Robô 4 - Visão (Raspberry Pi 5)", cor=COR_R4, prefixo="R4",
                  com_pi=True, lipo=LIPO_R4)
    # troca a posição do MPU (a LiPo de 2200 mAh é mais comprida)
    for it in m.itens:
        if it.nome == "MPU6050":
            dx, dy = MPU_POS_R4[0] - R3.MPU_POS[0], MPU_POS_R4[1] - R3.MPU_POS[1]
            it.comp = it.comp.transformado(matriz(dx, dy, 0))
    m.descrever_etapa(10, "Colunas e andar do Raspberry Pi 5 (com cooler ativo)")
    m.descrever_etapa(11, "Câmera na cunha do canto (por fora do braço da garra)")
    m.add("Step-down 5 A (Raspberry Pi)", C.buck_5a(), "comprada", 5, (20, 0, 30),
          matriz(*BUCK_PI_POS, R3.Z_BASE_TOPO + 3.0))
    for k, c in enumerate(colunas_pi()):
        m.add_impressa("R4-16", f"Coluna do Pi {k + 1}", c, 10, (0, 0, 120), (0, 0, 0), "Em pé. Ou espaçador M3 x 35.")
    m.add_impressa("R4-15", "Andar do Raspberry Pi", andar_pi(), 10, (0, 0, 140), (0, 0, 0), "Face de baixo na mesa.")
    m.add("Raspberry Pi 5 + cooler ativo", C.raspberry_pi(5, True), "comprada", 10, (0, 0, 165),
          matriz(PI_TX, PI_TY, Z_PI_BASE + E_PI + ALT_ESPACADOR_PI, rz=-90))
    m.add("Botão INICIAR 16 mm", C.botao_16mm("verde"), "comprada", 10, (0, 0, 165),
          matriz(*POS_BOTAO_R4, Z_PI_BASE + E_PI))
    m.add("Chave liga/desliga", C.chave_gangorra(), "comprada", 10, (0, 0, 165), matriz(*POS_CHAVE_R4, Z_PI_BASE + E_PI))
    m.add_impressa("R4-17", "Suporte da câmera", suporte_camera(), 11, (-30, 30, 60), (0, 90, 0),
                   "Deitada de lado (perfil da cunha na mesa), sem suporte.")
    cx, cy, cz = CAM_POS
    m.add("Câmera OV5647 160°", C.camera_pi(), "comprada", 11, (-30, 40, 60), matriz(cx, cy, cz, rx=-CAM_INCL))
    return m


def conferir_camera():
    """A câmera não pode estar no caminho da garra em nenhuma posição."""
    for pose in ("carregar", "pegar", "soltar"):
        mm = montar(pose)
        cam = [i for i in mm.itens if i.nome.startswith("Câmera") or i.nome == "Suporte da câmera"]
        gar = [i for i in mm.itens if i.grupo == "garra"]
        bateu = [(a.nome, b.nome, round((a.man ^ b.man).volume(), 1)) for a in cam for b in gar
                 if (a.man ^ b.man).volume() > 0.5]
        print(f"   câmera x garra em '{pose}': {'livre' if not bateu else bateu}")


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    from cad.conferir import conferir_e_exportar  # noqa: E402
    m = montar("carregar")
    conferir_e_exportar(m, AQUI, "robo4", rapido=rapido, filtro_interf=R3.filtro_interf,
                        extra_imagens=[R3.imagens_garra(montar, "robo4")], excluir_vao=("Roda", "Bloco"))
    R3.conferir_garra(montar)
    conferir_camera()
