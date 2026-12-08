"""Esquema do protótipo do Robô 5 em 2 protoboards de 400 furos.

Gera, a partir de UMA lista de ligações (LIGACOES, mais abaixo):
  esquema_protoboard.svg   as 2 protoboards vistas de cima, com módulos, resistores e fios
  LIGACOES.md              a mesma lista em tabela, na ordem de montagem, com as conferências

Rodar na pasta do Robô 5 ou nesta:  python prototipo-protoboard/gerar_esquema_protoboard.py
Só usa a biblioteca padrão do Python.

Referencial (o mesmo do CAD, ver furo_pb() em 3d/gerar_robo5.py): robô visto de cima, frente para
cima. Protoboard A na frente, B atrás. Colunas 1 a 30 da esquerda para a direita. Linhas a-e na
metade da frente (a = a mais perto da frente) e f-j na de trás. Em cada borda comprida há 2 trilhas:
a de fora é a + (linha vermelha) e a de dentro a - (linha azul).
Furo: "A-j9". Trilha: "A-tras+" (trilha + de trás da A), com a coluna onde o fio entra: "A-tras+@9".
"""
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
PASSO = 2.54
PB_X, PB_Y = 82.5, 54.5           # protoboard de 400 furos (CONFERIR a sua)
DIST_PB = 56.9                    # centro a centro das 2 protoboards no andar R5-11
LINHAS = "abcdefghij"

# ------------------------------------------------------------------------------------------------
# Módulos espetados (pinos: nome -> (placa, coluna, linha))
# ESP32-S3-DevKitC-1 na A, colunas 9 a 30, antena na coluna 9 e USB para a direita.
# J3 na linha b (sobra a linha a na frente), J1 na linha i (sobra a j atrás). Pino n -> coluna 8 + n.
J1 = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10",
      "11", "12", "13", "14", "5V", "GND"]
J3 = ["GND", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48",
      "47", "21", "20", "19", "GND", "GND"]
# MPU6050 (GY-521) na B, colunas 1 a 8, barra de pinos na linha f e a placa para a FRENTE
MPU = ["VCC", "GND", "SCL", "SDA", "XDA", "XCL", "AD0", "INT"]
# TB6612FNG na B, colunas 23 a 30: fileira de controle na linha c, fileira de potência na linha h
TB_CTRL = ["PWMA", "AIN2", "AIN1", "STBY", "BIN1", "BIN2", "PWMB", "GND"]
TB_POT = ["VM", "VCC", "GND", "AO1", "AO2", "BO2", "BO1", "GND"]

MOD_ETAPA = {"ESP32-S3-DevKitC-1": 2, "MPU6050": 3, "TB6612FNG": 7}
MODULOS = [
    # nome, placa, (col0, col1), (linha da frente, linha de trás) que o corpo cobre, cor, pinos
    ("ESP32-S3-DevKitC-1", "A", (8.4, 32.6), ("b", "i"), "#1c1c1c",
     [("A", 8 + n, "i", "GPIO" + p if p.isdigit() else p) for n, p in enumerate(J1, 1)] +
     [("A", 8 + n, "b", "GPIO" + p if p.isdigit() else p) for n, p in enumerate(J3, 1)]),
    ("MPU6050", "B", (0.4, 8.6), ("b", "f"), "#1d5fa6",
     [("B", n, "f", p) for n, p in enumerate(MPU, 1)]),
    ("TB6612FNG", "B", (22.5, 30.5), ("c", "h"), "#b3261e",
     [("B", 22 + n, "c", p) for n, p in enumerate(TB_CTRL, 1)] +
     [("B", 22 + n, "h", p) for n, p in enumerate(TB_POT, 1)]),
]

# Resistores: (nome, valor, furo 1, furo 2, etapa)
RESISTORES = [
    ("R1", "1 kΩ", "B-b10", "B-b14", 5),
    ("R2", "2,2 kΩ", "B-c14", "B-frente-@14", 5),
    ("R3", "1 kΩ", "B-b16", "B-b20", 5),
    ("R4", "2,2 kΩ", "B-c20", "B-frente-@20", 5),
    ("R5", "47 kΩ", "B-j23", "B-j19", 7),
    ("R6", "10 kΩ", "B-h19", "B-tras-@19", 7),
]

# Cores dos fios (use as que tiver, mas não troque o vermelho, o laranja e o preto)
COR = {
    "3v3": "#d62828", "5v": "#f77f00", "gnd": "#1c1c1c", "bat": "#7b2cbf", "bat2": "#9c6644", "motor": "#8d99ae",
    "linha": "#2a9d8f", "i2c0": "#3a86ff", "i2c1": "#00b4d8", "ponte": "#e9c46a", "us": "#8ac926",
    "botao": "#06d6a0", "div": "#b5838d",
}
NOME_COR = {
    "3v3": "vermelho (3,3 V)", "5v": "laranja (5 V)", "gnd": "preto (GND)", "bat": "roxo (bateria 3S)", "bat2": "marrom (bateria 2S)",
    "motor": "cinza (motor)", "linha": "verde (TCRT)", "i2c0": "azul (I2C do MPU e TCS esq.)",
    "i2c1": "azul-claro (I2C do TCS dir.)", "ponte": "amarelo (ponte H)", "us": "verde-limão (ultrassom)",
    "botao": "verde-água (botão)", "div": "rosa (divisor da bateria)",
}

