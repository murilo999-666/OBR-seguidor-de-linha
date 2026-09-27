# Lista de materiais do Robô 2 - Intermediário

Gerada a partir de `especificacao.py`. Preço é estimativa de set/2026 para planejar: confira no dia da compra. "Origem" diz de onde a peça vem.

## Controle

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| ESP32 DevKit V1 (WROOM-32, 30 pinos) | 1 | lista de compras da escola | - | fileiras a 25,4 mm (1,0") |
| Placa ilhada 7 x 9 cm | 1 | lista de compras da escola | - | ou 2 placas 5 x 7 (ver placa_ilhada.svg) |
| Barra de pinos fêmea 1x40 | 2 | comprar | R$ 3,00 | para ESP32 e TB6612 |
| Barra de pinos macho 1x40 (conectores) | 1 | comprar | R$ 2,00 |  |
| Borne KF301 2 vias | 4 | comprar | R$ 1,50 | 5 V, bateria, motores |

## Tração

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Micromotor N20 6 V 300 rpm | 2 | lista de compras da escola | - | 300 rpm, 1,7 kgf.cm e 1,6 A travado a 6 V (RoboCore) |
| Roda 43 mm para N20 (furo D) | 2 | lista de compras da escola | - | da lista (AliExpress) |
| Ponte H TB6612FNG | 1 | lista de compras da escola | - | 1,2 A por canal, 3,2 A de pico |

## Sensores

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Módulo TCRT5000 com saída AO | 5 | kit do governo / escola | - | ligar no 3,3 V |
| Sensor de cor TCS34725 | 2 | kit do governo / escola | R$ 30,00 | comprar o que faltar (~R$ 30) |
| MPU6050 (GY-521) | 1 | kit do governo / escola | - |  |
| Ultrassom HC-SR04 | 2 | kit do governo / escola | - | frente e lado direito |

## Garra

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Servo MG90S (braço) | 1 | comprar | R$ 25,00 | SG90 do kit funciona, com menos folga de torque |
| Servo SG90 (pinça) | 1 | kit do governo / escola | - |  |
| Microchave com alavanca (KW11) | 1 | comprar | R$ 3,00 | avisa que a bola entrou |
| Fita de cobre adesiva 10 mm | 1 | comprar | R$ 15,00 | 1 tira em cada mordente, na altura do centro da bola: a vítima prata liga uma na outra, a preta não |

## Energia

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Bateria 18650 Li-ion | 2 | lista de compras da escola | - | de marca; as de '9900 mAh' do anúncio são falsas |
| Suporte 2x 18650 (2S) | 1 | kit do governo / escola | - |  |
| Regulador step-down 5 V >= 2 A | 1 | lista de compras da escola | - | CONFERIR o modelo da lista (LM2596/MP1584 serve) |
| Carregador de 18650 (2 canais) | 1 | comprar | R$ 35,00 | se a escola ainda não tiver |

## Passivos

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Resistor 1 kΩ | 3 | lista de compras da escola | - | 2 nos divisores do ECHO + 1 na base do transistor |
| Transistor NPN BC337 (ou BC547) | 1 | comprar | R$ 0,50 | liga o buzzer; pinagem C-B-E (o 2N2222 é E-B-C) |
| Resistor 2,2 kΩ | 2 | lista de compras da escola | - |  |

## Interface

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Botão de pulso de painel 16 mm | 1 | comprar | R$ 6,00 | INICIAR, bem visível |
| Chave liga/desliga KCD11 | 1 | comprar | R$ 2,00 |  |
| Buzzer ativo 5 V | 1 | kit do governo / escola | - | soldado na placa ilhada |

## Fiação

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Fio 26 AWG (sinal) e 22 AWG (potência) | 1 | kit do governo / escola | - |  |

## Fixação

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Parafuso M3 x 8 / x 10 / x 12 | 30 | comprar | R$ 0,30 | kit de 100 sai ~R$ 15 |
| Parafuso M2 x 6 (orelhas dos servos) | 4 | comprar | R$ 0,30 |  |
| Abraçadeira de nylon 2,5 mm | 4 | lista de compras da escola | - | bateria |

## Impressão

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Filamento PLA | 200 g | kit do governo / escola | R$ 100,00 | ~200 g (preço por kg) |

## Opcional (ler a cor do triângulo)

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Multiplexador I2C TCA9548A | 1 | opcional | R$ 25,00 | os 3 TCS34725 num barramento só; libera os GPIO 5 e 14 (ligação igual à do Robô 3) |
| Sensor de cor TCS34725 (frente) | 1 | opcional | R$ 30,00 | lê a parede verde ou vermelha da área de resgate; suporte = peça R3-14 do Robô 3 |

## Quanto sai

- **Para comprar agora:** R$ 110,70 (itens marcados "comprar"; o que vier da escola ou do kit não entra na conta).
- **Opcional:** R$ 55,00.
