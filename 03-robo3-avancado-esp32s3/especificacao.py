"""Especificação do Robô 3 (fonte única): lista de materiais, ligações pino a
pino, alimentação, placa ilhada e dados para as contas.

O Robô 4 importa este arquivo e muda só o que é diferente (Raspberry Pi,
câmera, segundo step-down, LiPo maior). Os arquivos eletrica/*.svg,
eletrica/PINOS.md, LISTA_DE_MATERIAIS.md, lista_de_materiais.csv e
CALCULOS.md são GERADOS por 05-comum/gerar_documentos.py.
"""

NOME = "Robô 3 - Avançado"
PASTA = "03-robo3-avancado-esp32s3"
PLACA = "esp32s3"
COR_PLACA = "#1f2328"

TITULO_ESQUEMA = "Robô 3 - Avançado: ligações do ESP32-S3"
SUBTITULO_ESQUEMA = ("ESP32-S3-DevKitC-1 + 2 TB6612FNG + 4 N20 + barra QTR-8A + TCA9548A (3 TCS34725 + 2 VL53L0X) + "
                     "MPU6050 + HC-SR04 + garra.")

PERIFERICOS = [
    dict(id="qtr", nome="Barra QTR-8A", pinos=[
        ("OUT1", "1", "ponta esquerda"),
        ("OUT2", "2"),
        ("OUT3", "3"),
        ("OUT4", "4"),
        ("OUT5", "5"),
        ("OUT6", "6"),
        ("OUT7", "7"),
        ("OUT8", "8", "ponta direita"),
        ("VCC", "3V3", "nunca 5 V"),
        ("LEDON", "3V3", "LEDs sempre acesos"),
        ("GND", "GND"),
    ]),
    dict(id="tb_e", nome="TB6612 esquerda (canais juntos)", pinos=[
        ("AIN1+BIN1", "11", "PWM"),
        ("AIN2+BIN2", "12", "PWM"),
        ("PWMA+PWMB, STBY", "3V3"),
        ("VCC", "3V3"),
        ("VM", "VBAT"),
        ("GND", "GND"),
        ("AO1+BO1 / AO2+BO2", "@2 N20 esquerdos"),
    ]),
    dict(id="tb_d", nome="TB6612 direita (canais juntos)", pinos=[
        ("AIN1+BIN1", "13", "PWM"),
        ("AIN2+BIN2", "14", "PWM"),
        ("PWMA+PWMB, STBY", "3V3"),
        ("VCC", "3V3"),
        ("VM", "VBAT"),
        ("GND", "GND"),
        ("AO1+BO1 / AO2+BO2", "@2 N20 direitos"),
    ]),
    dict(id="tca", nome="Multiplexador TCA9548A (0x70)", pinos=[
        ("SDA", "15", "I2C0"),
        ("SCL", "16"),
        ("VIN", "3V3"),
        ("GND", "GND"),
        ("canal 0", "@TCS34725 chão esquerdo"),
        ("canal 1", "@TCS34725 chão direito"),
        ("canal 2", "@TCS34725 frente (triângulo)"),
        ("canal 3", "@VL53L0X frente (vítima)"),
        ("canal 4", "@VL53L0X lado (parede)"),
    ]),
    dict(id="mpu", nome="MPU6050 (GY-521)", pinos=[
        ("SDA", "17", "I2C1 sozinho, 0x68"),
        ("SCL", "18"),
        ("VCC", "3V3"),
        ("GND", "GND"),
    ]),
    dict(id="us", nome="HC-SR04 frente", pinos=[
        ("TRIG", "21"),
        ("ECHO", "47", "", "1k/2k2"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="servo_b", nome="Servo do braço (MG90S)", pinos=[
        ("sinal", "39"),
        ("V+", "5V_S"),
        ("GND", "GND"),
    ]),
    dict(id="servo_p", nome="Servo da pinça (SG90)", pinos=[
        ("sinal", "40"),
        ("V+", "5V_S"),
        ("GND", "GND"),
    ]),
    dict(id="micro", nome="Microchave (bola na garra)", pinos=[
        ("NA", "41", "INPUT_PULLUP"),
        ("COM", "GND"),
    ]),
    dict(id="cobre", nome="Contatos de cobre (vítima viva)", pinos=[
        ("tira do mordente direito", "9", "INPUT_PULLUP"),
        ("tira do mordente esquerdo", "GND"),
    ]),
    dict(id="vbat", nome="Divisor da bateria", pinos=[
        ("meio do divisor", "10", "22k do BAT, 10k ao GND"),
    ]),
    dict(id="botao", nome="Botão INICIAR (16 mm)", pinos=[
        ("terminal 1", "48", "INPUT_PULLUP"),
        ("terminal 2", "GND"),
    ]),
    dict(id="buzzer", nome="Buzzer ativo 5 V + transistor BC337", pinos=[
        ("base do BC337", "45", "1 kΩ em série; fica em 0 no boot", "1k"),
        ("+ do buzzer", "5V"),
        ("emissor do BC337", "GND", "o − do buzzer vai no coletor"),
    ]),
]
PINOS_ALIMENTACAO_USADOS = ["5V", "3V3", "GND"]
REDES_USADAS = ["VBAT", "5V", "5V_S", "3V3"]
DESCRICAO_REDES = {
    "VBAT": "LiPo 2S depois da chave",
    "5V": "step-down 5 V (ESP32-S3 e HC-SR04)",
    "5V_S": "mesmo step-down, fio grosso até os servos",
    "3V3": "pino 3V3 do ESP32-S3 (sensores)",
}
NOTAS_ESQUEMA = [
    "Cada TB6612 comanda um lado com os 2 canais em paralelo (AIN1+BIN1, AIN2+BIN2, AO1+BO1, AO2+BO2): até 2,4 A por lado.",
    "5 sensores I2C têm o mesmo endereço (0x29): ficam atrás do TCA9548A. O MPU6050 fica sozinho no segundo I2C (giro rápido).",
    "GPIO 35, 36 e 37 são da PSRAM (placa N16R8): não usar. GPIO 19 e 20 são o USB nativo: grave pelo conector 'UART'.",
    "LED RGB da placa: GPIO 38 (v1.1) ou 48 (v1.0 e vários clones). Se o seu for no 48, passe o botão para o GPIO 42.",
    "QTR-8A e sensores no 3,3 V. ECHO com divisor 1 kΩ/2,2 kΩ (5 V vira 3,4 V). Bateria: 22 kΩ/10 kΩ (8,4 V vira 2,6 V).",
    "GND de tudo junto. Servos com fio próprio até o step-down: o pico deles não pode passar pela placa ilhada.",
]
NOTA_BUZZER = ("Buzzer de 5 V pelo transistor BC337 (base no GPIO 45 por 1 kΩ): direto no pino de 3,3 V ele apita "
               "fraco (ou nem apita) e puxa ~20 mA do pino.")
NOTAS_ESQUEMA.append(NOTA_BUZZER)

ALIMENTACAO_NOS = [
    dict(id="bat", titulo="LiPo 2S (a de vocês)", cor="#7b2cbf",
         linhas=["7,4 V nominal · 8,4 V cheia", "6,6 V vazia (3,3 V/célula)", "conector XT30 ou T"]),
    dict(id="chave", titulo="Chave liga/desliga", cor="#7b2cbf", linhas=["no fio + da bateria"]),
    dict(id="tbs", titulo="2x TB6612FNG (VM)", cor="#7b2cbf",
         linhas=["uma por lado, canais juntos", "N20 de 6 V: PWM máx. ~71 %", "com a bateria cheia"]),
    dict(id="motores", titulo="4 motores N20 300 rpm", cor="#e8590c", linhas=["2 em paralelo por driver"]),
    dict(id="buck", titulo="Step-down 5 V 3 A", cor="#e03131", linhas=["o que vocês já têm", "ajuste 5,0 V antes de ligar"]),
    dict(id="s3", titulo="ESP32-S3 (pino 5V)", cor="#e03131", linhas=["~100 mA sem Wi-Fi", "regulador 3,3 V interno"]),
    dict(id="servos", titulo="2 servos da garra", cor="#c2255c", linhas=["pico ~1,4 A juntos"]),
    dict(id="us", titulo="HC-SR04", cor="#e03131", linhas=["15 mA"]),
    dict(id="s33", titulo="Sensores no 3,3 V", cor="#f08c00",
         linhas=["QTR-8A ~60 mA · 3 TCS34725 ~45 mA", "2 VL53L0X ~40 mA · MPU · TCA"]),
    dict(id="div", titulo="Divisor 22k/10k", cor="#7b2cbf", linhas=["GPIO10 mede a bateria"]),
]
ALIMENTACAO_ARESTAS = [
    ("bat", "chave", "BAT", "#7b2cbf"),
    ("chave", "tbs", "7,4 V", "#7b2cbf"),
    ("chave", "buck", "7,4 V", "#7b2cbf"),
    ("chave", "div", "", "#7b2cbf"),
    ("tbs", "motores", "PWM", "#e8590c"),
    ("buck", "s3", "5 V", "#e03131"),
    ("buck", "servos", "5 V", "#c2255c"),
    ("buck", "us", "5 V", "#e03131"),
    ("s3", "s33", "3,3 V", "#f08c00"),
]

TB_ESQ = ["PWMA", "AIN2", "AIN1", "STBY", "BIN1", "BIN2", "PWMB", "GND"]
TB_DIR = ["VM", "VCC", "GND", "AO1", "AO2", "BO2", "BO1", "GND"]
PLACA_ILHADA = dict(
    titulo="Robô 3: placa ilhada 5 x 7 cm (vista de cima)",
    subtitulo="ESP32-S3 e as duas TB6612 em barra fêmea; divisores e bornes embaixo. Os sensores são soldados nos pinos.",
    colunas=18, linhas=24,
    itens=[
        dict(tipo="modulo", nome="ESP32-S3-DevKitC-1", c0=0, l0=0, c1=9, l1=23, cor="#1f2328"),
        dict(tipo="barra", nome="Barras fêmea 1x22 (ESP32-S3)", c=0, l=1, n=22, dir="v", cor="#343a40",
             rotulos=["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10",
                      "11", "12", "13", "14", "5V", "GND"], lado_rotulo="direita"),
        dict(tipo="barra", c=9, l=1, n=22, dir="v", cor="#343a40",
             rotulos=["GND", "43", "44", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48",
                      "47", "21", "20", "19", "GND", "GND"], lado_rotulo="esquerda"),
        dict(tipo="modulo", nome="TB6612 esquerda", c0=10, l0=0, c1=17, l1=8, cor="#b3261e"),
        dict(tipo="barra", nome="Barras fêmea 1x8 (TB6612)", c=10, l=1, n=8, dir="v", cor="#7d1a14",
             rotulos=TB_ESQ, lado_rotulo="direita"),
        dict(tipo="barra", c=17, l=1, n=8, dir="v", cor="#7d1a14", rotulos=TB_DIR, lado_rotulo="esquerda"),
        dict(tipo="modulo", nome="TB6612 direita", c0=10, l0=10, c1=17, l1=18, cor="#b3261e"),
        dict(tipo="barra", c=10, l=11, n=8, dir="v", cor="#7d1a14", rotulos=TB_ESQ, lado_rotulo="direita"),
        dict(tipo="barra", c=17, l=11, n=8, dir="v", cor="#7d1a14", rotulos=TB_DIR, lado_rotulo="esquerda"),
        dict(tipo="resistor", rotulo="1k", c0=10, l0=20, c1=14, l1=20),
        dict(tipo="resistor", rotulo="2k2", c0=10, l0=21, c1=14, l1=21),
        dict(tipo="resistor", rotulo="22k", c0=10, l0=22, c1=14, l1=22),
        dict(tipo="resistor", rotulo="10k", c0=10, l0=23, c1=14, l1=23),
        dict(tipo="borne", nome="Bornes: 5 V do step-down e bateria", c=16, l=20, n=2, dir="v", cor="#e03131",
             rotulos=["5V", "GND"], lado_rotulo="esquerda"),
        dict(tipo="borne", c=17, l=20, n=2, dir="v", cor="#7b2cbf", rotulos=["BAT", "GND"], lado_rotulo="direita"),
        dict(tipo="barra", nome="Transistor BC337 do buzzer (embaixo do S3)", c=6, l=12, n=3, dir="v",
             cor="#5c5f66", rotulos=["C", "B", "E"], lado_rotulo="direita"),
        dict(tipo="resistor", rotulo="1k", c0=2, l0=13, c1=5, l1=13),
    ],
    notas=[
        "Fileiras do ESP32-S3 a 22,86 mm (9 furos): desenho oficial da Espressif (DXF v1.1).",
        "As TB6612 (fileiras a 0,7\") cabem ao lado. Os fios dos sensores são soldados nos pinos por baixo e levam conector Dupont na ponta.",
        "Buzzer: transistor BC337 deitado e resistor de 1 kΩ embaixo do S3 (a barra fêmea deixa ~10 mm de vão).",
        "Base do BC337 no GPIO 45 pelo 1 kΩ, emissor no GND, coletor no − do buzzer e + do buzzer no 5 V.",
        "Quer conectores na placa? Use uma segunda placa 5 x 7 só de conectores, ligada por um cabo flat.",
        "Solde e teste um bloco por vez: barras fêmea, alimentação (meça 5 V e 3,3 V sem o S3), depois as pontes H.",
    ],
)

MATERIAIS = [
    ("Controle", "ESP32-S3-DevKitC-1 (N16R8)", 1, "tem", None, "grave pelo conector 'UART'"),
    ("Controle", "Placa ilhada 5 x 7 cm", 1, "tem", None, ""),
    ("Controle", "Barra de pinos fêmea 1x40", 2, "comprar", 3.0, "S3 (2x22) e TB6612 (4x8)"),
    ("Tração", "Micromotor N20 6 V 300 rpm", 4, "comprar", 30.0, "os de 100 e 1000 rpm que vocês têm não formam par"),
    ("Tração", "Roda 43 mm para N20", 4, "comprar", 10.0, "ou pegar 4 das 20 da lista da escola"),
    ("Tração", "Ponte H TB6612FNG", 2, "tem 1", 20.0, "comprar 1 (ou pegar 1 das 10 da escola)"),
    ("Sensores", "Barra QTR-8A (8 sensores, passo 7 mm)", 1, "tem", None, "ligar no 3,3 V"),
    ("Sensores", "Sensor de cor TCS34725", 3, "comprar", 30.0, "2 no chão + 1 na frente; pegar da escola o que der"),
    ("Sensores", "Laser VL53L0X (GY-VL53L0XV2)", 2, "comprar", 21.0, "R$ 20,90 na Eletrogate (set/2026); laser classe 1"),
    ("Sensores", "Multiplexador I2C TCA9548A", 1, "comprar", 25.0, "5 sensores com o mesmo endereço"),
    ("Sensores", "MPU6050 (GY-521)", 1, "kit", None, ""),
    ("Sensores", "Ultrassom HC-SR04", 1, "kit", None, "do kit (vê obstáculo transparente)"),
    ("Garra", "Servo MG90S (braço)", 1, "comprar", 25.0, "engrenagem de metal"),
    ("Garra", "Servo SG90 (pinça)", 1, "kit", None, ""),
    ("Garra", "Microchave com alavanca (KW11)", 1, "comprar", 3.0, ""),
    ("Garra", "Fita de cobre adesiva 10 mm", 1, "comprar", 15.0,
     "1 tira em cada mordente, na altura do centro da bola: a vítima prata liga uma na outra, a preta não"),
    ("Energia", "LiPo 2S (a de vocês)", 1, "tem", None, ">= 1000 mAh; CONFERIR capacidade e C"),
    ("Energia", "Step-down 5 V 3 A", 1, "tem", None, "ajustar 5,0 V antes de ligar"),
    ("Energia", "Carregador de LiPo com balanceador", 1, "tem", None, "LiPo só carrega com balanceador"),
    ("Energia", "Saco antichama para LiPo", 1, "opcional", 20.0, "o manual recomenda saco de segurança no transporte (p. 14); se vocês ainda não têm"),
    ("Passivos", "Resistores 1k (2), 2k2, 10k, 22k", 5, "kit", None, "divisores do ECHO e da bateria; base do transistor"),
    ("Passivos", "Transistor NPN BC337 (ou BC547)", 1, "comprar", 0.5, "liga o buzzer; pinagem C-B-E (o 2N2222 é E-B-C)"),
    ("Interface", "Botão de pulso 16 mm", 1, "comprar", 6.0, "INICIAR"),
    ("Interface", "Chave KCD11", 1, "comprar", 2.0, ""),
    ("Interface", "Buzzer ativo 5 V", 1, "kit", None, ""),
    ("Fixação", "Parafusos M3 e M2 (kit)", 1, "comprar", 20.0, ""),
    ("Impressão", "Filamento PLA", 0.2, "kit", 100.0, "~200 g (preço por kg)"),
]
ORCAMENTO_LIMITE = 400.0     # teto que vocês deram para este robô

CALC = dict(
    motor=dict(nome="N20 300 rpm (6 V)", n=4, v_nom=6.0, rpm_vazio=300.0, torque_trav_kgfcm=1.7, i_vazio=0.12, i_trav=1.6,
               fonte="RoboCore, micro motor 6 V 300 rpm (100:1)"),
    roda_mm=43.0,
    driver=dict(nome="TB6612FNG (canais em paralelo)", tipo="mosfet", r_on=0.25, i_canal_a=2.4,
                fonte="Toshiba TB6612FNG: 1,2 A por canal; em paralelo, 2,4 A"),
    motores_por_canal=2,
    bateria=dict(nome="LiPo 2S", v_cheia=8.4, v_nom=7.4, v_vazia=6.6, mah=1300.0),
    carga_5v_ma=[("ESP32-S3 pelo 5V (inclui o 3,3 V)", 280), ("HC-SR04", 15), ("2 servos parados", 20),
                 ("buzzer (quando apita)", 30)],
    pico_5v_ma=[("2 servos movendo juntos", 1400)],
    carga_3v3_ma=[("ESP32-S3 sem Wi-Fi", 100), ("QTR-8A a 3,3 V", 60), ("3 TCS34725 com LED", 45),
                  ("2 VL53L0X medindo", 40), ("MPU6050 + TCA9548A", 6)],
    regulador_5v=dict(nome="step-down 5 V 3 A", tipo="buck", eficiencia=0.85),
    servo=dict(nome="MG90S no braço", torque_kgfcm=1.8, braco_mm=71.5),
)
