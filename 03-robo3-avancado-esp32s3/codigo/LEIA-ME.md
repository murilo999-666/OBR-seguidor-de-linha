# Código do Robô 3 — roteiro (o programa é da equipe)

Esta pasta ainda não tem código, de propósito: o manual da OBR diz que a programação deve ser **fruto do trabalho dos estudantes da equipe** (p. 8 e p. 56) e que códigos parecidos entre equipes podem ser desclassificados. Aqui está o caminho.

## Preparar a Arduino IDE

1. Placas ESP32 da Espressif, versão 3.x (URL `https://espressif.github.io/arduino-esp32/package_esp32_index.json` em Preferências, depois o Gerenciador de placas).
2. Placa: **ESP32S3 Dev Module**, com:
   - Flash Size: **16MB**; PSRAM: **OPI PSRAM** (a placa é N16R8);
   - USB CDC On Boot: **Disabled** (vocês gravam e usam o Serial pelo conector **"UART"**);
   - porta: a COM do conector UART (se o Windows não achar, instale o driver do chip USB-serial da placa: CP210x ou CH343).
3. Bibliotecas:
   - `Adafruit TCS34725`;
   - `VL53L0X` da Pololu (leve) ou `Adafruit_VL53L0X`;
   - uma de MPU6050 que aceite outro barramento (ex.: `MPU6050_light` com `Wire1`);
   - `ESP32Servo`;
   - `QTRSensors` da Pololu (modo analógico) ou a sua própria leitura com `analogRead`;
   - o TCA9548A não precisa de biblioteca: para escolher o canal, `Wire.beginTransmission(0x70); Wire.write(1 << canal); Wire.endTransmission();`.

## Um programa de teste por peça (fase 0)

| Teste | O que mostrar | O que anotar |
|---|---|---|
| `teste_motores` | cada lado para frente e para trás | menor PWM que tira o robô do lugar no chão |
| `teste_qtr` | 8 leituras (0 a 4095) | branco, preto e fita prata |
| `teste_i2c` | varredura dos canais 0 a 7 do TCA e do segundo barramento | 0x29 nos canais 0 a 4, 0x68 no Wire1 |
| `teste_cor` | R, G, B, C dos 3 TCS34725 | chão: branco, preto, verde, vermelho, prata; frente: parede verde e vermelha |
| `teste_laser` | distância dos 2 VL53L0X | leitura numa parede e numa bola a 10, 20 e 40 cm |
| `teste_ultrassom` | distância do HC-SR04 | obstáculo de acrílico a 10 cm |
| `teste_mpu` | inclinação e giro | deriva do giro parado em 1 min |
| `teste_bateria` | tensão calculada pelo GPIO 10 | comparar com o multímetro e ajustar o fator |
| `teste_servos` e `teste_garra` | ângulo digitado vai para o servo; microchave e cobre | ângulos de pegar, soltar, carregar, abrir e fechar |

## Estrutura sugerida

- **Laço de tempo fixo** (5 ms) sem `delay()`. Sensores lentos (cor, laser, ultrassom) em ritmo próprio: o TCS34725 leva o tempo de integração escolhido (de 2,4 a 700 ms; 24 ms é um bom começo: 2,4 ms tem pouca resolução), o VL53L0X ~20 a 33 ms, o HC-SR04 até vários ms esperando o eco. Leia um por vez, alternando, e guarde o último valor.
- O ESP32-S3 tem **2 núcleos**: dá para deixar os sensores lentos numa tarefa do FreeRTOS (`xTaskCreatePinnedToCore`) e o controle de linha na outra. Só faça isso depois que o programa simples funcionar.
- **Máquina de estados** (mesma ideia do Robô 2) e funções pequenas: `andar`, `girarGraus`, `lerCorChao(lado)`, `lerCorFrente()`, `laserFrente()`, `garra(POSICAO)`, `apitar(n)`.
- **Mapa da sala** em variáveis simples: posição (pelo giroscópio e pela distância andada) dos cantos, dos triângulos e da cor de cada um. Apague depois de uma falha de progresso (as áreas podem mudar de canto).
- Calibração na `Preferences`.

## Detalhes deste hardware

- **Motores:** cada TB6612 comanda um lado com os canais juntos. Esquerda: GPIO 11 (AIN1+BIN1) e 12 (AIN2+BIN2); direita: 13 e 14. PWM com `ledcAttach(pino, 20000, 10)` e `ledcWrite(pino, duty)`. Teto de ~71 % com a LiPo cheia (N20 de 6 V).
- **Corte por travamento:** se o duty está alto e o giroscópio diz que o robô não gira nem anda por ~1 s, corte o motor (2 motores travados = 3,2 A contra 2,4 A da ponte).
- **QTR-8A** nos GPIO 1 a 8 (ADC1). `analogRead` dá 0 a 4095.
- **I2C:** `Wire.begin(15, 16)` para o TCA9548A (e os 5 sensores atrás dele); `Wire1.begin(17, 18)` só para o MPU6050.
- **VL53L0X atrás do TCA:** selecione o canal antes de cada leitura. Os dois lasers têm o mesmo endereço, então nunca leia com o canal errado aberto.
- **Bateria no GPIO 10** (22 kΩ / 10 kΩ): `analogReadMilliVolts(10) * 3.2 / 1000.0` dá a tensão da LiPo em volts. Pare de usar a bateria abaixo de 6,6 V (3,3 V por célula).
- **Pinos que não podem ser usados:** 35, 36, 37 (PSRAM da N16R8), 19 e 20 (USB nativo), 43 e 44 (Serial pelo conector UART).
- **Pinos de boot:** GPIO 0 e 46 livres de propósito. GPIO 45 (buzzer, pelo BC337) precisa estar em 0 ao ligar: o transistor não força nada no pino, então está ok. GPIO 3 (QTR OUT3) só é pino de boot se um eFuse for gravado, o que não acontece nesta placa.
- **LED RGB da placa:** GPIO 38 (v1.1) ou 48 (v1.0 e clones). O botão está no 48: se o LED da sua placa for no 48, mude o botão para o 42.
- **Servos:** `ESP32Servo`, braço no GPIO 39 e pinça no 40. Um servo por vez, devagar.
- **Wi-Fi e Bluetooth desligados:** não inclua `WiFi.h`, `BluetoothSerial.h` nem `BLEDevice.h`. O rádio só liga se o programa mandar. Mostre o código ao juiz se ele pedir.
