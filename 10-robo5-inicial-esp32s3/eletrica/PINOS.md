# Pinos do Robô 5 - Inicial

Placa: **ESP32-S3-DevKitC-1**. Arquivo gerado a partir de `especificacao.py` (mude lá e rode `05-comum/gerar_documentos.py`).

Desenho: [esquema_ligacoes.svg](esquema_ligacoes.svg) · alimentação: [alimentacao.svg](alimentacao.svg)

## Por pino da placa

| Pino da placa | Componente | Pino do componente | Observação |
|---|---|---|---|
| GPIO 4 | 5x TCRT5000 (saída AO) | AO 3 | centro |
| GPIO 5 | 5x TCRT5000 (saída AO) | AO 4 |  |
| GPIO 6 | 5x TCRT5000 (saída AO) | AO 5 | ponta direita |
| GPIO 7 | Divisor da bateria dos motores | meio do divisor | 47k do BAT, 10k ao GND · divisor 47k/10k |
| GPIO 15 | TCS34725 esquerdo | SDA | I2C0 (Wire), 0x29 |
| GPIO 15 | MPU6050 (GY-521) | SDA | I2C0 (Wire), 0x68 |
| GPIO 16 | TCS34725 esquerdo | SCL |  |
| GPIO 16 | MPU6050 (GY-521) | SCL |  |
| GPIO 17 | TCS34725 direito | SDA | I2C1 (Wire1), 0x29 |
| GPIO 18 | TCS34725 direito | SCL |  |
| GPIO 10 | Botão INICIAR | terminal 1 | INPUT_PULLUP |
| GPIO 11 | Ponte H TB6612FNG | PWMA | PWM do motor esquerdo (20 kHz) |
| GPIO 12 | Ponte H TB6612FNG | AIN1 | sentido do motor esquerdo |
| GPIO 13 | Ponte H TB6612FNG | AIN2 | sentido do motor esquerdo |
| GPIO 14 | Ponte H TB6612FNG | PWMB | PWM do motor direito (20 kHz) |
| GPIO 1 | 5x TCRT5000 (saída AO) | AO 1 | ponta esquerda |
| GPIO 2 | 5x TCRT5000 (saída AO) | AO 2 |  |
| GPIO 42 | HC-SR04 lado direito | ECHO | divisor 1k/2k2 |
| GPIO 41 | HC-SR04 lado direito | TRIG |  |
| GPIO 40 | HC-SR04 frente | ECHO | divisor 1k/2k2 |
| GPIO 39 | HC-SR04 frente | TRIG |  |
| GPIO 47 | Ponte H TB6612FNG | BIN2 | sentido do motor direito |
| GPIO 21 | Ponte H TB6612FNG | BIN1 | sentido do motor direito |

Pinos livres: 8, 9.

Sobram também, mas com dono (evite): 3 (boot), 46 (boot), TX/43 (Serial), RX/44 (Serial), 38 (LED RGB em algumas versões), 37 (PSRAM octal), 36 (PSRAM octal), 35 (PSRAM octal), 0 (boot), 45 (boot), 48 (LED RGB em algumas versões), 20 (USB), 19 (USB).

## Alimentação de cada componente

| Componente | Pino | Liga em |
|---|---|---|
| Ponte H TB6612FNG | STBY | 3,3V (pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)) |
| Ponte H TB6612FNG | VCC | 3,3V (pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)) |
| Ponte H TB6612FNG | VM | BAT motores (bateria 3S dos motores depois da chave (9,0 a 12,6 V)) |
| Ponte H TB6612FNG | GND | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| Ponte H TB6612FNG | AO1 / AO2 | motor N20 esquerdo |
| Ponte H TB6612FNG | BO1 / BO2 | motor N20 direito |
| 5x TCRT5000 (saída AO) | VCC (x5) | 3,3V (pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)) |
| 5x TCRT5000 (saída AO) | GND (x5) | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| TCS34725 esquerdo | VIN | 3,3V (pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)) |
| TCS34725 esquerdo | GND | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| MPU6050 (GY-521) | VCC | 3,3V (pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)) |
| MPU6050 (GY-521) | GND | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| TCS34725 direito | VIN | 3,3V (pino 3V3 do ESP32-S3 (sensores e lógica da TB6612)) |
| TCS34725 direito | GND | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| HC-SR04 frente | VCC | 5V (saída do regulador (bateria 2S da eletrônica) no pino 5V do ESP32-S3) |
| HC-SR04 frente | GND | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| HC-SR04 lado direito | VCC | 5V (saída do regulador (bateria 2S da eletrônica) no pino 5V do ESP32-S3) |
| HC-SR04 lado direito | GND | GND (terra comum: o negativo das DUAS baterias ligado junto) |
| Botão INICIAR | terminal 2 | GND (terra comum: o negativo das DUAS baterias ligado junto) |

## Cuidados

- GND comum: o negativo da bateria 3S (motores) e o da 2S (eletrônica) vão no mesmo GND. Sem isso a TB6612 não enxerga os sinais do ESP32-S3 e os motores não andam (ou andam sozinhos).
- Uma chave só (regra p. 14): use uma chave de 2 polos (DPDT, 6 terminais). Um polo corta o + da 3S e o outro o + da 2S, com uma alavanca só.
- TB6612 no modo padrão: AIN1/AIN2 dão o sentido e o PWM vai no PWMA. Com PWMA baixo a ponte freia (freio curto), então a velocidade fica proporcional ao duty. STBY e VCC no 3,3 V.
- ECHO do HC-SR04 sai com 5 V e o ESP32-S3 aguenta 3,6 V: divisor 1 kΩ em série + 2,2 kΩ para o GND = 3,4 V.
- Bateria dos motores no GPIO 7: 47 kΩ do + da 3S + 10 kΩ ao GND. Cheia (12,6 V) dá 2,21 V no pino. Serve para o código compensar a velocidade quando a bateria cai. Opcional: sem ele o código assume 11,1 V.
- TCRT5000 e sensores I2C no 3,3 V: com 5 V a saída analógica passa de 3,3 V e pode danificar o ADC.
- Os 2 TCS34725 têm o mesmo endereço (0x29): um em cada barramento I2C (Wire e Wire1). O MPU6050 (0x68) divide o barramento do TCS esquerdo.
- Nada nos GPIO 0, 3, 45 e 46: eles decidem o modo de boot. GPIO 19/20 são o USB e 43/44 a Serial.
