"""Especificação do Robô 5 (fonte única): lista de materiais, ligações pino a
pino, alimentação, placa ilhada e dados para as contas.

Robô 5 = o robô inicial da equipe para começar os testes da OBR 2026 (Resgate,
Nível 2) só com o que ela já tem: ESP32-S3, TB6612FNG, 2 N20 de 12 V / 200 rpm,
TCRT5000 analógicos, TCS34725, HC-SR04 e MPU6050. Faz a parte do percurso
(seguir linha, verde, gap, obstáculo, parar no vermelho); a garra do resgate
fica para a próxima versão, com o espaço e os pinos já reservados.

Energia em duas baterias (pedido dele): 3x 18650 em série (3S) só para os
motores e 2x 18650 (2S) com regulador só para a eletrônica. Os negativos das
duas baterias são ligados juntos (GND comum), senão a TB6612 não entende os
sinais do ESP32-S3.

Os arquivos eletrica/*.svg, eletrica/PINOS.md, LISTA_DE_MATERIAIS.md,
lista_de_materiais.csv e CALCULOS.md são GERADOS a partir daqui por
05-comum/gerar_documentos.py 5. O simulador (07-simulador) lê os pinos daqui.
"""

NOME = "Robô 5 - Inicial"
PASTA = "10-robo5-inicial-esp32s3"
PLACA = "esp32s3"
COR_PLACA = "#1f2328"

TITULO_ESQUEMA = "Robô 5 - Inicial: ligações do ESP32-S3"
SUBTITULO_ESQUEMA = ("ESP32-S3-DevKitC-1 + TB6612FNG + 2 N20 12 V + 5 TCRT5000 + 2 TCS34725 + MPU6050 + 2 HC-SR04; "
                     "3S nos motores, 2S + regulador na eletrônica.")

