# Pinos do Robô 4 - Visão

Placa: **ESP32-S3-DevKitC-1**. Arquivo gerado a partir de `especificacao.py` (mude lá e rode `05-comum/gerar_documentos.py`).

Desenho: [esquema_ligacoes.svg](esquema_ligacoes.svg) · alimentação: [alimentacao.svg](alimentacao.svg)

## Por pino da placa

| Pino da placa | Componente | Pino do componente | Observação |
|---|---|---|---|
| GPIO 4 | Barra QTR-8A | OUT4 |  |
| GPIO 5 | Barra QTR-8A | OUT5 |  |
| GPIO 6 | Barra QTR-8A | OUT6 |  |
| GPIO 7 | Barra QTR-8A | OUT7 |  |
| GPIO 15 | Multiplexador TCA9548A (0x70) | SDA | I2C0 |
| GPIO 16 | Multiplexador TCA9548A (0x70) | SCL |  |
| GPIO 17 | MPU6050 (GY-521) | SDA | I2C1 sozinho, 0x68 |
| GPIO 18 | MPU6050 (GY-521) | SCL |  |
| GPIO 8 | Barra QTR-8A | OUT8 | ponta direita |
| GPIO 3 | Barra QTR-8A | OUT3 |  |
| GPIO 9 | Contatos de cobre (vítima viva) | tira do mordente direito | INPUT_PULLUP |
| GPIO 10 | Divisor da bateria | meio do divisor | 22k do BAT, 10k ao GND |
| GPIO 11 | TB6612 esquerda (canais juntos) | AIN1+BIN1 | PWM |
| GPIO 12 | TB6612 esquerda (canais juntos) | AIN2+BIN2 | PWM |
| GPIO 13 | TB6612 direita (canais juntos) | AIN1+BIN1 | PWM |
| GPIO 14 | TB6612 direita (canais juntos) | AIN2+BIN2 | PWM |
| GPIO 1 | Barra QTR-8A | OUT1 | ponta esquerda |
| GPIO 2 | Barra QTR-8A | OUT2 |  |
| GPIO 41 | Microchave (bola na garra) | NA | INPUT_PULLUP |
| GPIO 40 | Servo da pinça (SG90) | sinal |  |
| GPIO 39 | Servo do braço (MG90S) | sinal |  |
| GPIO 45 | Buzzer ativo 5 V + transistor BC337 | base do BC337 | 1 kΩ em série; fica em 0 no boot |
| GPIO 48 | Botão INICIAR (16 mm) | terminal 1 | INPUT_PULLUP |
| GPIO 47 | HC-SR04 frente | ECHO | divisor 1k/2k2 |
| GPIO 21 | HC-SR04 frente | TRIG |  |

Pinos livres: 46, TX/43, RX/44, 42, 38, 37, 36, 35, 0, 20, 19.

## Alimentação de cada componente

| Componente | Pino | Liga em |
|---|---|---|
| Barra QTR-8A | VCC | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| Barra QTR-8A | LEDON | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| Barra QTR-8A | GND | GND (terra comum) |
| TB6612 esquerda (canais juntos) | PWMA+PWMB, STBY | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| TB6612 esquerda (canais juntos) | VCC | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| TB6612 esquerda (canais juntos) | VM | BAT (LiPo 2S depois da chave) |
| TB6612 esquerda (canais juntos) | GND | GND (terra comum) |
| TB6612 esquerda (canais juntos) | AO1+BO1 / AO2+BO2 | 2 N20 esquerdos |
| TB6612 direita (canais juntos) | PWMA+PWMB, STBY | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| TB6612 direita (canais juntos) | VCC | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| TB6612 direita (canais juntos) | VM | BAT (LiPo 2S depois da chave) |
| TB6612 direita (canais juntos) | GND | GND (terra comum) |
| TB6612 direita (canais juntos) | AO1+BO1 / AO2+BO2 | 2 N20 direitos |
| Multiplexador TCA9548A (0x70) | VIN | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| Multiplexador TCA9548A (0x70) | GND | GND (terra comum) |
| Multiplexador TCA9548A (0x70) | canal 0 | TCS34725 chão esquerdo |
| Multiplexador TCA9548A (0x70) | canal 1 | TCS34725 chão direito |
| Multiplexador TCA9548A (0x70) | canal 2 | TCS34725 frente (triângulo) |
| Multiplexador TCA9548A (0x70) | canal 3 | VL53L0X frente (vítima) |
| Multiplexador TCA9548A (0x70) | canal 4 | VL53L0X lado (parede) |
| MPU6050 (GY-521) | VCC | 3,3V (pino 3V3 do ESP32-S3 (sensores)) |
| MPU6050 (GY-521) | GND | GND (terra comum) |
| HC-SR04 frente | VCC | 5V (step-down 1 (HC-SR04). O S3 é alimentado pelo USB do Pi) |
| HC-SR04 frente | GND | GND (terra comum) |
| Servo do braço (MG90S) | V+ | 5V servos (mesmo step-down, fio grosso até os servos) |
| Servo do braço (MG90S) | GND | GND (terra comum) |
| Servo da pinça (SG90) | V+ | 5V servos (mesmo step-down, fio grosso até os servos) |
| Servo da pinça (SG90) | GND | GND (terra comum) |
| Microchave (bola na garra) | COM | GND (terra comum) |
| Contatos de cobre (vítima viva) | tira do mordente esquerdo | GND (terra comum) |
| Botão INICIAR (16 mm) | terminal 2 | GND (terra comum) |
| Buzzer ativo 5 V + transistor BC337 | + do buzzer | 5V (step-down 1 (HC-SR04). O S3 é alimentado pelo USB do Pi) |
| Buzzer ativo 5 V + transistor BC337 | emissor do BC337 | GND (terra comum) |

## Cuidados

- NÃO ligue o step-down no pino 5V do ESP32-S3: ele já recebe 5 V pelo cabo USB do Pi. Duas fontes juntas brigam.
- O cabo USB (Pi -> conector 'UART' do S3) leva energia, os comandos e serve para gravar o ESP32 pelo próprio Pi.
- Cada TB6612 comanda um lado com os 2 canais em paralelo (AIN1+BIN1, AIN2+BIN2, AO1+BO1, AO2+BO2): até 2,4 A por lado.
- 5 sensores I2C têm o mesmo endereço (0x29): ficam atrás do TCA9548A. O MPU6050 fica sozinho no segundo I2C (giro rápido).
- GPIO 35, 36 e 37 são da PSRAM (placa N16R8): não usar. GPIO 19 e 20 são o USB nativo: grave pelo conector 'UART'.
- LED RGB da placa: GPIO 38 (v1.1) ou 48 (v1.0 e vários clones). Se o seu for no 48, passe o botão para o GPIO 42.
- QTR-8A e sensores no 3,3 V. ECHO com divisor 1 kΩ/2,2 kΩ (5 V vira 3,4 V). Bateria: 22 kΩ/10 kΩ (8,4 V vira 2,6 V).
- Buzzer de 5 V pelo transistor BC337 (base no GPIO 45 por 1 kΩ): direto no pino de 3,3 V ele apita fraco (ou nem apita) e puxa ~20 mA do pino.
