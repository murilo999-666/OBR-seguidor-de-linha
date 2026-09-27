# CLAUDE.md — Robô 1 (Garantia, Arduino)

Contexto para o Claude continuar este projeto sem refazer o que já foi decidido.

## O que é
Robô de referência da OBR 2026 (Resgate, Nível 2) para equipes iniciantes do colégio, feito só com o kit do governo e o que a escola tem: Arduino Uno R3, L298N, 4 motores TT (4x4), 4 TCRT5000 analógicos, 2 TCS34725, MPU6050, HC-SR04, 2x 18650. Foco: pontuar no percurso (linha, verde, gap, lombada, rampa, gangorra, obstáculo, chegada). Garra do Nível 2 é a fase 8 do ESTRATEGIA.md, opcional (pinos D9/D10 reservados).

## Arquivos que mandam
- `especificacao.py` é a **fonte única** de peças (MATERIAIS), pinos (PERIFERICOS) e alimentação. `eletrica/*`, `LISTA_DE_MATERIAIS.md`, `lista_de_materiais.csv` e `CALCULOS.md` são **gerados** por `../05-comum/gerar_documentos.py`: não edite à mão, mude a especificação e gere de novo.
- `3d/gerar_robo1.py` gera STL, GLB, `conferencia.json` e as imagens. Cotas no bloco PARÂMETROS. Rode o 3D antes dos documentos (os cálculos leem a massa do `conferencia.json`).
- Biblioteca comum em `../05-comum/cad` (geometria, componentes, montagem, render) e `../05-comum/eletrica` (desenhos).

## Decisões (não desfazer sem motivo)
- 4 motores: a rampa de 26° usa ~31 % do torque de cada TT; com 2 seria ~60 %.
- 4 sensores IR (não 5): A4/A5 são o I2C; sobram A0..A3.
- L298N com jumpers ENA/ENB no lugar e PWM nos pinos IN (D5/D6 esquerda, D3/D11 direita): libera D9/D10 para servos. Timer2 precisa ir para fast PWM (976 Hz) no código.
- TCS34725 esquerdo no I2C do Uno, direito em I2C por software (D7/D8), mesmo endereço 0x29.
- TCS34725 39 mm atrás da linha de IR (os módulos de 32 mm ocupam a frente): o robô anda ~40 mm depois do cruzamento para ler o verde.
- Placa base de topo liso (imprime invertida sem suporte); colunas e suporte do ultrassom são peças separadas.
- Motores TT presos por berço (parede + batente) e 2 abraçadeiras na lata: posição dos furos de montagem do TT não é confiável entre fabricantes.

## Pendências (precisam de medida ou decisão da equipe)
- Medir: roda (65 ou 68 mm), módulo TCRT5000, furos da L298N, suporte 2x18650 (ver `3d/LEIA-ME.md`).
- Quantos TCS34725 a escola tem (precisa de 2).
- Nada foi impresso nem testado em hardware ainda.

## Regras de trabalho
- Entregar código como sketch da **Arduino IDE** (não PlatformIO).
- O código de competição é da equipe (regra da OBR): aqui só roteiro e testes.
- Separar obrigatório de opcional e justificar com número.
- Raio de giro 123 mm > 115 mm (linha perto de parede): documentado; a saída é girar em arco perto de parede.
