# CLAUDE.md — Robô 2 (Intermediário, ESP32)

Contexto para o Claude continuar este projeto sem refazer o que já foi decidido.

## O que é
Robô de referência da OBR 2026 (Resgate, Nível 2) com o material da lista de compras da escola: ESP32 DevKit V1 (30 pinos), TB6612FNG, **2** N20 300 rpm (decisão do Murilo: só 2 motores neste modelo), rodas de 43 mm, 5 TCRT5000, 2 TCS34725, MPU6050, 2 HC-SR04 (frente e lado direito), 2x 18650 + step-down 5 V. Garra do Nível 2: braço em U (MG90S) + pinça (SG90), microchave e uma tira de cobre em cada mordente.

## Arquivos que mandam
- `especificacao.py` é a **fonte única** de peças, pinos, alimentação, placa ilhada e dados dos cálculos. `eletrica/*`, `LISTA_DE_MATERIAIS.md`, `lista_de_materiais.csv` e `CALCULOS.md` são **gerados** por `../05-comum/gerar_documentos.py 2`.
- `3d/gerar_robo2.py` gera STL, GLB, `conferencia.json` e imagens, e confere a garra nas poses de pegar e soltar. Rode o 3D antes dos documentos.
- `CALC["patim"]` (y do eixo, dos patins e μ do patim) alimenta a conta de aderência na rampa; se mudar `Y_EIXO` ou os patins no 3D, atualize ali.

## Decisões (não desfazer sem motivo)
- 2WD + patim (fundo do bloco de sensores) + patim traseiro de reserva 2 mm acima do chão. Eixo em Y = −10 para o centro de massa ficar à frente dele.
- Placa ilhada 7 x 9 (o ESP32 de 30 pinos tem fileiras a 25,4 mm e não cabe com a TB6612 numa 5 x 7).
- IR no ADC1 (36, 39, 34, 35, 32). TCS34725 um em cada I2C (Wire 21/22 com o MPU; Wire1 5/14).
- TB6612 com PWM nos IN e PWMA/PWMB/STBY no 3,3 V.
- GPIO 12 (strapping) só com o contato de cobre para o GND; pull-up interno ligado no `setup()`.
- Buzzer de 5 V pelo BC337 no GPIO 2 (direto no pino de 3,3 V apita fraco).
- Contatos de cobre: **uma tira em cada mordente** na altura do centro da bola. Duas tiras no mesmo mordente não funcionam (a esfera toca a face plana num ponto só).
- Garra: eixo por `resolver_pivo(PEGAR, SOLTAR, Z_PIVO)`; peças separadas para imprimir sem suporte (só a plataforma do servo da pinça pede suporte).

## Limitações registradas
- Aderência na rampa: 1,18 vez a força pedida (patina com μ < 0,68). Documentado no README e na ESTRATEGIA.
- Não lê a cor do triângulo: estratégia "tudo no primeiro triângulo" (x1,72 esperado). Upgrade opcional na lista: TCA9548A + 3º TCS34725 (R$ 55), como no Robô 3.
- Raio de giro 114,7 mm: ok a 115 mm, não a 100 mm (Nacional).
- Sem pino livre para medir bateria.

## Pendências
- Medir: largura da roda, N20, furos da placa ilhada, módulo TCRT5000, orelhas dos servos (`3d/LEIA-ME.md`).
- Confirmar o modelo do step-down da lista da escola.
- Nada foi impresso nem testado em hardware ainda.

## Regras de trabalho
- Código como sketch da **Arduino IDE** (core esp32 3.x), nunca PlatformIO.
- O código de competição é da equipe (regra da OBR): aqui só roteiro e testes.
- Separar obrigatório de opcional e justificar com número.
