# Pinos do Robô 1 - Garantia

Placa: **Arduino Uno R3**. Arquivo gerado a partir de `especificacao.py` (mude lá e rode `05-comum/gerar_documentos.py`).

Desenho: [esquema_ligacoes.svg](esquema_ligacoes.svg) · alimentação: [alimentacao.svg](alimentacao.svg)

## Por pino da placa

| Pino da placa | Componente | Pino do componente | Observação |
|---|---|---|---|
| A0 | 4x TCRT5000 (saída AO) | AO 1 | ponta esquerda |
| A1 | 4x TCRT5000 (saída AO) | AO 2 | meio esquerda |
| A2 | 4x TCRT5000 (saída AO) | AO 3 | meio direita |
| A3 | 4x TCRT5000 (saída AO) | AO 4 | ponta direita |
| A4/SDA | MPU6050 (GY-521) | SDA | I2C 0x68 |
| A5/SCL | MPU6050 (GY-521) | SCL |  |
| SCL | TCS34725 esquerdo | SCL |  |
| SDA | TCS34725 esquerdo | SDA | I2C do Uno, 0x29 |
| D13 | Ultrassom HC-SR04 | TRIG |  |
| D12 | Ultrassom HC-SR04 | ECHO |  |
| D11~ | Ponte H L298N | IN4 | motor dir. ré |
| D10~ | Garra (fase 8, opcional) | servo pinça |  |
| D9~ | Garra (fase 8, opcional) | servo braço | Servo.h (Timer1) |
| D8 | TCS34725 direito | SCL | (mesmo endereço 0x29) |
| D7 | TCS34725 direito | SDA | I2C por software |
| D6~ | Ponte H L298N | IN2 | motor esq. ré |
| D5~ | Ponte H L298N | IN1 | motor esq. frente |
| D4 | Buzzer ativo 5 V | + | digitalWrite (sem tone) |
| D3~ | Ponte H L298N | IN3 | motor dir. frente |
| D2 | Botão INICIAR (16 mm) | terminal 1 | INPUT_PULLUP |

Pinos livres: D1/TX, D0/RX.

## Alimentação de cada componente

| Componente | Pino | Liga em |
|---|---|---|
| Ponte H L298N | ENA / ENB | jumpers no lugar |
| Ponte H L298N | 12V | BAT (bateria 2S depois da chave) |
| Ponte H L298N | GND | GND (terra comum de tudo) |
| Ponte H L298N | 5V | não ligar (jumper 5V no lugar) |
| Ponte H L298N | OUT1 / OUT2 | 2 motores esquerdos |
| Ponte H L298N | OUT3 / OUT4 | 2 motores direitos |
| 4x TCRT5000 (saída AO) | VCC (x4) | 5V (5 V do Uno (mini protoboard)) |
| 4x TCRT5000 (saída AO) | GND (x4) | GND (terra comum de tudo) |
| MPU6050 (GY-521) | VCC | 5V (5 V do Uno (mini protoboard)) |
| MPU6050 (GY-521) | GND | GND (terra comum de tudo) |
| TCS34725 esquerdo | VIN | 5V (5 V do Uno (mini protoboard)) |
| TCS34725 esquerdo | GND | GND (terra comum de tudo) |
| TCS34725 esquerdo | LED | solto = LED aceso |
| TCS34725 direito | VIN | 5V (5 V do Uno (mini protoboard)) |
| TCS34725 direito | GND | GND (terra comum de tudo) |
| TCS34725 direito | LED | solto = LED aceso |
| Ultrassom HC-SR04 | VCC | 5V (5 V do Uno (mini protoboard)) |
| Ultrassom HC-SR04 | GND | GND (terra comum de tudo) |
| Botão INICIAR (16 mm) | terminal 2 | GND (terra comum de tudo) |
| Buzzer ativo 5 V | - | GND (terra comum de tudo) |
| Garra (fase 8, opcional) | V+ dos servos | 5V servos (step-down 5 V só dos servos) |
| Garra (fase 8, opcional) | GND | GND (terra comum de tudo) |

## Cuidados

- L298N com os jumpers ENA e ENB NO LUGAR: a velocidade vem do PWM nos pinos IN (economiza 2 pinos do Uno).
- D5/D6 (Timer0) e D3/D11 (Timer2) têm PWM de 976 e 490 Hz: no código, ajuste o Timer2 para 976 Hz (os dois lados iguais).
- Não use tone(): ele usa o Timer2 e bagunça o PWM do motor direito. O buzzer é ativo, liga com digitalWrite.
- A biblioteca Servo usa o Timer1: D9 e D10 perdem o PWM, por isso os motores não estão neles.
- Os 2 TCS34725 têm o mesmo endereço (0x29): um no I2C do Uno, outro em I2C por software (D7/D8).
- TCRT5000: use a saída AO (analógica). A DO depende do trimpot e muda com a luz do ginásio.