# Peças fora da protoboard, desenhadas em volta: nome -> (x, y) em mm no referencial do desenho
# (origem no centro da protoboard A; y para cima = frente do robô)
# chave = começo do nome usado nas ligações; valor = (texto da caixa, (x, y))
FORA = {
    "TCRT": ("5x TCRT5000 (bloco, embaixo)", (-34, 54)),
    "HC-SR04 frente": ("HC-SR04 frente", (40, 54)),
    "TCS esquerdo": ("TCS34725 esquerdo", (-100, 22)),
    "TCS direito": ("TCS34725 direito", (100, 40)),
    "HC-SR04 lado direito": ("HC-SR04 lado direito", (100, 12)),
    "Regulador 5 V": ("Regulador 5 V (step-down)", (-100, -40)),
    "Motor esquerdo": ("Motor N20 esquerdo", (100, -60)),
    "Motor direito": ("Motor N20 direito", (100, -78)),
    "Botão INICIAR": ("Botão INICIAR", (100, -104)),
    "Bateria 2S": ("Bateria 2S (eletrônica)", (-100, -100)),
    "Chave DPDT": ("Chave DPDT (2 polos)", (-30, -112)),
    "Bateria 3S": ("Bateria 3S (motores)", (40, -128)),
}

# ------------------------------------------------------------------------------------------------
# LIGAÇÕES, na ordem de montagem: (etapa, de, para, cor, tipo de fio, observação)
#   tipo: "MM" jumper macho-macho na protoboard, "MF" jumper macho-fêmea (sensor), "solda" fio
#   soldado na peça com ponta macho, "fora" ligação que não passa pela protoboard
ETAPAS = {
    1: ("Alimentação e GND (sem nenhum módulo espetado)",
        "Ligue a chave: entre B-frente+ e B-frente- o multímetro marca 5,0 V (4,9 a 5,1). Desligue antes de seguir."),
    2: ("ESP32-S3 e trilhas de 3,3 V",
        "Sem o USB, ligue a chave: o LED vermelho do ESP32 acende; A-tras+, A-frente+ e B-tras+ marcam 3,3 V e "
        "B-frente+ marca 5,0 V. Desligue a chave, ligue o USB e grave o programa (codigo/LEIA-ME.md). "
        "USB e chave ligados ao mesmo tempo: nunca."),
    3: ("MPU6050 e os 2 TCS34725 (I2C)",
        "Chave desligada, só o USB. A serial (115200) mostra `Robo 5 | MPU6050 ok | TCS esq ok | TCS dir ok`. "
        "Na linha que se repete, `incl` fica positiva quando você levanta a frente do robô e `rumo` muda quando você "
        "gira o robô na mão. Se `incl` ficar negativa, o MPU está virado."),
    4: ("5 sensores de linha TCRT5000",
        "Só o USB. Robô em cima de papel branco: `pretos 0`. Passe uma fita isolante preta embaixo de um TCRT por vez: "
        "`pretos` vira 1 e o `erro` vai de negativo (esquerda) a positivo (direita). Os limites ainda são os de "
        "fábrica; a calibração de verdade é no primeiro teste."),
    5: ("2 ultrassons HC-SR04 e os divisores do ECHO",
        "Antes de ligar, com o multímetro em ohms: de B-a10 e de B-a16 até a trilha - da frente de B, ~3,2 kΩ "
        "(1k + 2k2); de B-a14 e de B-a20, ~2,2 kΩ. Depois, só o USB: `frente` e `lado` mudam quando você põe a mão "
        "na frente de cada ultrassom."),
    6: ("Botão INICIAR",
        "Só o USB: aperte o botão e a linha da serial muda de `[espera]` para `[segue]` (sem motores, a calibração "
        "dá RUIM: normal). Aperte de novo: `PARADO pelo botao`."),
    7: ("Ponte H, motores, bateria 3S e divisor da bateria",
        "Tire o USB e deixe as rodas no ar. Ligue a chave e aperte INICIAR: as 2 rodas giram para a frente. Roda "
        "ao contrário: inverta os 2 fios daquele motor. Não deixe motor travado mais de 2 s (a corrente passa "
        "pelos contatos da protoboard)."),
}

L = []


def lig(etapa, de, para, cor, tipo, obs=""):
    L.append((etapa, de, para, cor, tipo, obs))


