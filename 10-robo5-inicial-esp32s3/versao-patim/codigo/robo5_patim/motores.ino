// ------------------------------------------------------------------ motores (TB6612FNG)
// Modo padrão do TB6612: IN1/IN2 dão o sentido e o PWM vai no PWMx. Com o PWM em
// nível baixo a ponte FREIA (curto no motor), então a velocidade fica quase
// proporcional ao duty. 20 kHz (fora do audível), 10 bits: 20 kHz x 1024 = 20,5 MHz,
// abaixo dos 80 MHz do LEDC.

void iniciar_motores() {
  pinMode(PINO_AIN1, OUTPUT); pinMode(PINO_AIN2, OUTPUT);
  pinMode(PINO_BIN1, OUTPUT); pinMode(PINO_BIN2, OUTPUT);
  ledcAttach(PINO_PWMA, 20000, 10);
  ledcAttach(PINO_PWMB, 20000, 10);
  frear();
}

// v de -1 a 1 (já compensado pela bateria)
void ponte(int pwm, int in1, int in2, float v) {
  if (v > 0.001f)       { digitalWrite(in1, HIGH); digitalWrite(in2, LOW); }
  else if (v < -0.001f) { digitalWrite(in1, LOW);  digitalWrite(in2, HIGH); }
  else                  { digitalWrite(in1, HIGH); digitalWrite(in2, HIGH); }   // freio
  float d = fabsf(v);
  if (d > PWM_TETO) d = PWM_TETO;
  ledcWrite(pwm, v == 0 ? 1023 : (uint32_t)(d * 1023.0f));
}

// Comando desejado das rodas (-1 a 1, referido a V_REF). A rampa de aceleração e a
// compensação da bateria ficam em atualizar_motores().
void motores(float esq, float dir) {
  alvo_esq = constrain(esq, -1.0f, 1.0f);
  alvo_dir = constrain(dir, -1.0f, 1.0f);
}

void parar_motores() { motores(0, 0); }

void frear() {                       // para já, sem rampa
  alvo_esq = alvo_dir = cmd_esq = cmd_dir = 0;
  ponte(PINO_PWMA, PINO_AIN1, PINO_AIN2, 0);
  ponte(PINO_PWMB, PINO_BIN1, PINO_BIN2, 0);
}

void atualizar_motores(float dt) {
  // limita a variação do comando: arrancar forte na rampa empina o robô (CALCULOS.md).
  // O limite da rampa vale só para a MÉDIA das rodas (é ela que acelera o robô para a
  // frente e levanta o nariz). A DIFERENÇA (direção) muda sempre no ritmo do plano: com a
  // direção limitada também, o robô demorava a corrigir e serpenteava na subida
  // (simulador: erro de +0,5 a -1,0 e rumo de +19° a -18° na rampa de 25°).
  float lim_med = (fabsf(inclinacao) > RAMPA_GRAUS ? RAMPA_MAX_DCMD_MS : 0.004f) * dt * 1000.0f;
  float lim_dif = 0.004f * dt * 1000.0f;
  float med = 0.5f * (cmd_esq + cmd_dir), dif = 0.5f * (cmd_esq - cmd_dir);
  med += constrain(0.5f * (alvo_esq + alvo_dir) - med, -lim_med, lim_med);
  dif += constrain(0.5f * (alvo_esq - alvo_dir) - dif, -lim_dif, lim_dif);
  cmd_esq = med + dif;
  cmd_dir = med - dif;
  float k = V_REF / max(vbat, 6.0f);  // bateria mais cheia -> duty menor (mesma velocidade)
  float e = cmd_esq * k, d = cmd_dir * k;
  if (INVERTE_ESQ) e = -e;
  if (INVERTE_DIR) d = -d;
  ponte(PINO_PWMA, PINO_AIN1, PINO_AIN2, e);
  ponte(PINO_PWMB, PINO_BIN1, PINO_BIN2, d);
  // odometria pelo comando (sem encoder): bom para distâncias curtas; ajuste MM_S_POR_UNIDADE
  odo_mm += 0.5f * (cmd_esq + cmd_dir) * MM_S_POR_UNIDADE * dt;
}

float ler_vbat() {
  uint32_t mv = 0;
  for (int i = 0; i < 4; i++) mv += analogReadMilliVolts(PINO_VBAT);
  return mv / 4.0f * (47.0f + 10.0f) / 10.0f / 1000.0f;
}
