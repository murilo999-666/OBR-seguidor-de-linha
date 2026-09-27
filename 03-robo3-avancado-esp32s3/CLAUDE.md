# CLAUDE.md — Robô 3 (Avançado, ESP32-S3, sem câmera)

Contexto para o Claude continuar este projeto sem refazer o que já foi decidido.

## O que é
O robô do Murilo e da dupla dele para a OBR 2026 (Resgate, Nível 2) caso o Raspberry Pi não chegue. Usa o que eles têm (ESP32-S3-DevKitC-1 N16R8, barra QTR-8A, LiPo 2S, 1 TB6612FNG, step-down 5 V 3 A, placa ilhada 5 x 7, carregador com balanceador) e compra o resto com teto de **R$ 400** (preferência pelo que já têm e pelos ultrassons do kit). 4 N20 300 rpm (4x4), 2 TB6612 (uma por lado, canais em paralelo), 3 TCS34725 (2 chão + 1 frente), 2 VL53L0X, HC-SR04, MPU6050, TCA9548A, garra com dois mordentes engrenados.

## Arquivos que mandam
- `especificacao.py`: fonte única (peças, pinos, placa ilhada, cálculos). `ORCAMENTO_LIMITE = 400` faz a lista comparar a compra com o teto. **O Robô 4 importa esta especificação** (pinos, placa, materiais, cálculos): mudou aqui, gere o 4 também.
- `3d/gerar_robo3.py`: `montar(..., com_pi, lipo)`, `add_garra`, `imagens_garra`, `conferir_garra` e `FUROS_COLUNAS_PI`/`FUROS_CAMERA` são usados pelo gerador do Robô 4.

## Decisões (não desfazer sem motivo)
- 4 N20 **300 rpm**: os 2 de 100 e os 2 de 1000 rpm que eles têm não formam par numa 4x4. Alternativa barata documentada: 4 de 100 rpm (0,23 m/s).
- TCS34725 do chão 18 mm atrás da barra: em cima da marcação verde quando a barra vê o cruzamento.
- TCS34725 da frente (R3-14) lê a cor da parede do triângulo com o para-choque encostado.
- 5 sensores 0x29 no TCA9548A (Wire 15/16); MPU6050 sozinho no Wire1 (17/18).
- VL53L0X da frente a 18 mm do chão (vítima); HC-SR04 a 45 mm (obstáculo transparente).
- Buzzer pelo BC337 no GPIO 45; BC337 e 1 kΩ embaixo do S3 (vão da barra fêmea).
- Contatos de cobre: uma tira em cada mordente (esfera toca face plana num ponto só).
- Imagem da garra soltando usa vítima **morta no triângulo vermelho** (o Robô 4 usa viva no verde).

## Pendências
- **AMBÍGUO:** a QTR-8A pode ser vista como sensor "especificamente projetado" para seguir linha (manual p. 13). Pergunta no e-mail de `00-regras/CONFORMIDADE.md`. Plano B: 5 TCRT5000 (novo bloco de sensores).
- Conferir: LiPo (dimensões, capacidade, C), versão do S3 (LED no 38 ou 48), barra QTR, módulos I2C.
- Confirmar com a escola o empréstimo das rodas e de 1 TB6612 (sem isso a compra passa de R$ 400).
- Nada impresso nem testado ainda.

## Regras de trabalho
- Código como sketch da **Arduino IDE** (core esp32 3.x, placa "ESP32S3 Dev Module"), nunca PlatformIO.
- O código de competição é da dupla (regra da OBR): aqui só roteiro e testes.
- Separar obrigatório de opcional e justificar com número.