# Pinos escolhidos (ESP32-S3-DevKitC-1 N16R8 / N8R8):
#   ADC1 (GPIO 1 a 10) para os analógicos: o ADC2 briga com o rádio e o ADC1 não.
#   Fora: 0, 3, 45, 46 (amarração do boot), 19/20 (USB), 43/44 (Serial do monitor),
#   35/36/37 (PSRAM octal das placas R8), 38/48 (LED RGB da placa, conforme a versão).
#   Reserva para crescer: 3, 8, 9 (ADC1: mais 2 ou 3 TCRT5000) e 38/48.
PERIFERICOS = [
    dict(id="tb", nome="Ponte H TB6612FNG", pinos=[
        ("PWMA", "11", "PWM do motor esquerdo (20 kHz)"),
        ("AIN1", "12", "sentido do motor esquerdo"),
        ("AIN2", "13", "sentido do motor esquerdo"),
        ("PWMB", "14", "PWM do motor direito (20 kHz)"),
        ("BIN1", "21", "sentido do motor direito"),
        ("BIN2", "47", "sentido do motor direito"),
        ("STBY", "3V3", "sempre ligada"),
        ("VCC", "3V3"),
        ("VM", "VMOT"),
        ("GND", "GND"),
        ("AO1 / AO2", "@motor N20 esquerdo"),
        ("BO1 / BO2", "@motor N20 direito"),
    ]),
    dict(id="ir", nome="5x TCRT5000 (saída AO)", pinos=[
        ("AO 1", "1", "ponta esquerda"),
        ("AO 2", "2"),
        ("AO 3", "4", "centro"),
        ("AO 4", "5"),
        ("AO 5", "6", "ponta direita"),
        ("VCC (x5)", "3V3", "nunca 5 V"),
        ("GND (x5)", "GND"),
        ("DO (x5)", "—", "não usa (saída digital do LM393)"),
    ]),
    dict(id="tcs_e", nome="TCS34725 esquerdo", pinos=[
        ("SDA", "15", "I2C0 (Wire), 0x29"),
        ("SCL", "16"),
        ("VIN", "3V3"),
        ("GND", "GND"),
        ("LED", "—", "solto = LED aceso"),
    ]),
    dict(id="mpu", nome="MPU6050 (GY-521)", pinos=[
        ("SDA", "15", "I2C0 (Wire), 0x68"),
        ("SCL", "16"),
        ("VCC", "3V3"),
        ("GND", "GND"),
    ]),
    dict(id="tcs_d", nome="TCS34725 direito", pinos=[
        ("SDA", "17", "I2C1 (Wire1), 0x29"),
        ("SCL", "18"),
        ("VIN", "3V3"),
        ("GND", "GND"),
        ("LED", "—", "solto = LED aceso"),
    ]),
    dict(id="us_f", nome="HC-SR04 frente", pinos=[
        ("TRIG", "39"),
        ("ECHO", "40", "", "1k/2k2"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="us_l", nome="HC-SR04 lado direito", pinos=[
        ("TRIG", "41"),
        ("ECHO", "42", "", "1k/2k2"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="vbat", nome="Divisor da bateria dos motores", pinos=[
        ("meio do divisor", "7", "47k do BAT, 10k ao GND", "47k/10k"),
    ]),
    dict(id="botao", nome="Botão INICIAR", pinos=[
        ("terminal 1", "10", "INPUT_PULLUP"),
        ("terminal 2", "GND"),
    ]),
]
PINOS_ALIMENTACAO_USADOS = ["5V", "3V3", "GND"]
REDES_USADAS = ["VMOT", "5V", "3V3", "GND"]
DESCRICAO_REDES = {
    "VMOT": "bateria 3S dos motores depois da chave (9,0 a 12,6 V)",
    "5V": "saída do regulador (bateria 2S da eletrônica) no pino 5V do ESP32-S3",
    "3V3": "pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)",
    "GND": "terra comum: o negativo das DUAS baterias ligado junto",
}
NOTAS_ESQUEMA = [
    "GND comum: o negativo da bateria 3S (motores) e o da 2S (eletrônica) vão no mesmo GND. Sem isso a TB6612 não "
    "enxerga os sinais do ESP32-S3 e os motores não andam (ou andam sozinhos).",
    "Uma chave só (regra p. 14): use uma chave de 2 polos (DPDT, 6 terminais). Um polo corta o + da 3S e o outro o "
    "+ da 2S, com uma alavanca só.",
    "TB6612 no modo padrão: AIN1/AIN2 dão o sentido e o PWM vai no PWMA. Com PWMA baixo a ponte freia (freio "
    "curto), então a velocidade fica proporcional ao duty. STBY e VCC no 3,3 V.",
    "ECHO do HC-SR04 sai com 5 V e o ESP32-S3 aguenta 3,6 V: divisor 1 kΩ em série + 2,2 kΩ para o GND = 3,4 V.",
    "Bateria dos motores no GPIO 7: 47 kΩ do + da 3S + 10 kΩ ao GND. Cheia (12,6 V) dá 2,21 V no pino. Serve para "
    "o código compensar a velocidade quando a bateria cai. Opcional: sem ele o código assume 11,1 V.",
    "TCRT5000 e sensores I2C no 3,3 V: com 5 V a saída analógica passa de 3,3 V e pode danificar o ADC.",
    "Os 2 TCS34725 têm o mesmo endereço (0x29): um em cada barramento I2C (Wire e Wire1). O MPU6050 (0x68) "
    "divide o barramento do TCS esquerdo.",
    "Nada nos GPIO 0, 3, 45 e 46: eles decidem o modo de boot. GPIO 19/20 são o USB e 43/44 a Serial.",
]

ALIMENTACAO_NOS = [
    dict(id="bat_m", titulo="3x 18650 em série (3S)", cor="#7b2cbf",
         linhas=["só para os motores", "11,1 V nominal · 12,6 V cheia", "9,0 V vazia"]),
    dict(id="bat_l", titulo="2x 18650 em série (2S)", cor="#5f3dc4",
         linhas=["só para a eletrônica", "7,4 V nominal · 8,4 V cheia", "6,0 V vazia"]),
    dict(id="chave", titulo="Chave DPDT (2 polos)", cor="#7b2cbf",
         linhas=["1 alavanca corta as 2 baterias", "regra: no máximo 1 chave (p. 14)"]),
    dict(id="tb", titulo="TB6612FNG (VM)", cor="#7b2cbf",
         linhas=["VM até 13,5 V (15 V absoluto)", "N20 de 12 V: PWM máx. 95 %", "com a 3S cheia"]),
    dict(id="motores", titulo="2 motores N20 12 V 200 rpm", cor="#e8590c",
         linhas=["~60 mA em vazio (CONFERIR)", "~0,8 A travado (estimativa)"]),
    dict(id="reg", titulo="Regulador 5 V", cor="#e03131",
         linhas=["step-down (LM2596/MP1584): melhor", "7805 linear não: cai abaixo de 7 V", "ajuste 5,0 V antes de ligar"]),
    dict(id="esp", titulo="ESP32-S3 (pino 5V)", cor="#e03131", linhas=["~100 mA sem rádio", "regulador 3,3 V da placa"]),
    dict(id="us", titulo="2 HC-SR04", cor="#e03131", linhas=["15 mA cada"]),
    dict(id="s33", titulo="Sensores no 3,3 V", cor="#f08c00",
         linhas=["5 TCRT5000 ~65 mA", "2 TCS34725 ~25 mA · MPU 4 mA", "lógica TB6612 ~2 mA"]),
]
ALIMENTACAO_ARESTAS = [
    ("bat_m", "chave", "BAT 3S", "#7b2cbf"),
    ("bat_l", "chave", "BAT 2S", "#5f3dc4"),
    ("chave", "tb", "11,1 V", "#7b2cbf"),
    ("tb", "motores", "PWM", "#e8590c"),
    ("chave", "reg", "7,4 V", "#5f3dc4"),
    ("reg", "esp", "5 V", "#e03131"),
    ("reg", "us", "5 V", "#e03131"),
    ("esp", "s33", "3,3 V", "#f08c00"),
]

# Placa ilhada 7 x 9 cm (24 x 30 furos), vista de cima, frente do robô para cima.
# O ESP32-S3-DevKitC-1 tem as fileiras a 22,86 mm (9 furos) e 22 pinos por lado.
_ESQ_S3 = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10",
           "11", "12", "13", "14", "5V", "GND"]
_DIR_S3 = ["GND", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48",
           "47", "21", "20", "19", "GND", "GND"]
PLACA_ILHADA = dict(
    titulo="Robô 5: placa ilhada 7 x 9 cm (vista de cima, frente do robô para cima)",
    subtitulo="ESP32-S3 e TB6612 em barras fêmea (saem para trocar); fios dos sensores pela barra macho de cima.",
    colunas=24, linhas=30,
    itens=[
        dict(tipo="barra", nome="Conectores macho dos sensores (borda da frente)", c=0, l=0, n=24, dir="h",
             cor="#495057",
             rotulos=["IR1", "IR2", "IR3", "IR4", "IR5", "3V3", "GND", "SDA0", "SCL0", "SDA1", "SCL1", "3V3", "GND",
                      "TRf", "ECf", "TRl", "ECl", "5V", "GND", "BT", "GND", "VB", "-", "-"]),
        dict(tipo="modulo", nome="ESP32-S3 (USB para trás)", c0=0, l0=6, c1=11, l1=29,
             cor="#1f2328"),
        dict(tipo="barra", nome="Barras fêmea 1x22 (ESP32-S3)", c=1, l=7, n=22, dir="v", cor="#343a40",
             rotulos=_ESQ_S3, lado_rotulo="direita"),
        dict(tipo="barra", c=10, l=7, n=22, dir="v", cor="#343a40", rotulos=_DIR_S3, lado_rotulo="esquerda"),
        dict(tipo="modulo", nome="TB6612FNG", c0=13, l0=2, c1=23, l1=11, cor="#b3261e"),
        dict(tipo="barra", nome="Barras fêmea 1x8 (TB6612)", c=14, l=3, n=8, dir="v", cor="#7d1a14",
             rotulos=["PWMA", "AIN2", "AIN1", "STBY", "BIN1", "BIN2", "PWMB", "GND"], lado_rotulo="direita"),
        dict(tipo="barra", c=21, l=3, n=8, dir="v", cor="#7d1a14",
             rotulos=["VM", "VCC", "GND", "AO1", "AO2", "BO2", "BO1", "GND"], lado_rotulo="esquerda"),
        dict(tipo="modulo", nome="MPU6050", c0=14, l0=13, c1=22, l1=18, cor="#1d5fa6"),
        dict(tipo="barra", nome="MPU6050 (VCC GND SCL SDA)", c=15, l=17, n=4, dir="h", cor="#343a40",
             rotulos=["VCC", "GND", "SCL", "SDA"]),
        dict(tipo="resistor", rotulo="1k", c0=13, l0=20, c1=17, l1=20),
        dict(tipo="resistor", rotulo="2k2", c0=13, l0=22, c1=17, l1=22),
        dict(tipo="resistor", rotulo="1k", c0=18, l0=20, c1=22, l1=20),
        dict(tipo="resistor", rotulo="2k2", c0=18, l0=22, c1=22, l1=22),
        dict(tipo="resistor", rotulo="47k", c0=13, l0=24, c1=17, l1=24),
        dict(tipo="resistor", rotulo="10k", c0=13, l0=26, c1=17, l1=26),
        dict(tipo="borne", nome="Borne do 5 V do regulador", c=19, l=24, n=2, dir="h", cor="#e03131",
             rotulos=["5V", "GND"]),
        dict(tipo="borne", nome="Borne da bateria dos motores (VM)", c=19, l=26, n=2, dir="h", cor="#7b2cbf",
             rotulos=["VM", "GND"]),
        dict(tipo="borne", nome="Borne dos motores", c=19, l=28, n=4, dir="h", cor="#e8590c",
             rotulos=["AO1", "AO2", "BO1", "BO2"]),
    ],
    notas=[
        "Solde primeiro as barras fêmea e confira com o ESP32-S3 e a TB6612 encaixados antes de soldar os fios por baixo.",
        "Os GND das duas baterias se encontram aqui, no borne VM/GND: é o GND comum.",
        "O regulador fica fora da placa (no chassi, ao lado): só os fios de 5 V e GND chegam no borne.",
        "As ligações pino a pino estão em PINOS.md. Fio 26 AWG para sinal e 22 AWG para bateria e motores.",
        "Se não tiver placa ilhada ainda: para os primeiros testes na bancada, protoboard e jumpers servem; no robô "
        "andando, jumper solta.",
    ],
)

# (grupo, item, quantidade, origem, preço unitário estimado, observação)
# origem: "tem" = ele já tem; "conferir" = provavelmente já tem, confira; "comprar"; "opcional"
MATERIAIS = [
    ("Controle", "ESP32-S3-DevKitC-1 (N16R8 ou N8R8)", 1, "tem", None,
     "fileiras a 22,86 mm; outra placa S3 serve, mas mude os pinos e o berço"),
    ("Controle", "Placa ilhada 7 x 9 cm", 1, "comprar", 6.0, "ou protoboard só para a bancada"),
    ("Controle", "Barra de pinos fêmea 1x40", 2, "comprar", 3.0, "para ESP32-S3 (2x22) e TB6612 (2x8)"),
    ("Controle", "Barra de pinos macho 1x40", 1, "comprar", 2.0, "conectores dos sensores na placa"),
    ("Controle", "Borne KF301 2 vias", 4, "comprar", 1.5, "5 V, bateria dos motores, motores"),
    ("Tração", "Micromotor N20 12 V 200 rpm", 2, "tem", None, "dados elétricos do anúncio: CONFERIR (ver CALCULOS.md)"),
    ("Tração", "Roda 43 mm para N20 (furo D 3 mm)", 2, "conferir", 12.0,
     "o chassi foi feito para 43 x 19 mm; outra roda: mude R_RODA no gerador"),
    ("Tração", "Ponte H TB6612FNG", 1, "tem", None, "1,2 A por canal, 3,2 A de pico"),
    ("Tração", "Roda boba: rodízio giratório de 1\" (o dos kits de chassi 2WD)", 1, "tem", None,
     "apoio da frente, em cima da ponta da base com o calço R5-10. MEDIR altura, furos e desvio do garfo "
     "antes de imprimir (3d/LEIA-ME.md)"),
    ("Sensores", "Módulo TCRT5000 com saída AO", 5, "tem", None, "placa 32 x 14 mm: MEDIR antes de imprimir o berço"),
    ("Sensores", "Sensor de cor TCS34725", 2, "tem", None, "esquerdo e direito, um em cada I2C"),
    ("Sensores", "MPU6050 (GY-521)", 1, "tem", None, "giro para virar 90° e 180° certinho e andar reto no gap"),
    ("Sensores", "Ultrassom HC-SR04", 2, "tem", None, "frente (obstáculo) e lado direito (contornar)"),
    ("Energia", "Bateria 18650 Li-ion", 5, "conferir", 25.0, "3 para os motores + 2 para a eletrônica; todas iguais"),
    ("Energia", "Suporte 3x 18650 lado a lado (3S)", 1, "conferir", 12.0, "77 x 60 x 21 mm: CONFERIR"),
    ("Energia", "Suporte 2x 18650 lado a lado (2S)", 1, "conferir", 9.0, "77 x 41 x 21 mm: CONFERIR"),
    ("Energia", "Regulador 5 V (step-down LM2596 ou MP1584)", 1, "tem", None,
     "step-down; um 7805 linear NÃO serve com 2S (precisa de 7 V na entrada): ver CALCULOS.md"),
    ("Energia", "Chave liga/desliga de 2 polos (DPDT), ex. KCD1 6 terminais", 1, "comprar", 4.0,
     "a regra deixa no máximo UMA chave de energia (p. 14): a de 2 polos corta as duas baterias com uma alavanca"),
    ("Energia", "Carregador de 18650", 1, "conferir", 35.0, "as células saem do suporte para carregar"),
    ("Passivos", "Resistor 1 kΩ", 2, "comprar", 0.1, "divisores dos ECHO"),
    ("Passivos", "Resistor 2,2 kΩ", 2, "comprar", 0.1, "divisores dos ECHO"),
    ("Passivos", "Resistor 47 kΩ", 1, "comprar", 0.1, "divisor da bateria dos motores (opcional)"),
    ("Passivos", "Resistor 10 kΩ", 1, "comprar", 0.1, "divisor da bateria dos motores (opcional)"),
    ("Interface", "Botão de pulso de painel 16 mm", 1, "comprar", 6.0,
     "obrigatório (botão único de iniciar, p. 14); um botão táctil grande também serve"),
    ("Fiação", "Fio 26 AWG (sinal) e 22 AWG (potência)", 1, "conferir", None, ""),
    ("Fixação", "Parafuso M3 cabeça panela (8, 10 e 12 mm)", 28, "comprar", 0.3,
     "16 x 8 mm (colunas embaixo e as de trás em cima, placa ilhada, suporte do lado, roda boba), 8 x 10 mm "
     "(presilhas, ultrassom da frente, alça), 4 x 12 mm (bloco). NENHUM vai nos sensores"),
    ("Fixação", "Parafuso M3 x 8 cabeça chata (escareada)", 2, "comprar", 0.3,
     "topo das colunas da frente: fica rente ao tampo, embaixo dos suportes das baterias"),
    ("Fixação", "Arruela lisa M3", 4, "comprar", 0.1,
     "embaixo da cabeça dos parafusos da roda boba: o furo da chapa dela tem 4 a 5 mm"),
    ("Fixação", "Fita dupla-face de espuma ou velcro", 1, "conferir", 0.0,
     "prende os suportes das baterias na bandeja do tampo (a borda da bandeja segura de lado)"),
    ("Impressão", "Filamento PLA", 0.15, "conferir", 100.0, "~150 g no modo econômico (preço por kg)"),
    ("Opcional (depois)", "Capacitor eletrolítico 470 µF 25 V", 1, "opcional", 1.5,
     "no VM da TB6612, se o ESP32 reiniciar quando os motores arrancam (com baterias separadas, difícil)"),
    ("Opcional (depois)", "Multiplexador I2C TCA9548A", 1, "opcional", 25.0,
     "para um 3º TCS34725 (cor do triângulo no resgate) sem trocar pinos"),
    ("Opcional (depois)", "Par de rodas 60 a 70 mm para eixo D de 3 mm", 1, "opcional", None,
     "só se a arena tiver lombada de borda reta acima de 6 mm: a de 43 mm sobe degrau reto até ~6 mm "
     "(com μ = 1); a de 70 mm, até ~10. Mude R_RODA no gerador e refaça a rampa no CALCULOS"),
]

CALC = dict(
    # N20 12 V 200 rpm genérico: o anúncio não traz tudo. Estimativa no meio do que se acha:
    # Servocity "Premium N20 150:1 12 V" (175 rpm, 70 mA em vazio, 1,6 A e 27 oz.in = 1,94 kgf.cm
    # travado) e os genéricos de 12 V (0,3 a 0,6 A travado). MEDIR: corrente em vazio e rpm a 12 V.
    motor=dict(nome="N20 12 V 200 rpm", n=2, v_nom=12.0, rpm_vazio=200.0, torque_trav_kgfcm=2.0, i_vazio=0.06,
               i_trav=0.8, fonte="estimativa (anúncio genérico + Servocity N20 150:1 12 V): CONFERIR"),
    roda_mm=43.0,
    driver=dict(nome="TB6612FNG", tipo="mosfet", r_on=0.5, i_canal_a=1.2,
                fonte="Toshiba TB6612FNG: 0,5 Ω (alto + baixo), 1,2 A contínuo, 3,2 A pico"),
    motores_por_canal=1,
    bateria=dict(nome="3x 18650 (3S, motores)", v_cheia=12.6, v_nom=11.1, v_vazia=9.0, mah=2000.0),
    bateria_logica=dict(nome="2x 18650 (2S, eletrônica)", v_cheia=8.4, v_nom=7.4, v_vazia=6.0, mah=2000.0),
    divisor_bat=(47.0, 10.0),
    carga_5v_ma=[("ESP32-S3 pelo pino 5V (inclui o 3,3 V)", 220), ("2 HC-SR04", 30)],
    pico_5v_ma=[],
    carga_3v3_ma=[("ESP32-S3 sem Wi-Fi", 100), ("5 TCRT5000 a 3,3 V", 65), ("2 TCS34725 com LED", 25), ("MPU6050", 4),
                  ("lógica TB6612", 2)],
    regulador_5v=dict(nome="step-down 5 V (LM2596 ou MP1584)", tipo="buck", eficiencia=0.85),
    # 2 rodas + roda boba. Mesmo referencial do CAD: eixo em y = 0. A rodinha encosta em
    # y = 81 andando para a frente (eixo de giro em 90, desvio de 9). Ela rola: a resistência
    # é ~0,05 da carga (rodinha de nylon de 25 mm no MDF, estimativa), não o atrito de um
    # patim que arrasta (aço no MDF, μ ~0,3, em y = 82 na versão --patim).
    # y_tras = ponta de trás da placa base (não tem apoio atrás: se a conta disser que ela
    # encosta, o robô empina).
    patim=dict(nome="roda boba", y_eixo=0.0, y_frente=81.0, y_tras=-55.0, mu_patim=0.05),
)