# 1. Alimentação: 2S -> chave -> regulador -> trilhas de 5 V e GND
lig(1, "Bateria 2S (eletrônica) +", "Chave DPDT (polo 2, entrada)", "bat2", "fora", "fio do suporte, soldado")
lig(1, "Chave DPDT (polo 2, saída)", "Regulador 5 V IN+", "bat2", "fora", "AJUSTE O REGULADOR EM 5,0 V ANTES (tutorial, passo 2)")
lig(1, "Bateria 2S (eletrônica) -", "Regulador 5 V IN-", "gnd", "fora")
lig(1, "Regulador 5 V OUT+", "B-frente+@3", "5v", "solda", "fio soldado no regulador com ponta macho")
lig(1, "Regulador 5 V OUT-", "B-frente-@2", "gnd", "solda")
lig(1, "B-frente-@8", "A-tras-@8", "gnd", "MM", "liga o GND das 2 protoboards")
lig(1, "A-tras-@2", "A-frente-@2", "gnd", "MM", "pela ponta esquerda da A (colunas 1 a 8 vazias)")
lig(1, "A-tras-@10", "B-tras-@10", "gnd", "MM", "fio de 10 cm deitado em cima da B")
# 2. ESP32 e 3,3 V
lig(2, "A-j9", "A-tras+@9", "3v3", "MM", "pino 3V3 do ESP32 (J1-1)")
lig(2, "A-tras+@4", "A-frente+@4", "3v3", "MM", "pela ponta esquerda da A")
lig(2, "A-tras+@8", "B-tras+@9", "3v3", "MM", "fio de 10 cm deitado em cima da B (coluna 9 está livre)")
lig(2, "A-j30", "A-tras-@29", "gnd", "MM", "pino GND do ESP32 (J1-22)")
lig(2, "A-a9", "A-frente-@9", "gnd", "MM", "pino GND do ESP32 (J3-1)")
lig(2, "A-j29", "B-frente+@28", "5v", "MM", "pino 5V do ESP32 (J1-21): é por aqui que o regulador alimenta o ESP32")
# 3. I2C
lig(3, "B-j1", "B-tras+@1", "3v3", "MM", "VCC do MPU6050 no 3,3 V")
lig(3, "B-j2", "B-tras-@2", "gnd", "MM", "GND do MPU6050")
lig(3, "A-j17", "B-h3", "i2c0", "MM", "GPIO16 (SCL do I2C0) -> SCL do MPU")
lig(3, "A-j16", "B-h4", "i2c0", "MM", "GPIO15 (SDA do I2C0) -> SDA do MPU")
lig(3, "TCS esquerdo VIN", "A-frente+@11", "3v3", "MF")
lig(3, "TCS esquerdo GND", "A-frente-@11", "gnd", "MF")
lig(3, "TCS esquerdo SCL", "B-i3", "i2c0", "MF", "mesma coluna do SCL do MPU (o TCS esq. divide o I2C0 com ele)")
lig(3, "TCS esquerdo SDA", "B-i4", "i2c0", "MF", "mesma coluna do SDA do MPU")
lig(3, "TCS direito VIN", "A-frente+@27", "3v3", "MF")
lig(3, "TCS direito GND", "A-frente-@27", "gnd", "MF")
lig(3, "TCS direito SDA", "A-j18", "i2c1", "MF", "GPIO17 (SDA do I2C1)")
lig(3, "TCS direito SCL", "A-j19", "i2c1", "MF", "GPIO18 (SCL do I2C1)")
# 4. TCRT
for k, (furo, gpio) in enumerate((("A-a12", 1), ("A-a13", 2), ("A-j12", 4), ("A-j13", 5), ("A-j14", 6)), 1):
    lig(4, f"TCRT {k} VCC", f"A-frente+@{12 + k}", "3v3", "MF", "no 3,3 V, NUNCA no 5 V (a saída passaria de 3,3 V e queima a entrada do ESP32)" if k == 1 else "")
    lig(4, f"TCRT {k} GND", f"A-frente-@{12 + k}", "gnd", "MF")
    lig(4, f"TCRT {k} AO", furo, "linha", "MF", f"GPIO{gpio}" + (" (ponta esquerda)" if k == 1 else " (centro)" if k == 3 else " (ponta direita)" if k == 5 else ""))
