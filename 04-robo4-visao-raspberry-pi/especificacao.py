"""Especificação do Robô 4 (fonte única). Reaproveita a do Robô 3 e muda só o
que é diferente: Raspberry Pi 5, câmera, segundo step-down (5 A), LiPo maior e
a alimentação do ESP32-S3 (pelo cabo USB do Pi).

Os arquivos eletrica/*.svg, eletrica/PINOS.md, LISTA_DE_MATERIAIS.md,
lista_de_materiais.csv e CALCULOS.md são GERADOS por 05-comum/gerar_documentos.py.
"""
import copy
import importlib.util
import os

_caminho_r3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-robo3-avancado-esp32s3",
                           "especificacao.py")
_sp = importlib.util.spec_from_file_location("especificacao_r3", _caminho_r3)
R3 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(R3)

NOME = "Robô 4 - Visão"
PASTA = "04-robo4-visao-raspberry-pi"
PLACA = R3.PLACA
COR_PLACA = R3.COR_PLACA

TITULO_ESQUEMA = "Robô 4 - Visão: ligações do ESP32-S3 (o mesmo do Robô 3)"
SUBTITULO_ESQUEMA = ("O ESP32-S3 cuida de motores, servos e sensores; o Raspberry Pi 5 conversa com ele pelo cabo USB "
                     "(ver arquitetura.svg).")

PERIFERICOS = copy.deepcopy(R3.PERIFERICOS)
PINOS_ALIMENTACAO_USADOS = ["3V3", "GND"]          # o 5V do S3 vem pelo USB do Pi
REDES_USADAS = R3.REDES_USADAS
DESCRICAO_REDES = dict(R3.DESCRICAO_REDES)
DESCRICAO_REDES["5V"] = "step-down 1 (HC-SR04). O S3 é alimentado pelo USB do Pi"
NOTAS_ESQUEMA = [
    "NÃO ligue o step-down no pino 5V do ESP32-S3: ele já recebe 5 V pelo cabo USB do Pi. Duas fontes juntas brigam.",
    "O cabo USB (Pi -> conector 'UART' do S3) leva energia, os comandos e serve para gravar o ESP32 pelo próprio Pi.",
] + R3.NOTAS_ESQUEMA[:5] + [R3.NOTA_BUZZER]

ALIMENTACAO_NOS = [
    dict(id="bat", titulo="LiPo 2S 2200 mAh", cor="#7b2cbf",
         linhas=["7,4 V nominal · 8,4 V cheia", "6,6 V vazia", "Pi gasta ~5-7 W: bateria maior"]),
    dict(id="chave", titulo="Chave liga/desliga", cor="#7b2cbf", linhas=["no fio + da bateria"]),
    dict(id="tbs", titulo="2x TB6612FNG (VM)", cor="#7b2cbf", linhas=["uma por lado", "PWM máx. ~71 % (N20 de 6 V)"]),
    dict(id="motores", titulo="4 motores N20 300 rpm", cor="#e8590c", linhas=["2 em paralelo por driver"]),
    dict(id="buck1", titulo="Step-down 1: 5 V 3 A", cor="#c2255c", linhas=["servos e HC-SR04"]),
    dict(id="servos", titulo="2 servos da garra", cor="#c2255c", linhas=["pico ~1,4 A juntos"]),
    dict(id="us", titulo="HC-SR04", cor="#c2255c", linhas=["15 mA"]),
    dict(id="buck2", titulo="Step-down 2: 5 V 5 A (XL4005)", cor="#9c36b5",
         linhas=["só o Raspberry Pi", "entrada 5-32 V: aguenta a LiPo vazia", "ajuste 5,1 V; cabo curto e grosso"]),
    dict(id="pi", titulo="Raspberry Pi 5 (USB-C)", cor="#9c36b5",
         linhas=["~3 W parado, ~7 W com visão", "usb_max_current_enable=1"]),
    dict(id="s3", titulo="ESP32-S3 (pelo USB do Pi)", cor="#9c36b5", linhas=["~100 mA + sensores"]),
    dict(id="s33", titulo="Sensores no 3,3 V", cor="#f08c00", linhas=["QTR-8A, 3 TCS34725, 2 VL53L0X", "MPU6050, TCA9548A"]),
]
ALIMENTACAO_ARESTAS = [
    ("bat", "chave", "BAT", "#7b2cbf"),
    ("chave", "tbs", "7,4 V", "#7b2cbf"),
    ("chave", "buck1", "7,4 V", "#7b2cbf"),
    ("chave", "buck2", "7,4 V", "#7b2cbf"),
    ("tbs", "motores", "PWM", "#e8590c"),
    ("buck1", "servos", "5 V", "#c2255c"),
    ("buck1", "us", "5 V", "#c2255c"),
    ("buck2", "pi", "5 V", "#9c36b5"),
    ("pi", "s3", "USB", "#9c36b5"),
    ("s3", "s33", "3,3 V", "#f08c00"),
]

