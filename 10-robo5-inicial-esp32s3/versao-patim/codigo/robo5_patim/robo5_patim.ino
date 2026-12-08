// =====================================================================================
// Robô 5 - Inicial (OBR 2026, Resgate Nível 2) - BASE DE ESTUDO - VERSÃO COM PATIM
// (a única diferença para codigo/robo5 são D_TCRT_EIXO e D_TCS_EIXO, em manobras.ino)
// ESP32-S3-DevKitC-1 + TB6612FNG + 2 N20 12 V 200 rpm + 5 TCRT5000 + 2 TCS34725
// + 2 HC-SR04 + MPU6050. Pinos: especificacao.py (gera o PINOS.md).
//
// Faz: segue linha, vira no verde (esquerda, direita, meia-volta), ignora verde depois
// do cruzamento, atravessa gap, desvia de obstáculo, sobe e desce rampa, para no vermelho.
// NÃO faz ainda: resgate (sala, vítimas, triângulos).
//
// Placa na IDE: "ESP32S3 Dev Module" (core esp32 3.x). Nenhuma biblioteca externa.
// O rádio nunca é ligado: o código não inclui WiFi.h nem Bluetooth (regra da OBR).
//
// ATENÇÃO (regra p. 8, 63, 71): este código é uma base para a equipe ENTENDER e
// REESCREVER. Programa igual ao de outra equipe pode desclassificar.
//
// Abas: robo5 (pinos, ajustes, estado, setup/loop), motores, linha, cor, imu,
// ultrassom, manobras. O simulador (07-simulador) compila esta pasta do jeito que está.
// =====================================================================================
#include <Wire.h>

// ------------------------------------------------------------------ pinos
const int PINO_PWMA = 11, PINO_AIN1 = 12, PINO_AIN2 = 13;   // TB6612 canal A = motor ESQUERDO
const int PINO_PWMB = 14, PINO_BIN1 = 21, PINO_BIN2 = 47;   // TB6612 canal B = motor DIREITO
const int PINOS_IR[5] = {1, 2, 4, 5, 6};                    // TCRT5000 (AO), da esquerda para a direita
const int PINO_SDA0 = 15, PINO_SCL0 = 16;                   // Wire:  TCS esquerdo (0x29) + MPU6050 (0x68)
const int PINO_SDA1 = 17, PINO_SCL1 = 18;                   // Wire1: TCS direito (0x29)
const int PINO_TRIG_F = 39, PINO_ECHO_F = 40;               // ultrassom da frente (echo pelo divisor 1k/2k2)
const int PINO_TRIG_L = 41, PINO_ECHO_L = 42;               // ultrassom do lado direito
const int PINO_VBAT = 7;                                    // divisor 47k/10k da bateria dos motores
const int PINO_BOTAO = 10;                                  // INICIAR (INPUT_PULLUP: apertado = LOW)

