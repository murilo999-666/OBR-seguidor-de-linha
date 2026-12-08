// ------------------------------------------------------------------ linha (5 TCRT5000, saída AO)
// O TCRT5000 do módulo puxa a saída AO para cima no preto (pouca luz volta) e para
// baixo no branco. Cada sensor é diferente: a calibração guarda o bruto no branco e
// no preto de cada um, girando o robô por cima da linha no primeiro INICIAR.
// Passo entre sensores: 15,6 mm. Linha: 19 mm.

void iniciar_linha() {
  analogReadResolution(12);
  for (int i = 0; i < 5; i++) {
    pinMode(PINOS_IR[i], INPUT);
    ir_branco[i] = 800;               // valores de partida (trocados na calibração)
    ir_preto[i] = 3000;
  }
}

void ler_linha() {
  float soma = 0, peso = 0;
  ir_npretos = 0;
  for (int i = 0; i < 5; i++) {
    ir_bruto[i] = analogRead(PINOS_IR[i]);
    float n = (float)(ir_bruto[i] - ir_branco[i]) / (float)(ir_preto[i] - ir_branco[i]);
    ir_n[i] = constrain(n, 0.0f, 1.0f);
    ir_p[i] = ir_n[i] > 0.5f;
    if (ir_p[i]) ir_npretos++;
    soma += ir_n[i] * (i - 2);
    peso += ir_n[i];
  }
  // Depois de balançar (lombada, borda de rampa, gangorra) os TCRT podem estar a 1 ou 2 mm
  // da lombada branca, e aí o branco perto demais lê escuro numa ponta. Essa leitura não
  // pode decidir para que lado a linha foi: o lado (erro_valido) só volta a valer quando a
  // linha aparecer limpa, 1 ou 2 sensores vizinhos no preto e as pontas no branco.
  // (Simulador, lombada de 8 mm: o robô ficou apoiado nela mais de 0,4 s, a arfagem
  // esqueceu, a ponta escura virou erro -0,88 e ele girou procurando curva em cima dela.)
  if (arfagem_mexeu()) {
    if (linha_limpa) rumo_pre_balanco = rumo;
    linha_limpa = false;
  } else if (!linha_limpa && !ir_p[0] && !ir_p[4] &&
             (ir_npretos == 1 || (ir_npretos == 2 && (ir_p[1] + ir_p[2] == 2 || ir_p[2] + ir_p[3] == 2)))) {
    linha_limpa = true;
  }
  erro_ant = erro;
  if (peso > 0.3f) {
    erro = (soma / peso) / 2.0f;      // -1 (linha na ponta esquerda) a +1 (ponta direita)
    if (!linha_limpa) return;
    if (ir_npretos <= 2) erro_valido = erro;   // guarda o lado da linha (sem cruzamento)
    // canto agudo (zigue-zague): na quina a linha nova corre ao longo da fileira e fica preto
    // do meio até UMA ponta (3 ou 4 sensores). Cruzamento tem as DUAS pontas no preto.
    else if (ir_p[0] != ir_p[4]) erro_valido = ir_p[4] ? 1.0f : -1.0f;
  }
}

// Gira ~30° para cada lado em cima da linha e guarda o menor e o maior valor de cada sensor.
void calibrar_linha_girando() {
  int mn[5], mx[5];
  for (int i = 0; i < 5; i++) { mn[i] = 4095; mx[i] = 0; }
  float r0 = rumo;
  const float alvos[3] = {30, -30, 0};
  for (int k = 0; k < 3; k++) {
    float alvo = r0 + alvos[k];
    unsigned long t0 = millis();
    while (fabsf((alvo - rumo)) > 2.0f && millis() - t0 < 2500) {
      float s = (alvo - rumo) > 0 ? 1.0f : -1.0f;
      motores(-s * 0.30f, s * 0.30f);
      tick();
      for (int i = 0; i < 5; i++) {
        int v = analogRead(PINOS_IR[i]);
        mn[i] = min(mn[i], v);
        mx[i] = max(mx[i], v);
      }
      delay(1);
    }
  }
  frear();
  bool ok = true;
  for (int i = 0; i < 5; i++) {
    if (mx[i] - mn[i] < 300) ok = false;   // não viu contraste: sensor alto demais ou sem linha
    ir_branco[i] = mn[i];
    ir_preto[i] = mx[i];
  }
  calibrado = ok;
  Serial.printf("Calibracao da linha %s:", ok ? "ok" : "RUIM (confira altura e fios)");
  for (int i = 0; i < 5; i++) Serial.printf(" %d-%d", ir_branco[i], ir_preto[i]);
  Serial.println();
  esperar_ms(150);
}

// Segue a linha com PD. Velocidade menor quando o erro é grande.
void seguir_pd(float base) {
  static unsigned long t_ant = 0;
  unsigned long agora = micros();
  float dt = (agora - t_ant) * 1e-6f;
  t_ant = agora;
  if (dt <= 0 || dt > 0.05f) dt = 0.002f;
  float d = (erro - erro_ant) / dt;
  float giro = KP * erro + KD * d;
  float b = base * (1.0f - 0.45f * fabsf(erro));
  motores(b + giro, b - giro);
}
