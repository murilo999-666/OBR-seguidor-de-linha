# Pinos do Robô 2 - Intermediário

Placa: **ESP32 DevKit V1 (30 pinos)**. Arquivo gerado a partir de `especificacao.py` (mude lá e rode `05-comum/gerar_documentos.py`).

Desenho: [esquema_ligacoes.svg](esquema_ligacoes.svg) · alimentação: [alimentacao.svg](alimentacao.svg)

## Por pino da placa

| Pino da placa | Componente | Pino do componente | Observação |
|---|---|---|---|
| GPIO VP/36 | 5x TCRT5000 (saída AO) | AO 1 | ponta esquerda |
| GPIO VN/39 | 5x TCRT5000 (saída AO) | AO 2 |  |
| GPIO 34 | 5x TCRT5000 (saída AO) | AO 3 | centro |
| GPIO 35 | 5x TCRT5000 (saída AO) | AO 4 |  |
| GPIO 32 | 5x TCRT5000 (saída AO) | AO 5 | ponta direita |
| GPIO 33 | Microchave (bola na garra) | NA | INPUT_PULLUP |
| GPIO 25 | Ponte H TB6612FNG | AIN1 | motor esq. (PWM) |
| GPIO 26 | Ponte H TB6612FNG | AIN2 | motor esq. (PWM) |
| GPIO 27 | Ponte H TB6612FNG | BIN1 | motor dir. (PWM) |
| GPIO 14 | TCS34725 direito | SCL |  |
| GPIO 12 | Contatos de cobre (vítima viva) | tira do mordente fixo | pull-up só depois do boot |
| GPIO 13 | Ponte H TB6612FNG | BIN2 | motor dir. (PWM) |
| GPIO 23 | HC-SR04 frente | TRIG |  |
| GPIO 22 | MPU6050 (GY-521) | SCL |  |
| GPIO 22 | TCS34725 esquerdo | SCL |  |
| GPIO 21 | MPU6050 (GY-521) | SDA | I2C0, 0x68 |
| GPIO 21 | TCS34725 esquerdo | SDA | I2C0, 0x29 |
| GPIO 19 | HC-SR04 frente | ECHO | divisor 1k/2k2 |
| GPIO 18 | HC-SR04 lado direito | TRIG |  |
| GPIO 5 | TCS34725 direito | SDA | I2C1 (Wire1), 0x29 |
| GPIO TX2/17 | Servo da pinça (SG90) | sinal |  |
| GPIO RX2/16 | Servo do braço (MG90S) | sinal |  |
| GPIO 4 | HC-SR04 lado direito | ECHO | divisor 1k/2k2 |
| GPIO 2 | Buzzer ativo 5 V + transistor BC337 | base do BC337 | 1 kΩ em série; junto com o LED azul |
| GPIO 15 | Botão INICIAR (16 mm) | terminal 1 | INPUT_PULLUP |

Pinos livres: TX0/1, RX0/3.

## Alimentação de cada componente

| Componente | Pino | Liga em |
|---|---|---|
| Ponte H TB6612FNG | PWMA, PWMB | 3,3V (pino 3V3 do ESP32 (sensores)) |
| Ponte H TB6612FNG | STBY | 3,3V (pino 3V3 do ESP32 (sensores)) |
| Ponte H TB6612FNG | VCC | 3,3V (pino 3V3 do ESP32 (sensores)) |
| Ponte H TB6612FNG | VM | BAT (bateria 2S depois da chave) |
| Ponte H TB6612FNG | GND | GND (terra comum) |
| Ponte H TB6612FNG | AO1 / AO2 | motor N20 esquerdo |
| Ponte H TB6612FNG | BO1 / BO2 | motor N20 direito |
| 5x TCRT5000 (saída AO) | VCC (x5) | 3,3V (pino 3V3 do ESP32 (sensores)) |
| 5x TCRT5000 (saída AO) | GND (x5) | GND (terra comum) |
| MPU6050 (GY-521) | VCC | 3,3V (pino 3V3 do ESP32 (sensores)) |
| MPU6050 (GY-521) | GND | GND (terra comum) |
| TCS34725 esquerdo | VIN | 3,3V (pino 3V3 do ESP32 (sensores)) |
| TCS34725 esquerdo | GND | GND (terra comum) |
| TCS34725 direito | VIN | 3,3V (pino 3V3 do ESP32 (sensores)) |
| TCS34725 direito | GND | GND (terra comum) |
| HC-SR04 frente | VCC | 5V (saída do step-down (ESP32 VIN e servos)) |
| HC-SR04 frente | GND | GND (terra comum) |
| HC-SR04 lado direito | VCC | 5V (saída do step-down (ESP32 VIN e servos)) |
| HC-SR04 lado direito | GND | GND (terra comum) |
| Servo do braço (MG90S) | V+ | 5V (saída do step-down (ESP32 VIN e servos)) |
| Servo do braço (MG90S) | GND | GND (terra comum) |
| Servo da pinça (SG90) | V+ | 5V (saída do step-down (ESP32 VIN e servos)) |
| Servo da pinça (SG90) | GND | GND (terra comum) |
| Microchave (bola na garra) | COM | GND (terra comum) |
| Contatos de cobre (vítima viva) | tira do mordente móvel | GND (terra comum) |
| Botão INICIAR (16 mm) | terminal 2 | GND (terra comum) |
| Buzzer ativo 5 V + transistor BC337 | + do buzzer | 5V (saída do step-down (ESP32 VIN e servos)) |
| Buzzer ativo 5 V + transistor BC337 | emissor do BC337 | GND (terra comum) |

## Cuidados

- TB6612 com PWM nos pinos IN: PWMA, PWMB e STBY no 3,3 V (economiza 3 pinos). As entradas têm pull-down interno: motor parado no boot.
- ECHO do HC-SR04 sai com 5 V e o ESP32 aguenta 3,6 V: divisor 1 kΩ em série + 2,2 kΩ para o GND = 3,4 V.
- TCRT5000 e sensores I2C no 3,3 V: com 5 V a saída analógica passa de 3,3 V e pode danificar o ADC.
- GPIO 12 decide a tensão da flash no boot (precisa estar em 0): o contato de cobre só puxa para o GND. Nunca ponha pull-up externo nele.
- GPIO 34, 35, 36 e 39 só leem e não têm pull-up: por isso ficaram com os sensores analógicos.
- Os 2 TCS34725 têm o mesmo endereço (0x29): um em cada barramento I2C do ESP32 (Wire e Wire1).
- Sem pino sobrando para medir a bateria: se precisar, troque a microchave (33) por um divisor 22 kΩ/10 kΩ.
- Buzzer de 5 V pelo transistor BC337: direto no pino de 3,3 V ele apita fraco (ou nem apita) e puxa ~20 mA do pino.