# 5. Ultrassons (os resistores R1 a R4 estão em RESISTORES)
lig(5, "HC-SR04 frente VCC", "B-frente+@11", "5v", "MF", "ultrassom no 5 V")
lig(5, "HC-SR04 frente GND", "B-frente-@11", "gnd", "MF")
lig(5, "HC-SR04 frente ECHO", "B-a10", "us", "MF", "sai com 5 V: passa pelo divisor R1/R2 antes do ESP32")
lig(5, "HC-SR04 frente TRIG", "A-a17", "us", "MF", "GPIO39")
lig(5, "B-a14", "A-a16", "us", "MM", "meio do divisor (3,4 V) -> GPIO40")
lig(5, "HC-SR04 lado direito VCC", "B-frente+@22", "5v", "MF")
lig(5, "HC-SR04 lado direito GND", "B-frente-@22", "gnd", "MF")
lig(5, "HC-SR04 lado direito ECHO", "B-a16", "us", "MF", "divisor R3/R4")
lig(5, "HC-SR04 lado direito TRIG", "A-a15", "us", "MF", "GPIO41")
lig(5, "B-a20", "A-a14", "us", "MM", "meio do divisor (3,4 V) -> GPIO42")
# 7. Ponte H e motores
lig(7, "A-j25", "B-a23", "ponte", "MM", "GPIO11 -> PWMA (velocidade do motor esquerdo)")
lig(7, "A-j27", "B-a24", "ponte", "MM", "GPIO13 -> AIN2")
lig(7, "A-j26", "B-a25", "ponte", "MM", "GPIO12 -> AIN1")
lig(7, "B-a26", "A-tras+@26", "3v3", "MM", "STBY no 3,3 V (ponte sempre ligada)")
lig(7, "A-a26", "B-a27", "ponte", "MM", "GPIO21 -> BIN1")
lig(7, "A-a25", "B-a28", "ponte", "MM", "GPIO47 -> BIN2")
lig(7, "A-j28", "B-a29", "ponte", "MM", "GPIO14 -> PWMB (velocidade do motor direito)")
lig(7, "B-a30", "B-frente-@29", "gnd", "MM", "GND da fileira de controle")
lig(7, "B-j24", "B-tras+@23", "3v3", "MM", "VCC da TB6612 no 3,3 V (com 5 V ela não entende o 3,3 V do ESP32)")
lig(7, "B-j25", "B-tras-@25", "gnd", "MM", "GND da TB6612 no GND comum")
lig(7, "Bateria 3S (motores) +", "Chave DPDT (polo 1, entrada)", "bat", "fora", "fio do suporte, soldado")
lig(7, "Chave DPDT (polo 1, saída)", "B-i23", "bat", "solda", "VM da TB6612 (9 a 12,6 V): NADA além do VM e do R5 nesta coluna")
lig(7, "Bateria 3S (motores) -", "B-j30", "gnd", "solda", "direto na coluna do GND da TB6612: a corrente dos motores não passa pela trilha")
lig(7, "Motor esquerdo fio 1", "B-i26", "motor", "solda", "AO1")
lig(7, "Motor esquerdo fio 2", "B-i27", "motor", "solda", "AO2")
lig(7, "Motor direito fio 1", "B-i28", "motor", "solda", "BO2")
lig(7, "Motor direito fio 2", "B-i29", "motor", "solda", "BO1")
lig(7, "B-g19", "A-j15", "div", "MM", "OPCIONAL: meio do divisor R5/R6 -> GPIO7 (o código lê a bateria; sem ele assume 11,1 V)")
# 6. Botão
lig(6, "Botão INICIAR terminal 1", "A-j24", "botao", "solda", "GPIO10")
lig(6, "Botão INICIAR terminal 2", "B-tras-@14", "gnd", "solda")
LIGACOES = sorted(L, key=lambda x: x[0])   # na ordem das etapas: o número do desenho = o da tabela


# ------------------------------------------------------------------------------------------------
# Geometria (mm, origem no centro da A, y para cima = frente)
def centro_placa(p):
    return 0.0, 0.0 if p == "A" else -DIST_PB


def furo(p, col, linha):
    cx, cy = centro_placa(p)
    k = LINHAS.index(linha)
    dy = (1.5 + (4 - k)) * PASSO if k < 5 else -(1.5 + (k - 5)) * PASSO
    return cx + (col - 15.5) * PASSO, cy + dy


def trilha(p, lado, sinal, col):
    """Furo da trilha na altura da coluna col (as trilhas não têm furo em 6, 12, 18, 24 e 30)."""
    assert col % 6 != 0, f"a trilha não tem furo na coluna {col}"
    cx, cy = centro_placa(p)
    d = 21.59 if sinal == "+" else 19.05
    return cx + (col - 15.5) * PASSO, cy + (d if lado == "frente" else -d)


def ponto(nome):
    """'A-j9' -> furo; 'B-frente-@14' -> trilha; outro -> peça de fora."""
    if len(nome) > 2 and nome[0] in "AB" and nome[1] == "-":
        resto = nome[2:]
        if "@" in resto:
            lado_sinal, col = resto.split("@")
            return trilha(nome[0], lado_sinal[:-1], lado_sinal[-1], int(col))
        return furo(nome[0], int(resto[1:]), resto[0])
    for k in sorted(FORA, key=len, reverse=True):
        if nome.startswith(k):
            return FORA[k][1]
    raise KeyError(nome)