ARQUITETURA_NOS = [
    dict(id="cam", titulo="Câmera OV5647 160°", cor="#1c7ed6",
         linhas=["no canto esquerdo, 40° para baixo", "fora do caminho da garra"]),
    dict(id="pi", titulo="Raspberry Pi 5", cor="#9c36b5",
         linhas=["Python + OpenCV", "linha, verde, vermelho, prata", "vítimas, triângulos, saída", "decide o que fazer"]),
    dict(id="s3", titulo="ESP32-S3", cor="#2b8a3e",
         linhas=["tempo real (laço de 1-2 ms)", "PWM, giro, servos, sensores", "para tudo se o Pi calar 300 ms"]),
    dict(id="mot", titulo="4 motores (2 TB6612)", cor="#e8590c", linhas=["velocidade de cada lado"]),
    dict(id="garra", titulo="Garra (2 servos)", cor="#c2255c", linhas=["braço e pinça", "microchave + cobre"]),
    dict(id="sens", titulo="Sensores", cor="#f08c00",
         linhas=["QTR-8A · 3 TCS34725 · 2 VL53L0X", "MPU6050 · HC-SR04", "botão INICIAR"]),
]
ARQUITETURA_ARESTAS = [
    ("cam", "pi", "CSI (cabo flat)", "#1c7ed6"),
    ("pi", "s3", "USB serial", "#9c36b5"),
    ("s3", "mot", "PWM", "#e8590c"),
    ("s3", "garra", "PWM", "#c2255c"),
    ("s3", "sens", "I2C / ADC", "#f08c00"),
]

PLACA_ILHADA = copy.deepcopy(R3.PLACA_ILHADA)
PLACA_ILHADA["titulo"] = "Robô 4: placa ilhada 5 x 7 cm (a mesma do Robô 3)"
PLACA_ILHADA["notas"] = ["O borne de 5 V fica sem uso: no Robô 4 o ESP32-S3 recebe 5 V pelo USB do Pi."] + \
    PLACA_ILHADA["notas"][:4]

MATERIAIS = [m for m in R3.MATERIAIS if not m[1].startswith("LiPo 2S")] + [
    ("Visão", "Raspberry Pi 5 (2 GB ou 4 GB)", 1, "comprar", 915.0,
     "RoboCore set/2026: 2 GB R$ 914,90, 4 GB R$ 1.574,90 (esgotados); ou um Pi 4 4 GB da escola"),
    ("Visão", "Cooler ativo oficial do Pi 5", 1, "comprar", 49.9, "RoboCore R$ 49,90; sem ele o Pi 5 reduz o clock"),
    ("Visão", "Cartão microSD 32 GB A1/A2", 1, "comprar", 40.0, ""),
    ("Visão", "Câmera OV5647 grande-angular 160°", 1, "comprar", 90.0,
     "a Rev 1.3 comum (R$ 49,90) tem lente de ~54°: estreita demais"),
    ("Visão", "Cabo flat de câmera para Pi 5 (22 -> 15 vias, 200 mm)", 1, "comprar", 15.0, "o Pi 5 usa o conector estreito"),
    ("Energia", "LiPo 2S 2200 mAh (25C ou mais)", 1, "comprar", 120.0, "a de vocês serve para testar, mas dura pouco com o Pi"),
    ("Energia", "Step-down 5 A com XL4005 (para o Pi)", 1, "comprar", 30.0,
     "entrada de 5 a 32 V; NÃO o XL4015 (pede 8 V ou mais, e a LiPo 2S fica abaixo disso)"),
    ("Energia", "Cabo USB-C macho com fios soltos (pigtail)", 1, "comprar", 15.0, "step-down -> USB-C do Pi"),
    ("Fiação", "Cabo USB-A -> USB-C curto (20 cm)", 1, "comprar", 15.0, "Pi -> ESP32-S3"),
    ("Fixação", "Espaçadores M2,5 x 6 mm + parafusos", 4, "comprar", 4.0, "Pi no andar"),
]
ORCAMENTO_LIMITE = None

CALC = copy.deepcopy(R3.CALC)
CALC["bateria"] = dict(nome="LiPo 2S 2200 mAh", v_cheia=8.4, v_nom=7.4, v_vazia=6.6, mah=2200.0)
CALC["carga_5v_ma"] = [("HC-SR04", 15), ("2 servos parados", 20), ("buzzer (quando apita)", 30)]
CALC["pico_5v_ma"] = [("2 servos movendo juntos", 1400)]
CALC["pi"] = dict(nome="Raspberry Pi 5 + câmera + ESP32-S3 (USB)", w_parado=3.0, w_visao=7.0, w_s3=1.5,
                  fonte="Tom's Hardware / CNX Software: Pi 5 ~2,7 W parado e ~7 W sob carga")
