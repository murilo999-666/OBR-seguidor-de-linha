# Código do Robô 1 — roteiro (o programa é da equipe)

Esta pasta ainda não tem código, de propósito. O manual da OBR diz que o robô e a programação devem ser **fruto do trabalho dos estudantes da equipe** (p. 8 e p. 56), que códigos parecidos entre equipes podem ser desclassificados, e que professor ou tutor não pode programar. Aqui está o caminho; o código é de vocês.

## Preparar a Arduino IDE

1. Placa: **Arduino Uno**. Porta: a COM que aparece ao plugar o cabo.
2. Bibliotecas (Ferramentas > Gerenciar bibliotecas, ou copie de `../../06-codigo-2026/bibliotecas/`, que já tem as usadas em 2026):
   - `Adafruit TCS34725` (sensor de cor no I2C do Uno);
   - `Adafruit_TCS34725_Soft_i2c` (o segundo sensor de cor, no I2C por software em D7/D8; está na pasta de bibliotecas de 2026);
   - uma biblioteca de MPU6050 (ex.: `MPU6050_light`);
   - `Servo` (já vem na IDE), só na fase 8.

## Um programa de teste por peça (fase 0)

Faça cada um num sketch separado e anote os valores num caderno ou planilha:

| Teste | O que mostrar no Serial Monitor | O que anotar |
|---|---|---|
| `teste_motores` | cada lado para frente e para trás, 2 s cada | o menor PWM que faz o robô sair do lugar **no chão** |
| `teste_ir` | as 4 leituras (0 a 1023) | valor no branco, no preto e na fita prata |
| `teste_cor` | R, G, B, C dos 2 sensores | as 4 cores do piso: branco, preto, verde, vermelho, prata |
| `teste_mpu` | ângulo de inclinação e ângulo de giro | quantos graus o giro "anda" parado em 1 minuto |
| `teste_ultrassom` | distância em cm | a menor distância que ele mede certo |
| `teste_botao_buzzer` | botão apertado ou não; bipa ao apertar | nada |

## Estrutura sugerida do programa de competição

- **Laço de tempo fixo**, sem `delay()`: ler sensores, decidir, mandar para os motores, a cada 5 ms. Com tempo variável, o termo D do controle mente.
- **Máquina de estados**, uma função por estado: `SEGUINDO`, `CRUZAMENTO`, `GIRANDO`, `GAP`, `OBSTACULO`, `RAMPA`, `SALA`, `CHEGADA`, `PARADO`. Cada estado diz quando passa para o outro.
- **Funções pequenas e com nome claro** (`andar(esq, dir)`, `girarGraus(g)`, `lerCor(lado)`, `apitar(n)`). É isso que faz o desafio surpresa caber em 30 minutos.
- **Valores de calibração** gravados na EEPROM (sobrevivem ao desligar), com uma assinatura para saber se a memória já foi gravada.

## Detalhes deste hardware

- **Motores pelos pinos IN da L298N** (jumpers ENA/ENB no lugar): para frente, PWM no IN1 e IN2 em 0; para trás, o contrário.
- **Os dois lados com o mesmo PWM:** D5/D6 usam o Timer0 (976 Hz) e D3/D11 o Timer2 (490 Hz). No `setup()`, ponha o Timer2 no mesmo modo do Timer0 com `TCCR2A |= _BV(WGM21) | _BV(WGM20);` (fast PWM, 976 Hz).
- **Não use `tone()`**: ele usa o Timer2 e mexe no PWM do motor direito. O buzzer é ativo: `digitalWrite`.
- **Servo** (fase 8) usa o Timer1: D9 e D10 perdem o PWM, por isso os motores não estão neles.
- **Os dois TCS34725 têm o mesmo endereço (0x29):** o esquerdo no I2C do Uno (A4/A5, junto com o MPU6050) e o direito no I2C por software (D7/D8).
- **Uno tem 2 KB de RAM:** evite `String` e vetores grandes.
- **Wi-Fi e Bluetooth:** o Uno não tem, então não há nada a desligar.