def conferir():
    """Dois fios não podem entrar no mesmo furo, e nada pode entrar embaixo de um módulo."""
    usados = {}
    for _, _, _, _, _, pinos in MODULOS:
        for p, c, l, nome in pinos:
            usados[f"{p}-{l}{c}"] = f"pino {nome}"
    pontas = [(d, "lig") for _, d, _, _, _, _ in LIGACOES] + [(pa, "lig") for _, _, pa, _, _, _ in LIGACOES]
    pontas += [(r[2], r[0]) for r in RESISTORES] + [(r[3], r[0]) for r in RESISTORES]
    erros = []
    for nome, quem in pontas:
        if not (nome[0] in "AB" and nome[1:2] == "-"):
            continue
        x, y = ponto(nome)
        chave = f"{nome[0]}-{round(x, 2)}/{round(y, 2)}"
        if nome in usados and quem == "lig" and "@" not in nome:
            erros.append(f"{nome}: furo já ocupado pelo {usados[nome]}")
        if chave in usados:
            erros.append(f"{nome}: furo repetido ({usados[chave]})")
        usados[chave] = nome
        # embaixo de módulo?
        if "@" not in nome:
            col, lin = int(nome[3:]), nome[2]
            for mnome, mp, (c0, c1), (l0, l1), _, _ in MODULOS:
                if mp == nome[0] and c0 < col < c1 and LINHAS.index(l0) < LINHAS.index(lin) < LINHAS.index(l1):
                    erros.append(f"{nome}: embaixo do {mnome}")
    return erros


# ------------------------------------------------------------------------------------------------
# SVG
ESC = 7.0                      # px por mm
MX = 130.0                     # meia largura do desenho (mm)
X0, Y0 = -MX, 72.0             # canto de cima à esquerda (mm)
LARG, ALT = 2 * MX, 236.0


def px(x, y):
    return (x - X0) * ESC, (Y0 - y) * ESC


