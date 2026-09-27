# 06-codigo-2026 — o código que a dupla escreveu em 2026

Sketches da Arduino IDE para ESP32 (DOIT DevKit V1), escritos em maio e junho de 2026 para o robô de testes da dupla. Estavam na raiz do repositório e vieram para esta pasta na reorganização (as tabelas de hardware abaixo vêm do README antigo do repositório).

## O robô de testes

| Componente | Modelo |
|---|---|
| Microcontrolador | ESP32 DevKit V1 |
| Motores | N20 100 rpm |
| Ponte H | o README antigo diz L298N; os comentários do código falam em TB6612FNG/DRV8833. A pinagem AIN/BIN/PWM serve para as duas, e o código usa a biblioteca `L298N` (IN1, IN2, EN) |
| Sensores de linha | 5 IR analógicos, lidos com a biblioteca QTRSensors |
| Distância | ultrassom HC-SR04 |
| Outros | MPU6050 (giroscópio) e TCS34725 (cor, na versão do verde) |
| Alimentação | step-down DC-DC |

| Função | Pinos do ESP32 |
|---|---|
| Ponte H | AIN1 = 21, AIN2 = 22, PWMA = 23, BIN1 = 25, BIN2 = 33, PWMB = 32 |
| Sensores IR (da esquerda para a direita) | 26, 27, 14, 12, 13 |
| HC-SR04 | TRIG = 19, ECHO = 18 |
| Buzzer | 15 |
| I2C | SDA = 16, SCL = 17 |

Dois cuidados com essa pinagem: o GPIO 12 decide a tensão da flash no boot (um sensor puxando para cima pode impedir o ESP32 de ligar), e os 5 sensores IR (26, 27, 14, 12, 13) estão no ADC2, que não lê com o Wi-Fi ligado (no robô de competição o Wi-Fi fica desligado, então funciona). Nos Robôs 2 e 3 os sensores de linha foram para o ADC1 por isso.

## Os programas

| Pasta | Linhas | O que faz |
|---|---|---|
| `seguidor_de_linha_PID/` | 148 | seguidor de linha com PID (5 sensores, calibração) — a base de tudo |
| `RoboDesvio/` | 546 | desvio de obstáculo em "U" guiado pelo giroscópio (inspirado no projeto Q1088 do canal Brincando com Ideias) |
| `SeguidorComDesvio/` | 616 | junção dos dois: segue a linha e contorna o obstáculo, voltando para a mesma linha |
| `competicao_obr_20_06_2026/` | 764 | a versão de 20/06/2026: `SeguidorComDesvio` + travessia de gap e busca da linha perdida, calibração guardada na memória (Preferences) |
| `SeguidorPontoVerde/` | 990 | versão com os sensores de cor (TCS34725) para as marcações verdes, adaptada do PlatformIO para a Arduino IDE |

## Bibliotecas usadas

Instale pela Arduino IDE (Ferramentas > Gerenciar bibliotecas). As versões abaixo são as que foram usadas em 2026:

| Biblioteca | Versão | Autor | Onde |
|---|---|---|---|
| QTRSensors | 4.0.0 | Pololu | [github.com/pololu/qtr-sensors-arduino](https://github.com/pololu/qtr-sensors-arduino) |
| L298N | 2.0.3 | Andrea Lombardo | [github.com/AndreaLombardo/L298N](https://github.com/AndreaLombardo/L298N) |
| Adafruit TCS34725 | 1.4.4 | Adafruit | [github.com/adafruit/Adafruit_TCS34725](https://github.com/adafruit/Adafruit_TCS34725) |
| Adafruit TCS34725 Soft i2c | 1.0.0 | Fire | [github.com/Fire7/Adafruit_TCS34725_SoftI2C](https://github.com/Fire7/Adafruit_TCS34725_SoftI2C) |
| Adafruit BusIO | 1.17.4 | Adafruit | [github.com/adafruit/Adafruit_BusIO](https://github.com/adafruit/Adafruit_BusIO) |
| Adafruit Unified Sensor | 1.1.15 | Adafruit | [github.com/adafruit/Adafruit_Sensor](https://github.com/adafruit/Adafruit_Sensor) |
| SoftwareWire | 1.6.0 | Testato, Koepel | [github.com/Testato/SoftwareWire](https://github.com/Testato/SoftwareWire) |
| AceWire | 0.4.1 | Brian T. Park | [github.com/bxparks/AceWire](https://github.com/bxparks/AceWire) |
| NewPing | 1.9.7 | Tim Eckel | [bitbucket.org/teckel12/arduino-new-ping](https://bitbucket.org/teckel12/arduino-new-ping/wiki/Home) |
| PushButton | 1.1.0 | Brincando com Ideias | [github.com/canalBrincandoComIdeias/PushButton](https://github.com/canalBrincandoComIdeias/PushButton) |

A pasta `bibliotecas/` com as cópias dessas bibliotecas e a pasta `rascunhos-maio-junho/` (testes antigos) ficam só no computador: não vão para o repositório público (são de terceiros ou rascunho).

## Relação com os 4 modelos

Este código foi escrito para o robô de testes, e não roda direto em nenhum dos 4 modelos sem mudar os pinos: confira a tabela `eletrica/PINOS.md` de cada robô. O que dá para aproveitar é a lógica (PID, desvio em U pelo giroscópio, gap, verde, calibração na memória). Lembrete da regra: cada equipe precisa escrever o próprio programa (manual, p. 56); este código é da dupla.
