# Código do Robô 2 — roteiro (o programa é da equipe)

Esta pasta ainda não tem código, de propósito. O manual da OBR diz que o robô e a programação devem ser **fruto do trabalho dos estudantes da equipe** (p. 8 e p. 56), que códigos parecidos entre equipes podem ser desclassificados, e que professor ou tutor não pode programar. Aqui está o caminho; o código é de vocês.

## Preparar a Arduino IDE

1. **Placas ESP32:** em Arquivo > Preferências > "URLs adicionais", cole `https://espressif.github.io/arduino-esp32/package_esp32_index.json`. Depois, Ferramentas > Placa > Gerenciador de placas > instale **esp32 (Espressif Systems)**, versão 3.x.
2. Placa: **ESP32 Dev Module**. Porta: a COM que aparece ao plugar o cabo. Se a gravação não começar ("Connecting..."), segure o botão **BOOT** da placa até aparecer a porcentagem.
3. Bibliotecas (Ferramentas > Gerenciar bibliotecas):
   - `Adafruit TCS34725` (aceita escolher o barramento: `tcs.begin(TCS34725_ADDRESS, &Wire1)`);
   - uma biblioteca de MPU6050 que aceite o `Wire` (ex.: `MPU6050_light`);
   - `ESP32Servo` (a `Servo` comum não funciona no ESP32);
   - `Preferences` já vem com a placa: guarda a calibração na memória flash (o ESP32 não tem EEPROM de verdade).

## Um programa de teste por peça (fase 0)

Faça cada um num sketch separado e anote os valores:

| Teste | O que mostrar no Serial Monitor | O que anotar |
|---|---|---|
| `teste_motores` | cada lado para frente e para trás, 2 s cada | o menor PWM que faz o robô sair do lugar **no chão** |
| `teste_ir` | as 5 leituras (0 a 4095) | branco, preto e fita prata |
| `teste_cor` | R, G, B, C dos 2 sensores (Wire e Wire1) | branco, preto, verde, vermelho, prata |
| `teste_mpu` | inclinação e ângulo de giro | quantos graus o giro "anda" parado em 1 minuto |
| `teste_ultrassom` | distância da frente e do lado, um de cada vez | a menor distância que cada um mede certo |
| `teste_servos` | um ângulo digitado no Serial vai para o servo | ângulos de pegar, soltar, carregar, pinça aberta e fechada |
| `teste_garra` | microchave e contato de cobre | bola prata: contato fechado; bola preta: aberto |
| `teste_botao_buzzer` | botão apertado ou não; bipa ao apertar | nada |

## Estrutura sugerida do programa de competição

- **Laço de tempo fixo** (ex.: a cada 5 ms, controlado por `micros()`), sem `delay()`.
- **Máquina de estados**, uma função por estado: `SEGUINDO`, `CRUZAMENTO`, `GIRANDO`, `GAP`, `OBSTACULO`, `RAMPA`, `SALA_ENTRAR`, `SALA_PROCURAR`, `SALA_PEGAR`, `SALA_LEVAR`, `SALA_SOLTAR`, `SALA_SAIR`, `CHEGADA`, `PARADO`.
- **Funções pequenas e com nome claro** (`andar(esq, dir)`, `girarGraus(g)`, `lerCor(lado)`, `garra(POSICAO)`, `apitar(n)`).
- **Calibração** na `Preferences`, com uma chave de versão para saber se já foi gravada.
- **Relógio da sala:** guarde o `millis()` de entrada; passou do limite, vá para `SALA_SAIR`.

## Detalhes deste hardware

- **Motores (TB6612 com PWMA, PWMB e STBY no 3,3 V):** PWM direto nos pinos IN. Na versão 3.x da placa: `ledcAttach(pino, 20000, 10)` (20 kHz não faz barulho, 10 bits = 0 a 1023) e `ledcWrite(pino, duty)`. Para frente: PWM no IN1 e IN2 em 0. Frear forte: IN1 e IN2 em 1. Motor esquerdo em 25/26, direito em 27/13.
- **Teto de PWM:** o motor é de 6 V e a bateria cheia tem 8,4 V. Não passe de ~71 % do duty com a bateria cheia ([CALCULOS.md](../CALCULOS.md), item 2).
- **Sensores de linha no ADC1** (36, 39, 34, 35, 32): `analogRead` dá 0 a 4095. O ADC do ESP32 é torto perto de 0 e de 3,3 V; a calibração mínimo/máximo resolve para seguir linha.
- **Dois barramentos I2C:** `Wire.begin(21, 22)` para o MPU6050 e o TCS34725 esquerdo; `Wire1.begin(5, 14)` para o TCS34725 direito. Os dois sensores de cor têm o mesmo endereço (0x29), por isso cada um fica num barramento.
- **Ultrassons:** `pulseIn` trava o laço enquanto espera o eco. Use timeout curto (`pulseIn(eco, HIGH, 3000)` ≈ 50 cm), leia **um ultrassom por vez** a cada ~30 ms (os dois juntos se confundem com o eco um do outro), ou meça o ECHO por interrupção.
- **Pinos de boot do ESP32:**
  - GPIO 12 (contato de cobre) precisa estar em 0 quando o ESP32 liga. Por isso o contato só puxa para o GND, e o `pinMode(12, INPUT_PULLUP)` vai no `setup()`, depois do boot. Nunca ponha resistor para o 3,3 V nele.
  - GPIO 2 (buzzer, pelo transistor) é também o LED azul da placa: o buzzer apita quando o LED acende.
  - GPIO 15 (botão): segurar o botão ao ligar só silencia as mensagens de boot; dá para usar isso como "modo calibrar".
- **Servos:** `ESP32Servo`, braço no GPIO 16 e pinça no 17. Mova um servo por vez e devagar (alguns graus a cada 20 ms): o pico dos dois juntos derruba o 5 V.
- **Wi-Fi e Bluetooth desligados:** a OBR só permite Bluetooth classe 2/3 ou ZigBee entre controladores do próprio robô. O rádio do ESP32 só liga se o programa mandar: não inclua `WiFi.h` nem `BluetoothSerial.h`. Para mostrar ao juiz: o código não tem nenhuma dessas bibliotecas, e nenhum celular acha rede ou Bluetooth do robô.
