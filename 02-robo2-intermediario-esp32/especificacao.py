"""Especificação do Robô 2 (fonte única): lista de materiais, ligações pino a
pino, alimentação, placa ilhada e dados para as contas.

Os arquivos eletrica/*.svg, eletrica/PINOS.md, LISTA_DE_MATERIAIS.md,
lista_de_materiais.csv e CALCULOS.md são GERADOS a partir daqui por
05-comum/gerar_documentos.py.
"""

NOME = "Robô 2 - Intermediário"
PASTA = "02-robo2-intermediario-esp32"
PLACA = "esp32"
COR_PLACA = "#1f2328"

TITULO_ESQUEMA = "Robô 2 - Intermediário: ligações do ESP32"
SUBTITULO_ESQUEMA = ("ESP32 DevKit V1 + TB6612FNG + 2 N20 + 5 TCRT5000 + 2 TCS34725 + MPU6050 + 2 HC-SR04 + garra "
                     "(2 servos, microchave, contato de cobre).")

PERIFERICOS = [
    dict(id="tb", nome="Ponte H TB6612FNG", pinos=[
        ("AIN1", "25", "motor esq. (PWM)"),
        ("AIN2", "26", "motor esq. (PWM)"),
        ("BIN1", "27", "motor dir. (PWM)"),
        ("BIN2", "13", "motor dir. (PWM)"),
        ("PWMA, PWMB", "3V3", ""),
        ("STBY", "3V3"),
        ("VCC", "3V3"),
        ("VM", "VBAT"),
        ("GND", "GND"),
        ("AO1 / AO2", "@motor N20 esquerdo"),
        ("BO1 / BO2", "@motor N20 direito"),
    ]),
    dict(id="ir", nome="5x TCRT5000 (saída AO)", pinos=[
        ("AO 1", "36", "ponta esquerda"),
        ("AO 2", "39"),
        ("AO 3", "34", "centro"),
        ("AO 4", "35"),
        ("AO 5", "32", "ponta direita"),
        ("VCC (x5)", "3V3"),
        ("GND (x5)", "GND"),
    ]),
    dict(id="mpu", nome="MPU6050 (GY-521)", pinos=[
        ("SDA", "21", "I2C0, 0x68"),
        ("SCL", "22"),
        ("VCC", "3V3"),
        ("GND", "GND"),
    ]),
    dict(id="tcs_e", nome="TCS34725 esquerdo", pinos=[
        ("SDA", "21", "I2C0, 0x29"),
        ("SCL", "22"),
        ("VIN", "3V3"),
        ("GND", "GND"),
    ]),
    dict(id="tcs_d", nome="TCS34725 direito", pinos=[
        ("SDA", "5", "I2C1 (Wire1), 0x29"),
        ("SCL", "14"),
        ("VIN", "3V3"),
        ("GND", "GND"),
    ]),
    dict(id="us_f", nome="HC-SR04 frente", pinos=[
        ("TRIG", "23"),
        ("ECHO", "19", "", "1k/2k2"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="us_l", nome="HC-SR04 lado direito", pinos=[
        ("TRIG", "18"),
        ("ECHO", "4", "", "1k/2k2"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="servo_b", nome="Servo do braço (MG90S)", pinos=[
        ("sinal", "16"),
        ("V+", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="servo_p", nome="Servo da pinça (SG90)", pinos=[
        ("sinal", "17"),
        ("V+", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="micro", nome="Microchave (bola na garra)", pinos=[
        ("NA", "33", "INPUT_PULLUP"),
        ("COM", "GND"),
    ]),
    dict(id="cobre", nome="Contatos de cobre (vítima viva)", pinos=[
        ("tira do mordente fixo", "12", "pull-up só depois do boot"),
        ("tira do mordente móvel", "GND"),
    ]),
    dict(id="botao", nome="Botão INICIAR (16 mm)", pinos=[
        ("terminal 1", "15", "INPUT_PULLUP"),
        ("terminal 2", "GND"),
    ]),
    dict(id="buzzer", nome="Buzzer ativo 5 V + transistor BC337", pinos=[
        ("base do BC337", "2", "1 kΩ em série; junto com o LED azul", "1k"),
        ("+ do buzzer", "5V"),
        ("emissor do BC337", "GND", "o − do buzzer vai no coletor"),
    ]),
]
PINOS_ALIMENTACAO_USADOS = ["VIN", "3V3", "GND"]
REDES_USADAS = ["VBAT", "5V", "3V3", "GND"]
DESCRICAO_REDES = {
    "VBAT": "bateria 2S depois da chave",
    "5V": "saída do step-down (ESP32 VIN e servos)",
    "3V3": "pino 3V3 do ESP32 (sensores)",
    "GND": "terra comum",
}
NOTAS_ESQUEMA = [
    "TB6612 com PWM nos pinos IN: PWMA, PWMB e STBY no 3,3 V (economiza 3 pinos). As entradas têm pull-down interno: motor parado no boot.",
    "ECHO do HC-SR04 sai com 5 V e o ESP32 aguenta 3,6 V: divisor 1 kΩ em série + 2,2 kΩ para o GND = 3,4 V.",
    "TCRT5000 e sensores I2C no 3,3 V: com 5 V a saída analógica passa de 3,3 V e pode danificar o ADC.",
    "GPIO 12 decide a tensão da flash no boot (precisa estar em 0): o contato de cobre só puxa para o GND. Nunca ponha pull-up externo nele.",
    "GPIO 34, 35, 36 e 39 só leem e não têm pull-up: por isso ficaram com os sensores analógicos.",
    "Os 2 TCS34725 têm o mesmo endereço (0x29): um em cada barramento I2C do ESP32 (Wire e Wire1).",
    "Sem pino sobrando para medir a bateria: se precisar, troque a microchave (33) por um divisor 22 kΩ/10 kΩ.",
    "Buzzer de 5 V pelo transistor BC337: direto no pino de 3,3 V ele apita fraco (ou nem apita) e puxa ~20 mA do pino.",
]

ALIMENTACAO_NOS = [
    dict(id="bat", titulo="2x 18650 em série (2S)", cor="#7b2cbf",
         linhas=["7,4 V nominal · 8,4 V cheia", "6,0 V vazia"]),
    dict(id="chave", titulo="Chave liga/desliga", cor="#7b2cbf", linhas=["no fio + da bateria"]),
    dict(id="tb", titulo="TB6612FNG (VM)", cor="#7b2cbf",
         linhas=["perde pouco (0,5 Ω)", "N20 é de 6 V: PWM máx. ~71 %", "com a bateria cheia"]),
    dict(id="motores", titulo="2 motores N20 300 rpm", cor="#e8590c",
         linhas=["120 mA em vazio", "1,6 A travado (6 V)"]),
    dict(id="buck", titulo="Step-down 5 V (>= 2 A)", cor="#e03131",
         linhas=["regulador da lista: CONFERIR", "se for linear (7805), não serve", "ajuste 5,0 V antes de ligar"]),
    dict(id="esp", titulo="ESP32 (pino VIN)", cor="#e03131", linhas=["~120 mA sem Wi-Fi", "regulador 3,3 V interno"]),
    dict(id="servos", titulo="2 servos da garra", cor="#e03131", linhas=["até ~0,7 A cada no pico"]),
    dict(id="us", titulo="2 HC-SR04", cor="#e03131", linhas=["15 mA cada"]),
    dict(id="s33", titulo="Sensores no 3,3 V", cor="#f08c00",
         linhas=["5 TCRT5000 ~50 mA", "2 TCS34725 ~30 mA · MPU 4 mA", "lógica do TB6612 ~2 mA"]),
]
ALIMENTACAO_ARESTAS = [
    ("bat", "chave", "BAT", "#7b2cbf"),
    ("chave", "tb", "7,4 V", "#7b2cbf"),
    ("chave", "buck", "7,4 V", "#7b2cbf"),
    ("tb", "motores", "PWM", "#e8590c"),
    ("buck", "esp", "5 V", "#e03131"),
    ("buck", "servos", "5 V", "#e03131"),
    ("buck", "us", "5 V", "#e03131"),
    ("esp", "s33", "3,3 V", "#f08c00"),
]

# Placa ilhada 7 x 9 cm (24 x 30 furos), vista de cima
PLACA_ILHADA = dict(
    titulo="Robô 2: placa ilhada 7 x 9 cm (vista de cima)",
    subtitulo="Barras fêmea para o ESP32 e a TB6612; os fios dos sensores saem pelas barras macho da borda de baixo.",
    colunas=24, linhas=30,
    itens=[
        dict(tipo="modulo", nome="ESP32 DevKit V1 (encaixa aqui)", c0=0, l0=0, c1=12, l1=19, cor="#1f2328"),
        dict(tipo="barra", nome="Barras fêmea 1x15 (ESP32)", c=1, l=2, n=15, dir="v", cor="#343a40",
             rotulos=["EN", "36", "39", "34", "35", "32", "33", "25", "26", "27", "14", "12", "13", "GND", "VIN"],
             lado_rotulo="direita"),
        dict(tipo="barra", c=11, l=2, n=15, dir="v", cor="#343a40",
             rotulos=["23", "22", "1", "3", "21", "19", "18", "5", "17", "16", "4", "2", "15", "GND", "3V3"],
             lado_rotulo="esquerda"),
        dict(tipo="modulo", nome="TB6612FNG", c0=14, l0=2, c1=23, l1=11, cor="#b3261e"),
        dict(tipo="barra", nome="Barras fêmea 1x8 (TB6612)", c=15, l=3, n=8, dir="v", cor="#7d1a14",
             rotulos=["PWMA", "AIN2", "AIN1", "STBY", "BIN1", "BIN2", "PWMB", "GND"], lado_rotulo="direita"),
        dict(tipo="barra", c=22, l=3, n=8, dir="v", cor="#7d1a14",
             rotulos=["VM", "VCC", "GND", "AO1", "AO2", "BO2", "BO1", "GND"], lado_rotulo="esquerda"),
        dict(tipo="borne", nome="Borne 5 V do step-down", c=15, l=14, n=2, dir="h", cor="#e03131", rotulos=["5V", "GND"]),
        dict(tipo="borne", nome="Borne da bateria (VM)", c=19, l=14, n=2, dir="h", cor="#7b2cbf", rotulos=["BAT", "GND"]),
        dict(tipo="borne", nome="Borne dos motores", c=19, l=17, n=4, dir="h", cor="#e8590c",
             rotulos=["AO1", "AO2", "BO1", "BO2"]),
        dict(tipo="resistor", rotulo="1k", c0=13, l0=21, c1=17, l1=21),
        dict(tipo="resistor", rotulo="2k2", c0=13, l0=23, c1=17, l1=23),
        dict(tipo="resistor", rotulo="1k", c0=18, l0=21, c1=22, l1=21),
        dict(tipo="resistor", rotulo="2k2", c0=18, l0=23, c1=22, l1=23),
        dict(tipo="barra", nome="Conectores macho dos sensores (borda)", c=0, l=27, n=24, dir="h", cor="#495057",
             rotulos=["IR1", "IR2", "IR3", "IR4", "IR5", "3V3", "GND", "SDA0", "SCL0", "SDA1", "SCL1", "3V3", "GND",
                      "TRf", "ECf", "TRl", "ECl", "5V", "GND", "SVb", "SVp", "MIC", "CU", "BT"]),
        dict(tipo="barra", nome="Buzzer", c=20, l=25, n=2, dir="h", cor="#212529", rotulos=["+", "-"]),
        dict(tipo="barra", nome="Transistor BC337 do buzzer (C-B-E)", c=10, l=20, n=3, dir="v", cor="#5c5f66",
             rotulos=["C", "B", "E"], lado_rotulo="direita"),
        dict(tipo="resistor", rotulo="1k", c0=5, l0=21, c1=9, l1=21),
    ],
    notas=[
        "O ESP32 de 30 pinos tem as fileiras a 25,4 mm (10 furos): ele e a TB6612 lado a lado não cabem numa 5 x 7.",
        "Se a placa da escola for 5 x 7, use duas: uma para o ESP32 e outra para a TB6612 e os conectores.",
        "Solde as barras fêmea primeiro e confira com o ESP32 encaixado antes de soldar os fios por baixo.",
        "As ligações pino a pino estão em PINOS.md. Use fio 26 AWG para sinal e 22 AWG para 5 V, bateria e motores.",
        "Buzzer: + no 5 V, − no coletor (C) do BC337, emissor (E) no GND e base (B) no GPIO 2 pelo resistor de 1 kΩ.",
    ],
)

MATERIAIS = [
    ("Controle", "ESP32 DevKit V1 (WROOM-32, 30 pinos)", 1, "lista", None, "fileiras a 25,4 mm (1,0\")"),
    ("Controle", "Placa ilhada 7 x 9 cm", 1, "lista", None, "ou 2 placas 5 x 7 (ver placa_ilhada.svg)"),
    ("Controle", "Barra de pinos fêmea 1x40", 2, "comprar", 3.0, "para ESP32 e TB6612"),
    ("Controle", "Barra de pinos macho 1x40 (conectores)", 1, "comprar", 2.0, ""),
    ("Controle", "Borne KF301 2 vias", 4, "comprar", 1.5, "5 V, bateria, motores"),
    ("Tração", "Micromotor N20 6 V 300 rpm", 2, "lista", None, "300 rpm, 1,7 kgf.cm e 1,6 A travado a 6 V (RoboCore)"),
    ("Tração", "Roda 43 mm para N20 (furo D)", 2, "lista", None, "da lista (AliExpress)"),
    ("Tração", "Ponte H TB6612FNG", 1, "lista", None, "1,2 A por canal, 3,2 A de pico"),
    ("Sensores", "Módulo TCRT5000 com saída AO", 5, "kit", None, "ligar no 3,3 V"),
    ("Sensores", "Sensor de cor TCS34725", 2, "kit", 30.0, "comprar o que faltar (~R$ 30)"),
    ("Sensores", "MPU6050 (GY-521)", 1, "kit", None, ""),
    ("Sensores", "Ultrassom HC-SR04", 2, "kit", None, "frente e lado direito"),
    ("Garra", "Servo MG90S (braço)", 1, "comprar", 25.0, "SG90 do kit funciona, com menos folga de torque"),
    ("Garra", "Servo SG90 (pinça)", 1, "kit", None, ""),
    ("Garra", "Microchave com alavanca (KW11)", 1, "comprar", 3.0, "avisa que a bola entrou"),
    ("Garra", "Fita de cobre adesiva 10 mm", 1, "comprar", 15.0,
     "1 tira em cada mordente, na altura do centro da bola: a vítima prata liga uma na outra, a preta não"),
    ("Energia", "Bateria 18650 Li-ion", 2, "lista", None, "de marca; as de '9900 mAh' do anúncio são falsas"),
    ("Energia", "Suporte 2x 18650 (2S)", 1, "kit", None, ""),
    ("Energia", "Regulador step-down 5 V >= 2 A", 1, "lista", None, "CONFERIR o modelo da lista (LM2596/MP1584 serve)"),
    ("Energia", "Carregador de 18650 (2 canais)", 1, "comprar", 35.0, "se a escola ainda não tiver"),
    ("Passivos", "Resistor 1 kΩ", 3, "lista", None, "2 nos divisores do ECHO + 1 na base do transistor"),
    ("Passivos", "Transistor NPN BC337 (ou BC547)", 1, "comprar", 0.5, "liga o buzzer; pinagem C-B-E (o 2N2222 é E-B-C)"),
    ("Passivos", "Resistor 2,2 kΩ", 2, "lista", None, ""),
    ("Interface", "Botão de pulso de painel 16 mm", 1, "comprar", 6.0, "INICIAR, bem visível"),
    ("Interface", "Chave liga/desliga KCD11", 1, "comprar", 2.0, ""),
    ("Interface", "Buzzer ativo 5 V", 1, "kit", None, "soldado na placa ilhada"),
    ("Fiação", "Fio 26 AWG (sinal) e 22 AWG (potência)", 1, "kit", None, ""),
    ("Fixação", "Parafuso M3 x 8 / x 10 / x 12", 30, "comprar", 0.3, "kit de 100 sai ~R$ 15"),
    ("Fixação", "Parafuso M2 x 6 (orelhas dos servos)", 4, "comprar", 0.3, ""),
    ("Fixação", "Abraçadeira de nylon 2,5 mm", 4, "lista", None, "bateria"),
    ("Impressão", "Filamento PLA", 0.2, "kit", 100.0, "~200 g (preço por kg)"),
    ("Opcional (ler a cor do triângulo)", "Multiplexador I2C TCA9548A", 1, "opcional", 25.0,
     "os 3 TCS34725 num barramento só; libera os GPIO 5 e 14 (ligação igual à do Robô 3)"),
    ("Opcional (ler a cor do triângulo)", "Sensor de cor TCS34725 (frente)", 1, "opcional", 30.0,
     "lê a parede verde ou vermelha da área de resgate; suporte = peça R3-14 do Robô 3"),
]

CALC = dict(
    motor=dict(nome="N20 300 rpm (6 V)", n=2, v_nom=6.0, rpm_vazio=300.0, torque_trav_kgfcm=1.7, i_vazio=0.12, i_trav=1.6,
               fonte="RoboCore, micro motor 6 V 300 rpm (100:1)"),
    roda_mm=43.0,
    driver=dict(nome="TB6612FNG", tipo="mosfet", r_on=0.5, i_canal_a=1.2,
                fonte="Toshiba TB6612FNG: 0,5 Ω (alto + baixo), 1,2 A contínuo, 3,2 A pico"),
    motores_por_canal=1,
    bateria=dict(nome="2x 18650 (2S)", v_cheia=8.4, v_nom=7.4, v_vazia=6.0, mah=2000.0),
    carga_5v_ma=[("ESP32 pelo VIN (inclui o 3,3 V)", 200), ("2 HC-SR04", 30), ("2 servos parados", 20),
                 ("buzzer (quando apita)", 30)],
    pico_5v_ma=[("2 servos movendo juntos", 1000)],
    carga_3v3_ma=[("ESP32 sem Wi-Fi", 100), ("5 TCRT5000 a 3,3 V", 50), ("2 TCS34725 com LED", 30), ("MPU6050", 4),
                  ("lógica TB6612", 2)],
    regulador_5v=dict(nome="step-down (ex.: LM2596)", tipo="buck", eficiencia=0.85),
    servo=dict(nome="MG90S no braço", torque_kgfcm=1.8, braco_mm=71.5),
    # 2 rodas + patim: onde cada apoio encosta (mm, referencial do CAD). Patim da frente = fundo
    # do bloco de sensores (plano de y 28 a 72); patim de trás 2 mm acima do chão, ponta em y -90.
    patim=dict(y_eixo=-10.0, y_frente=50.0, y_tras=-90.0, mu_patim=0.3),
)