def svg(etapa=None):
    """etapa=None: tudo. etapa=n: os fios da etapa n coloridos e numerados, os de antes em cinza."""
    ver = lambda e: etapa is None or e <= etapa
    agora = lambda e: etapa is None or e == etapa
    o = []
    W, H = LARG * ESC, ALT * ESC
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" '
             'font-family="Segoe UI, Arial, sans-serif">')
    o.append(f'<rect width="{W:.0f}" height="{H:.0f}" fill="#ffffff"/>')
    titulo = ("Robô 5: protótipo em 2 protoboards (vista de cima, frente para cima)" if etapa is None else
              f"Robô 5 em protoboard · etapa {etapa} de {len(ETAPAS)}: {ETAPAS[etapa][0]}")
    o.append(f'<text x="20" y="34" font-size="24" font-weight="700">{titulo}</text>')
    o.append('<text x="20" y="60" font-size="15" fill="#444">Tabela completa: LIGACOES.md. Furo "A-j9" = protoboard A, linha j, coluna 9. '
             'Siga a POSIÇÃO do desenho, mesmo que a sua protoboard tenha letras em outra ordem.</text>')
    # protoboards
    for p in "AB":
        cx, cy = centro_placa(p)
        x, y = px(cx - PB_X / 2, cy + PB_Y / 2)
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{PB_X * ESC:.1f}" height="{PB_Y * ESC:.1f}" rx="8" fill="#f1f1ef" stroke="#999" stroke-width="2"/>')
        # canal do meio
        x, y = px(cx - PB_X / 2 + 3, cy + 1.0)
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{(PB_X - 6) * ESC:.1f}" height="{2.0 * ESC:.1f}" fill="#d8d8d4"/>')
        rot = "A (frente)" if p == "A" else "B (trás)"
        x, y = px(cx - PB_X / 2 - 2, cy)
        o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="20" font-weight="700" text-anchor="end" fill="#555">{rot}</text>')
        for lado in ("frente", "tras"):
            for sinal, cor in (("+", "#d62828"), ("-", "#1d5fa6")):
                d = 21.59 if sinal == "+" else 19.05
                yy = cy + (d if lado == "frente" else -d)
                yl = yy + (1.27 if (lado == "frente") == (sinal == "+") else -1.27)
                x1, y1 = px(cx - PB_X / 2 + 4, yl)
                x2, _ = px(cx + PB_X / 2 - 4, yl)
                o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y1:.1f}" stroke="{cor}" stroke-width="2"/>')
                for c in range(1, 31):
                    if c % 6 == 0:
                        continue
                    hx, hy = px(*trilha(p, lado, sinal, c))
                    o.append(f'<rect x="{hx - 4:.1f}" y="{hy - 4:.1f}" width="8" height="8" fill="#9a9a96"/>')
                xs, ys = px(cx + PB_X / 2 - 2.2, yy)
                o.append(f'<text x="{xs:.1f}" y="{ys + 6:.1f}" font-size="17" font-weight="700" fill="{cor}">{sinal}</text>')
        for c in range(1, 31):
            for l in LINHAS:
                hx, hy = px(*furo(p, c, l))
                o.append(f'<rect x="{hx - 4:.1f}" y="{hy - 4:.1f}" width="8" height="8" fill="#b9b9b5"/>')
            if c in (1, 5, 10, 15, 20, 25, 30):
                hx, hy = px(*furo(p, c, "a"))
                o.append(f'<text x="{hx:.1f}" y="{hy - 10:.1f}" font-size="12" text-anchor="middle" fill="#777">{c}</text>')
        for l in LINHAS:
            hx, hy = px(*furo(p, 1, l))
            o.append(f'<text x="{hx - 12:.1f}" y="{hy + 4:.1f}" font-size="12" text-anchor="middle" fill="#777">{l}</text>')
            hx, hy = px(*furo(p, 30, l))
            o.append(f'<text x="{hx + 12:.1f}" y="{hy + 4:.1f}" font-size="12" text-anchor="middle" fill="#777">{l}</text>')
    # o que vai em cada trilha
    rot_tr = {("A", "frente"): "3,3 V / GND (sensores de baixo)", ("A", "tras"): "3,3 V / GND",
              ("B", "frente"): "5 V / GND (ultrassons e pino 5V)", ("B", "tras"): "3,3 V / GND (MPU, TB6612, botão)"}
    for (p, lado), t in rot_tr.items():
        cx, cy = centro_placa(p)
        x, y = px(cx + PB_X / 2 + 3, cy + (20.3 if lado == "frente" else -20.3))
        o.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" font-size="13" fill="#333">{t}</text>')
    # módulos (corpo translúcido + nome dos pinos, sempre do lado de dentro do corpo)
    for nome, p, (c0, c1), (l0, l1), cor, pinos in MODULOS:
        if not ver(MOD_ETAPA[nome]):
            continue
        xa, ya = furo(p, c0, l0)
        xb, yb = furo(p, c1, l1)
        x, y = px(min(xa, xb), max(ya, yb) + 1.6)
        w = abs(xb - xa) * ESC
        h = (abs(yb - ya) + 3.2) * ESC
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{cor}" fill-opacity="0.18" stroke="{cor}" stroke-width="3"/>')
        mx, my = px((xa + xb) / 2, (ya + yb) / 2)
        o.append(f'<text x="{mx:.1f}" y="{my + 4:.1f}" font-size="17" font-weight="700" text-anchor="middle" fill="{cor}">{nome}</text>')
        if nome.startswith("ESP"):
            o.append(f'<text x="{mx:.1f}" y="{my + 22:.1f}" font-size="11" text-anchor="middle" fill="#333">'
                     'números = GPIO · antena na esquerda, USB para a direita</text>')
        if nome.startswith("MPU"):
            o.append(f'<text x="{mx:.1f}" y="{my + 20:.1f}" font-size="11" text-anchor="middle" fill="#333">Y para a frente</text>')
        meio = (LINHAS.index(l0) + LINHAS.index(l1)) / 2
        for pp, c, l, pn in pinos:
            hx, hy = px(*furo(pp, c, l))
            o.append(f'<rect x="{hx - 5:.1f}" y="{hy - 5:.1f}" width="10" height="10" fill="{cor}"/>')
            dy = 9 if LINHAS.index(l) < meio else -9
            anc = "end" if dy > 0 else "start"
            o.append(f'<text x="{hx + 3:.1f}" y="{hy + dy:.1f}" font-size="9" text-anchor="{anc}" fill="#111" '
                     f'transform="rotate(-70 {hx + 3:.1f} {hy + dy:.1f})">{pn.replace("GPIO", "")}</text>')
    # resistores
    for nome, val, a, b, er in RESISTORES:
        if not ver(er):
            continue
        (x1, y1), (x2, y2) = px(*ponto(a)), px(*ponto(b))
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#8d8d8d" stroke-width="3"/>')
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        hor = abs(x2 - x1) > abs(y2 - y1)
        w, h = (30, 11) if hor else (11, 30)
        o.append(f'<rect x="{mx - w / 2:.1f}" y="{my - h / 2:.1f}" width="{w}" height="{h}" rx="4" fill="#e3c99b" stroke="#7a5c2e"/>')
        o.append(f'<text x="{mx + (0 if hor else 9):.1f}" y="{my + (-9 if hor else 4):.1f}" font-size="11" font-weight="700" '
                 f'text-anchor="{"middle" if hor else "start"}" fill="#5a3d10" stroke="#fff" stroke-width="3" '
                 f'paint-order="stroke">{nome} {val}</text>')
    # fios (arco para o lado que alterna, para não ficarem um em cima do outro)
    pontas, caixas = [], {}
    for i, (e, de, para, cor, tipo, obs) in enumerate(LIGACOES, 1):
        if not ver(e):
            continue
        for nm in (de, para):
            for k in FORA:
                if nm.startswith(k) and not (k == "HC-SR04 frente" and False):
                    caixas[k] = caixas.get(k, False) or agora(e)
        (x1, y1), (x2, y2) = px(*ponto(de)), px(*ponto(para))
        dx, dy = x2 - x1, y2 - y1
        d = max((dx * dx + dy * dy) ** 0.5, 1)
        arco = min(0.16 * d, 55) * (1 if i % 2 else -1)
        cxp, cyp = (x1 + x2) / 2 - dy / d * arco, (y1 + y2) / 2 + dx / d * arco
        tr = ' stroke-dasharray="10 6"' if tipo in ("MF", "solda", "fora") else ""
        if not agora(e):
            o.append(f'<path d="M{x1:.1f},{y1:.1f} Q{cxp:.1f},{cyp:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="#c9c9c9" '
                     f'stroke-width="2" stroke-linecap="round"{tr}/>')
            continue
        o.append(f'<path d="M{x1:.1f},{y1:.1f} Q{cxp:.1f},{cyp:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{COR[cor]}" '
                 f'stroke-width="3.2" stroke-linecap="round" opacity="0.9"{tr}/>')
        for xx, yy, nm in ((x1, y1, de), (x2, y2, para)):
            if nm[0] in "AB" and nm[1:2] == "-":
                pontas.append((xx, yy, COR[cor], i))
    # peças de fora (por cima do começo dos fios)
    for k, (texto, (x, y)) in FORA.items():
        if k not in caixas:
            continue
        bx, by = px(x, y)
        fundo, borda, letra = ("#fff8e1", "#b08900", "#000") if caixas[k] else ("#f4f4f4", "#c9c9c9", "#999")
        o.append(f'<rect x="{bx - 88:.1f}" y="{by - 15:.1f}" width="176" height="30" rx="6" fill="{fundo}" stroke="{borda}" stroke-width="1.5"/>')
        o.append(f'<text x="{bx:.1f}" y="{by + 5:.1f}" font-size="13" text-anchor="middle" fill="{letra}">{texto}</text>')
    # ponta de cada fio na protoboard, com o número da tabela (LIGACOES.md)
    for xx, yy, cor, i in pontas:
        o.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="4.5" fill="{cor}" stroke="#fff" stroke-width="1.2"/>')
        o.append(f'<text x="{xx + 5:.1f}" y="{yy - 5:.1f}" font-size="9" font-weight="700" fill="#000" stroke="#fff" '
                 f'stroke-width="2.5" paint-order="stroke">{i}</text>')
    # legenda
    ly = ALT * ESC - 70
    if etapa is not None:
        o.append(f'<text x="20" y="{ly - 34:.1f}" font-size="15" font-weight="700" fill="#14532d">Conferência: '
                 f'{ETAPAS[etapa][1].replace("`", "")}</text>')
    o.append(f'<text x="20" y="{ly:.1f}" font-size="14" fill="#333">Linha cheia = jumper macho-macho na protoboard. '
             'Tracejada = fio que vem de uma peça (sensor, bateria, motor, chave, botão). '
             'O número na ponta é a linha da tabela em LIGACOES.md.</text>')
    x, ly = 20, ly + 30
    for k, nome in NOME_COR.items():
        larg = 32 + 7.0 * len(nome) + 22
        if x + larg > LARG * ESC - 10:
            x, ly = 20, ly + 24
        o.append(f'<line x1="{x}" y1="{ly - 5:.1f}" x2="{x + 26}" y2="{ly - 5:.1f}" stroke="{COR[k]}" stroke-width="5"/>')
        o.append(f'<text x="{x + 32}" y="{ly:.1f}" font-size="13">{nome}</text>')
        x += larg
    o.append("</svg>")
    return "\n".join(o)