// ------------------------------------------------------------------ ajustes (MEDIR no robô real)
// motores
const bool INVERTE_ESQ = false;      // troque se a roda girar ao contrário (ou inverta os fios)
const bool INVERTE_DIR = false;
const float V_REF = 11.1f;           // tensão em que as velocidades foram ajustadas (3S nominal)
const float PWM_TETO = 0.95f;        // 12 V do motor / 12,6 V da bateria cheia
const float MM_S_POR_UNIDADE = 330.0f;  // mm/s com comando 1,0 a V_REF (simulador). MEDIR: 2 s com 0,4 e meça
// seguir linha
const float VEL_BASE = 0.40f;        // comando das rodas na reta (0 a 1)
const float KP = 0.60f;              // erro de -1 a 1 -> diferença entre as rodas
const float KD = 0.030f;             // por segundo
const float VEL_GIRO = 0.38f;        // pivô (giro parado)
// rampa (CALCULOS: a frente levanta acima de ~1,2 m/s² na rampa de 26°)
const float RAMPA_GRAUS = 9.0f;      // inclinação que liga o modo rampa
const float VEL_SUBIDA = 0.55f;
const float VEL_DESCIDA = 0.28f;
const float RAMPA_MAX_DCMD_MS = 0.0015f;  // no plano 0,004/ms; na rampa 0,0015/ms (~0,6 m/s²)
// lombada e borda de rampa: arfagem acima disto = os TCRT mudam de altura e leem errado; o
// robô segue reto pelo giroscópio. No simulador: plano até 28 °/s (frenagem, pivô), batida
// do patim na lombada 45 a 49 °/s, topo da lombada 64 a 164.
const float GIRO_BALANCO = 25.0f;
const float ARFAGEM_LIM = 2.5f;      // graus de arfagem relativa: acima disso, linha sumida não é curva nem gap
// acima disto o lado da linha (erro_valido) para de ser gravado até a linha aparecer limpa. A 6 mm
// do chão o TCRT perde metade do sinal com +2,6 mm (frente 2,4° acima); no plano a arfagem
// passa de 1° só em picos de 0,06 s (simulador, pista n2 inteira).
const float ARFAGEM_LINHA = 1.2f;
// linha perdida: se o rumo mudou mais que isto nos últimos 100 mm, é curva (procura girando);
// senão é gap (segue reto pelo giroscópio)
const float GIRO_CURVA_GRAUS = 12.0f;
// verde
const float JANELA_VERDE_MM = 45.0f; // verde visto nos últimos 45 mm conta para o próximo cruzamento
// Ao ver o cruzamento os TCS mal entraram no quadrado verde (17 mm atrás dos TCRT; o quadrado
// tem 25): um lado pode ler verde 1 ciclo antes do outro. Anda mais isto lendo as cores antes
// de decidir (simulador: no beco sem saída o robô via só um verde e virava para fora).
const float CONFIRMA_VERDE_MM = 8.0f;
// obstáculo
const int DIST_OBSTACULO_MM = 60;    // da face do ultrassom da frente
const float DESVIO_LADO_MM = 150.0f; // eixo a 150 mm da linha: 60 (meio obstáculo de 120, o maior da regra) + 77 (meio robô) + 13
// depuração: imprime cada cor nova que não seja branco (desligue na competição)
const bool DEPURAR_COR = false;
const bool DEPURAR_IMU = false;
// chegada
const float CHEGADA_AVANCO_MM = 18.0f;  // anda isto depois de ver o vermelho (o eixo fica perto do meio da faixa)

// ------------------------------------------------------------------ estado
enum Estado { ESPERANDO, SEGUINDO, FIM };
Estado estado = ESPERANDO;

enum Cor { COR_NADA, COR_BRANCO, COR_PRETO, COR_VERDE, COR_VERMELHO, COR_OUTRA };
const char *NOME_COR[] = {"-", "branco", "preto", "verde", "vermelho", "outra"};

// linha
int ir_bruto[5];
int ir_branco[5], ir_preto[5];       // calibração (bruto no branco e no preto)
float ir_n[5];                       // 0 = branco, 1 = preto
bool ir_p[5];                        // preto?
int ir_npretos = 0;
float erro = 0, erro_ant = 0, erro_valido = 0;
bool linha_limpa = true;             // false depois de balançar, até ver a linha limpa de novo (linha.ino)
float rumo_pre_balanco = 0;          // rumo de quando começou a balançar (a linha seguia para lá)
bool calibrado = false;
// cor (0 = esquerdo, 1 = direito)
bool tcs_ok[2] = {false, false};
uint16_t tcs_c[2], tcs_r[2], tcs_g[2], tcs_b[2];
uint16_t tcs_branco_c[2] = {1, 1}, tcs_branco_r[2] = {1, 1}, tcs_branco_g[2] = {1, 1}, tcs_branco_b[2] = {1, 1};
Cor cor[2] = {COR_NADA, COR_NADA};
float odo_verde[2] = {-1e9f, -1e9f};    // odômetro quando viu verde
int verm_seguidos[2] = {0, 0};          // leituras seguidas de vermelho em cada TCS
float odo_vermelho[2] = {-1e9f, -1e9f}; // odômetro e relógio da última vez que cada um viu vermelho
unsigned long t_vermelho[2] = {0, 0};
float ignorar_verde_ate = 0;            // odômetro: não decide verde antes disso (depois de manobra)
// imu
bool imu_ok = false;
float rumo = 0;                      // graus, + = esquerda (anti-horário)
float inclinacao = 0;                // graus, + = nariz para cima
float vies_gz = 0, vies_gx = 0;
float imu_ax, imu_ay, imu_az, imu_gx;    // última leitura (depuração)
unsigned long t_balanco = 0;         // última vez que a arfagem passou de GIRO_BALANCO
float arfagem = 0;                   // graus, arfagem relativa ao chão de há pouco (imu.ino)
// ultrassom
int dist_frente = -1, dist_lado = -1;   // mm (-1 = nada até ~85 cm)
bool usar_lado = false;              // o ultrassom do lado só é lido durante o desvio
// motores e odometria
float cmd_esq = 0, cmd_dir = 0;      // comando aplicado (com rampa de aceleração)
float alvo_esq = 0, alvo_dir = 0;
float odo_mm = 0;                    // distância estimada pelo comando (sem encoder)
float vbat = V_REF;
unsigned long t_tick_us = 0;

