"""Especificação do Robô 1 (fonte única): lista de materiais, ligações pino a
pino, alimentação e dados para as contas.

Os arquivos eletrica/*.svg, eletrica/PINOS.md, LISTA_DE_MATERIAIS.md,
lista_de_materiais.csv e CALCULOS.md são GERADOS a partir daqui por
05-comum/gerar_documentos.py. Mudou um pino? Mude aqui e rode o gerador.
"""

NOME = "Robô 1 - Garantia"
PASTA = "01-robo1-garantia-arduino"
PLACA = "uno"
COR_PLACA = "#00878f"

TITULO_ESQUEMA = "Robô 1 - Garantia: ligações do Arduino Uno"
SUBTITULO_ESQUEMA = ("Arduino Uno R3 + L298N + 4 motores TT + 4 TCRT5000 + 2 TCS34725 + MPU6050 + HC-SR04. "
                     "Cada cor de fio é um componente.")

# Ligações. Cada pino: (nome do pino no componente, destino, nota [, resistor no fio]).
# destino = pino da placa (D5, A0...), rede de alimentação (VBAT, 5V, 5V_S, 3V3, GND)
# ou "@texto" (ligação que não vai na placa: motor, jumper...).
PERIFERICOS = [
    dict(id="l298n", nome="Ponte H L298N", pinos=[
        ("IN1", "D5", "motor esq. frente"),
        ("IN2", "D6", "motor esq. ré"),
        ("IN3", "D3", "motor dir. frente"),
        ("IN4", "D11", "motor dir. ré"),
        ("ENA / ENB", "@jumpers no lugar"),
        ("12V", "VBAT"),
        ("GND", "GND"),
        ("5V", "@não ligar (jumper 5V no lugar)"),
        ("OUT1 / OUT2", "@2 motores esquerdos"),
        ("OUT3 / OUT4", "@2 motores direitos"),
    ]),
    dict(id="ir", nome="4x TCRT5000 (saída AO)", pinos=[
        ("AO 1", "A0", "ponta esquerda"),
        ("AO 2", "A1", "meio esquerda"),
        ("AO 3", "A2", "meio direita"),
        ("AO 4", "A3", "ponta direita"),
        ("VCC (x4)", "5V"),
        ("GND (x4)", "GND"),
    ]),
    dict(id="mpu", nome="MPU6050 (GY-521)", pinos=[
        ("SDA", "A4", "I2C 0x68"),
        ("SCL", "A5"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="tcs_e", nome="TCS34725 esquerdo", pinos=[
        ("SDA", "SDA", "I2C do Uno, 0x29"),
        ("SCL", "SCL"),
        ("VIN", "5V"),
        ("GND", "GND"),
        ("LED", "@solto = LED aceso"),
    ]),
    dict(id="tcs_d", nome="TCS34725 direito", pinos=[
        ("SDA", "D7", "I2C por software"),
        ("SCL", "D8", "(mesmo endereço 0x29)"),
        ("VIN", "5V"),
        ("GND", "GND"),
        ("LED", "@solto = LED aceso"),
    ]),
    dict(id="us", nome="Ultrassom HC-SR04", pinos=[
        ("TRIG", "D13"),
        ("ECHO", "D12"),
        ("VCC", "5V"),
        ("GND", "GND"),
    ]),
    dict(id="botao", nome="Botão INICIAR (16 mm)", pinos=[
        ("terminal 1", "D2", "INPUT_PULLUP"),
        ("terminal 2", "GND"),
    ]),
    dict(id="buzzer", nome="Buzzer ativo 5 V", pinos=[
        ("+", "D4", "digitalWrite (sem tone)"),
        ("-", "GND"),
    ]),
    dict(id="garra", nome="Garra (fase 8, opcional)", pinos=[
        ("servo braço", "D9", "Servo.h (Timer1)"),
        ("servo pinça", "D10"),
        ("V+ dos servos", "5V_S"),
        ("GND", "GND"),
    ]),
]
PINOS_ALIMENTACAO_USADOS = ["VIN", "5V", "GND"]
REDES_USADAS = ["VBAT", "5V", "5V_S", "GND"]
DESCRICAO_REDES = {
    "VBAT": "bateria 2S depois da chave",
    "5V": "5 V do Uno (mini protoboard)",
    "5V_S": "step-down 5 V só dos servos",
    "GND": "terra comum de tudo",
}
NOTAS_ESQUEMA = [
    "L298N com os jumpers ENA e ENB NO LUGAR: a velocidade vem do PWM nos pinos IN (economiza 2 pinos do Uno).",
    "D5/D6 (Timer0) e D3/D11 (Timer2) têm PWM de 976 e 490 Hz: no código, ajuste o Timer2 para 976 Hz (os dois lados iguais).",
    "Não use tone(): ele usa o Timer2 e bagunça o PWM do motor direito. O buzzer é ativo, liga com digitalWrite.",
    "A biblioteca Servo usa o Timer1: D9 e D10 perdem o PWM, por isso os motores não estão neles.",
    "Os 2 TCS34725 têm o mesmo endereço (0x29): um no I2C do Uno, outro em I2C por software (D7/D8).",
    "TCRT5000: use a saída AO (analógica). A DO depende do trimpot e muda com a luz do ginásio.",
]

ALIMENTACAO_NOS = [
    dict(id="bat", titulo="2x 18650 em série (2S)", cor="#7b2cbf",
         linhas=["7,4 V nominal · 8,4 V cheia", "6,0 V vazia (3,0 V por célula)", "suporte 2S + 2 abraçadeiras"]),
    dict(id="chave", titulo="Chave liga/desliga", cor="#7b2cbf", linhas=["no fio + da bateria", "a única chave de energia"]),
    dict(id="l298n", titulo="Ponte H L298N (entrada 12V)", cor="#7b2cbf",
         linhas=["perde ~1,8 V na ponte", "motor vê ~5,6 V com bateria cheia", "jumper 5V no lugar"]),
    dict(id="motores", titulo="4 motores TT", cor="#e8590c",
         linhas=["2 em paralelo em cada canal", "~0,25 A cada, rodando", "1,0-1,5 A cada, travado"]),
    dict(id="uno", titulo="Arduino Uno (pino VIN)", cor="#e03131",
         linhas=["regulador interno de 5 V", "~0,22 A no 5 V -> ~0,75 W a 8,4 V", "esquenta, mas aguenta"]),
    dict(id="sensores", titulo="Barramento 5 V (mini protoboard)", cor="#e03131",
         linhas=["4 TCRT5000 ~80 mA · 2 TCS34725 ~40 mA", "HC-SR04 15 mA · MPU6050 4 mA", "buzzer ~30 mA"]),
    dict(id="buck", titulo="Step-down 5 V (fase 8)", cor="#c2255c", linhas=["só se montar a garra", "ajuste para 5,0 V antes de ligar"]),
    dict(id="servos", titulo="2 servos da garra", cor="#c2255c", linhas=["pico de ~0,7 A cada", "nunca no 5 V do Uno"]),
]
ALIMENTACAO_ARESTAS = [
    ("bat", "chave", "BAT", "#7b2cbf"),
    ("chave", "l298n", "7,4 V", "#7b2cbf"),
    ("chave", "uno", "VIN", "#7b2cbf"),
    ("chave", "buck", "7,4 V", "#c2255c"),
    ("l298n", "motores", "~5,6 V", "#e8590c"),
    ("uno", "sensores", "5 V", "#e03131"),
    ("buck", "servos", "5 V", "#c2255c"),
]

# Lista de materiais: (grupo, item, quantidade, origem, preço unitário estimado em R$ ou None, observação)
# origem: "kit" (kit do governo / escola), "lista" (lista de compras da escola), "comprar", "opcional"
MATERIAIS = [
    ("Controle", "Arduino Uno R3", 1, "kit", None, "com cabo USB"),
    ("Controle", "Mini protoboard 170 furos", 1, "kit", None, "barramento de 5 V e GND no tampo"),
    ("Tração", "Motor TT amarelo 1:48 (3-6 V)", 4, "kit", None, "200 rpm a 6 V, 0,8 kgf.cm travado (Adafruit 3777)"),
    ("Tração", "Roda 65 mm para motor TT", 4, "kit", None, "se a da escola for 68 mm, mude R_RODA no gerador 3D"),
    ("Tração", "Ponte H L298N", 1, "kit", None, "jumpers ENA/ENB e 5V no lugar"),
    ("Sensores", "Módulo TCRT5000 com saída AO (4 pinos)", 4, "kit", None, "o de 3 pinos (só DO) não serve para PID"),
    ("Sensores", "Sensor de cor TCS34725", 2, "kit", 30.0, "se a escola tiver só 1, comprar outro (~R$ 30)"),
    ("Sensores", "Acelerômetro/giroscópio MPU6050 (GY-521)", 1, "kit", None, "rampa, gangorra e giros de 90°"),
    ("Sensores", "Ultrassom HC-SR04", 1, "kit", None, "enxerga obstáculo transparente (laser não)"),
    ("Energia", "Bateria 18650 Li-ion", 2, "lista", None, "de marca; as de '9900 mAh' do anúncio são falsas"),
    ("Energia", "Suporte 2x 18650 (2S)", 1, "kit", None, "lado a lado (77 x 41 mm): CONFERIR"),
    ("Energia", "Carregador de 18650 (2 canais)", 1, "comprar", 35.0, "se a escola ainda não tiver"),
    ("Interface", "Botão de pulso de painel 16 mm", 1, "comprar", 6.0, "o botão INICIAR, bem visível (regra)"),
    ("Interface", "Chave liga/desliga gangorra KCD11", 1, "comprar", 2.0, "furo 13 x 8,5 mm"),
    ("Interface", "Buzzer ativo 5 V (12 mm)", 1, "kit", None, "ativo: apita com digitalWrite"),
    ("Fiação", "Jumpers macho-fêmea e fêmea-fêmea 20 cm", 30, "kit", None, ""),
    ("Fixação", "Parafuso M3 x 8 mm", 20, "comprar", 0.3, "kit de 100 sai ~R$ 15"),
    ("Fixação", "Parafuso M3 x 12 mm (bloco de sensores e L298N)", 7, "comprar", 0.35, ""),
    ("Fixação", "Porca M3 (espaçador da L298N: 2 por furo)", 8, "comprar", 0.15, ""),
    ("Fixação", "Abraçadeira de nylon 2,5 mm", 10, "lista", None, "8 nos motores, 2 na bateria"),
    ("Fixação", "Fita dupla-face de espuma", 1, "kit", None, "MPU6050 e protoboard"),
    ("Impressão", "Filamento PLA", 0.17, "kit", 100.0, "~170 g das peças (preço por kg)"),
    ("Opcional (fase 8, garra)", "Servo SG90 (ou MG90S no braço)", 2, "opcional", 15.0, "garra do Nível 2"),
    ("Opcional (fase 8, garra)", "Step-down 5 V (LM2596 ou similar)", 1, "lista", None, "alimenta só os servos"),
]

# Dados para as contas (CALCULOS.md)
CALC = dict(
    motor=dict(nome="TT 1:48", n=4, v_nom=6.0, rpm_vazio=200.0, torque_trav_kgfcm=0.8, i_vazio=0.15, i_trav=1.2,
               fonte="Adafruit 3777 / DAGU: 200 rpm e 0,8 kgf.cm a 6 V; 1,0 a 1,5 A travado"),
    roda_mm=65.0,
    driver=dict(nome="L298N", tipo="bipolar", queda_v=1.8, i_canal_a=2.0,
                fonte="ST L298: queda total típica ~1,8 V a 1 A (VCEsat alto + baixo)"),
    motores_por_canal=2,
    bateria=dict(nome="2x 18650 (2S)", v_cheia=8.4, v_nom=7.4, v_vazia=6.0, mah=2000.0),
    carga_5v_ma=[("Arduino Uno", 50), ("4x TCRT5000 (LED IR + comparador)", 80), ("2x TCS34725 (com LED)", 40),
                 ("HC-SR04", 15), ("MPU6050", 4), ("buzzer (quando apita)", 30)],
    regulador_5v=dict(nome="regulador do Uno (NCP1117, linear)", tipo="linear"),
)
