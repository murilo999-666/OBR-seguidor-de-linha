// ------------------------------------------------------------------ ultrassom (2 HC-SR04)
// O HC-SR04 é de 5 V: o ECHO passa por um divisor 1k/2k2 (5 V -> 3,4 V) antes do ESP32.
// Um de cada vez, a cada 30 ms (um ouvindo o eco do outro dá leitura falsa).
// pulseIn espera no máximo 5 ms (= 85 cm): o robô anda menos de 1 mm nesse tempo.

void iniciar_ultrassom() {
  pinMode(PINO_TRIG_F, OUTPUT); pinMode(PINO_ECHO_F, INPUT);
  pinMode(PINO_TRIG_L, OUTPUT); pinMode(PINO_ECHO_L, INPUT);
  digitalWrite(PINO_TRIG_F, LOW);
  digitalWrite(PINO_TRIG_L, LOW);
}

int medir_mm(int trig, int echo) {
  digitalWrite(trig, LOW);
  delayMicroseconds(2);
  digitalWrite(trig, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig, LOW);
  unsigned long us = pulseIn(echo, HIGH, 5000);
  if (us == 0) return -1;
  return (int)(us * 0.1715f);         // 343 m/s, ida e volta
}



void atualizar_ultrassom() {
  static unsigned long t = 0;
  static bool vez_lado = false;
  if (millis() - t < 30) return;
  t = millis();
  if (usar_lado && vez_lado) dist_lado = medir_mm(PINO_TRIG_L, PINO_ECHO_L);
  else dist_frente = medir_mm(PINO_TRIG_F, PINO_ECHO_F);
  vez_lado = usar_lado ? !vez_lado : false;
}