// ------------------------------------------------------------------ setup / loop
void setup() {
  Serial.begin(115200);
  iniciar_motores();
  pinMode(PINO_BOTAO, INPUT_PULLUP);
  iniciar_linha();
  iniciar_ultrassom();
  Wire.begin(PINO_SDA0, PINO_SCL0, 400000);
  Wire1.begin(PINO_SDA1, PINO_SCL1, 400000);
  imu_ok = iniciar_imu();
  tcs_ok[0] = iniciar_tcs(Wire);
  tcs_ok[1] = iniciar_tcs(Wire1);
  Serial.printf("Robo 5 (patim) | MPU6050 %s | TCS esq %s | TCS dir %s | bateria %.2f V\n", imu_ok ? "ok" : "FALTA",
                tcs_ok[0] ? "ok" : "FALTA", tcs_ok[1] ? "ok" : "FALTA", ler_vbat());
  Serial.println("Aperte INICIAR com o robo parado em cima da linha.");
}

void loop() {
  tick();
  switch (estado) {
    case ESPERANDO:
      if (botao_apertado()) iniciar_rodada();
      break;
    case SEGUINDO:
      if (botao_apertado()) {          // aperto durante a rodada = para (o capitão reposiciona)
        parar_motores();
        estado = ESPERANDO;
        Serial.println("PARADO pelo botao");
        break;
      }
      passo_seguir();
      break;
    case FIM:
      frear();
      if (botao_apertado()) estado = ESPERANDO;
      break;
  }
  telemetria();
}

void iniciar_rodada() {
  frear();
  esperar_ms(400);                  // tira a mão do robô
  calibrar_imu();                   // robô parado: viés do giroscópio
  referencia_branco_cor();          // os 2 TCS estão no branco, dos lados da linha
  if (!calibrado) calibrar_linha_girando();
  odo_verde[0] = odo_verde[1] = -1e9f;
  odo_vermelho[0] = odo_vermelho[1] = -1e9f;
  erro = erro_ant = erro_valido = 0;
  estado = SEGUINDO;
  Serial.println("SEGUINDO");
}

// Tudo o que precisa rodar sempre, até no meio das manobras: IMU, cores, ultrassom,
// rampa de aceleração dos motores e odometria. Toda espera chama tick().
void tick() {
  unsigned long agora = micros();
  float dt = (agora - t_tick_us) * 1e-6f;
  if (dt < 0.002f) return;          // 500 Hz
  t_tick_us = agora;
  if (dt > 0.05f) dt = 0.05f;
  atualizar_imu(dt);
  atualizar_cores();
  atualizar_ultrassom();
  atualizar_motores(dt);
  static unsigned long t_bat = 0;
  if (millis() - t_bat > 200) { t_bat = millis(); vbat = 0.8f * vbat + 0.2f * ler_vbat(); }
}

void esperar_ms(unsigned long ms) {
  unsigned long t0 = millis();
  while (millis() - t0 < ms) { tick(); delay(1); }
}

bool botao_apertado() {             // borda de descida com 30 ms de filtro
  static bool ant = false;
  static unsigned long t_mud = 0;
  bool agora = digitalRead(PINO_BOTAO) == LOW;
  if (agora != ant && millis() - t_mud > 30) {
    t_mud = millis();
    ant = agora;
    return agora;
  }
  return false;
}

void telemetria() {
  static unsigned long t = 0;
  if (millis() - t < 200) return;
  t = millis();
  Serial.printf("[%s] erro %+.2f pretos %d | cor %s/%s C %u/%u | frente %d lado %d | rumo %.0f incl %.0f | %.1f V | odo %.0f\n",
                estado == SEGUINDO ? "segue" : (estado == FIM ? "fim" : "espera"), erro, ir_npretos,
                NOME_COR[cor[0]], NOME_COR[cor[1]], tcs_c[0], tcs_c[1], dist_frente, dist_lado, rumo, inclinacao,
                vbat, odo_mm);
  if (DEPURAR_IMU) Serial.printf("imu ax %.3f ay %.3f az %.3f gx %.2f\n", imu_ax, imu_ay, imu_az, imu_gx);
}