# ------------------------------------------------------------------------------------------------
TIPO = {"MM": "jumper M-M", "MF": "jumper M-F", "solda": "fio soldado", "fora": "fio (fora da protoboard)"}


def nome_legivel(n):
    if n[0] in "AB" and n[1:2] == "-" and "@" in n:
        lado_sinal, col = n[2:].split("@")
        lado = "da frente" if lado_sinal.startswith("frente") else "de trás"
        return f"{n[0]}: trilha {lado_sinal[-1]} {lado} (perto da coluna {col})"
    return n


def tabela():
    o = ["# Ligações do protótipo em protoboard", "",
         "Gerado por `gerar_esquema_protoboard.py` junto com o desenho [esquema_protoboard.svg](esquema_protoboard.svg): "
         "mude a lista lá e rode de novo. Os pinos são os mesmos da placa ilhada ([eletrica/PINOS.md](../eletrica/PINOS.md)): "
         "o programa não muda.", "",
         "**Como ler:** `A-j9` = protoboard A (a da frente), linha j, coluna 9. As colunas vão de 1 a 30 da esquerda para "
         "a direita, com o robô de frente para longe de você. As linhas a-e ficam na metade da frente de cada protoboard "
         "(a = a mais perto da frente) e f-j na de trás. **Vale a posição do desenho**: se a sua protoboard tiver as letras "
         "em outra ordem, conte os furos. Trilhas: em cada borda comprida, a de fora é a + (linha vermelha) e a de dentro "
         "a − (linha azul); se na sua for ao contrário, vale a cor da linha.", "",
         "| Trilha | O que tem |", "|---|---|",
         "| A, frente | + = 3,3 V, − = GND: TCRT e TCS |", "| A, trás | + = 3,3 V, − = GND |",
         "| B, frente | **+ = 5 V**, − = GND: ultrassons e pino 5V do ESP32 |",
         "| B, trás | + = 3,3 V, − = GND: MPU6050, TB6612, botão |", "",
         "A trilha de 5 V (B, frente) fica ao lado da de 3,3 V (A, trás). **Cole uma fita com \"5 V\" nela.** Sensor de 3,3 V "
         "ligado no 5 V queima a entrada do ESP32.", "",
         "## Módulos", "",
         "| Módulo | Onde | Pinos |", "|---|---|---|",
         "| ESP32-S3-DevKitC-1 | A, colunas 9 a 30, antena na coluna 9 e USB para a direita | J3 na linha **b** (o pino n na coluna 8 + n), J1 na linha **i**. Sobram a linha a na frente e a j atrás |",
         "| MPU6050 (GY-521) | B, colunas 1 a 8 | barra na linha **f**, a placa deitada para a FRENTE; seta Y para a frente e X para a direita. Pinos: " + ", ".join(f"{p} {n}" for n, p in enumerate(MPU, 1)) + " |",
         "| TB6612FNG | B, colunas 23 a 30 | controle na linha **c** (" + ", ".join(f"{p} {22 + n}" for n, p in enumerate(TB_CTRL, 1)) + "); potência na linha **h** (" + ", ".join(f"{p} {22 + n}" for n, p in enumerate(TB_POT, 1)) + ") |", "",
         "**CONFERIR antes de espetar:** a ordem dos pinos impressa no seu ESP32-S3, no MPU6050 e na TB6612. Esta tabela segue "
         "a DevKitC-1 da Espressif e as placas mais vendidas (GY-521 e a TB6612 da SparkFun). Se a sua for diferente, "
         "mantenha o GPIO e mude o furo.", "",
         "## Resistores", "", "| | Valor | Entre | Para quê |", "|---|---|---|---|"]
    para = {"R1": "ECHO da frente: em série", "R2": "ECHO da frente: para o GND (divisor 5 V -> 3,4 V)",
            "R3": "ECHO do lado: em série", "R4": "ECHO do lado: para o GND",
            "R5": "bateria 3S: do VM para o meio (opcional)", "R6": "bateria 3S: do meio para o GND (opcional)"}
    for nome, val, a, b, _ in RESISTORES:
        o.append(f"| {nome} | {val} | `{a}` e {nome_legivel(b) if '@' in b else '`' + b + '`'} | {para[nome]} |")
    o += ["", "## Ligações, na ordem de montagem", "",
          "Monte uma etapa, faça a conferência dela e só depois passe para a próxima. **Fio só se mexe com a chave desligada e o USB fora.**", ""]
    n = 0
    for etapa, (tit, conf) in ETAPAS.items():
        o += [f"### Etapa {etapa}: {tit}", "", "| # | De | Para | Fio | Cor | Observação |", "|---|---|---|---|---|---|"]
        if etapa in (5, 7):
            rs = [r for r in RESISTORES if r[4] == etapa]
            o.append(f"| | resistores {', '.join(r[0] for r in rs)} | ver tabela acima | | | espete primeiro |")
        for e, de, pa, cor, tipo, obs in LIGACOES:
            if e != etapa:
                continue
            n += 1
            f = lambda s: f"`{s}`" if s[0] in "AB" and s[1:2] == "-" and "@" not in s else nome_legivel(s)
            o.append(f"| {n} | {f(de)} | {f(pa)} | {TIPO[tipo]} | {NOME_COR[cor].split(' (')[0]} | {obs} |")
        o += ["", f"**Conferência:** {conf}", ""]
    mm = sum(1 for x in LIGACOES if x[4] == "MM")
    mf = sum(1 for x in LIGACOES if x[4] == "MF")
    so = sum(1 for x in LIGACOES if x[4] in ("solda",))
    o += ["## Quantos fios", "",
          f"- **{mm} jumpers macho-macho** (a maioria de 10 cm; os da mesma protoboard podem ser de 5 cm).",
          f"- **{mf} jumpers macho-fêmea de 20 cm** (sensores: 15 dos TCRT, 8 dos TCS e 8 dos ultrassons). Se não chegar, emende com um M-M.",
          f"- **{so} fios com ponta macho** soldada (regulador, bateria 3S, chave, motores e botão), mais os fios entre bateria, chave e regulador.",
          "- 6 resistores: 2 de 1 kΩ, 2 de 2,2 kΩ, 1 de 47 kΩ e 1 de 10 kΩ (os 2 últimos são opcionais).", ""]
    return "\n".join(o)


if __name__ == "__main__":
    erros = conferir()
    for e in erros:
        print("ERRO:", e)
    with open(os.path.join(AQUI, "esquema_protoboard.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg())
    os.makedirs(os.path.join(AQUI, "etapas"), exist_ok=True)
    for n in ETAPAS:
        with open(os.path.join(AQUI, "etapas", f"etapa_{n}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg(n))
    with open(os.path.join(AQUI, "LIGACOES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(tabela())
    print(f"{len(LIGACOES)} ligações, {len(RESISTORES)} resistores, {len(erros)} erro(s) -> esquema_protoboard.svg, etapas/ e LIGACOES.md")
