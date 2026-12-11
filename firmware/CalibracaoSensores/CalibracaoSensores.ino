/*
 * Calibração — ZMPT101B (A0) + ACS712 (A1). Não precisa de biblioteca.
 *
 * Os relés D4–D8 ficam desligados o tempo todo.
 * Monitor Serial a 9600, com "New Line" selecionado.
 *
 * Etapas:
 * 1) Trimpot do ZMPT: faixa [min-max] de A0 perto de 280–740.
 *    O amplificador do módulo não passa de ~780; se o máximo ficar parado
 *    nesse valor, a senoide está cortada e o FP nunca chega a 1.
 * 2) Carga resistiva ligada: ajuste V_CAL e I_CAL até bater com multímetro/alicate.
 * 3) Mesma carga: ajuste ATRASO_V até o FP ficar o mais perto possível de 1,000.
 *
 * Ajuste ao vivo pelo Monitor Serial (sem reenviar o sketch):
 *   v101.17  → muda V_CAL
 *   i11.17   → muda I_CAL
 *   a2.94    → muda ATRASO_V
 * Depois copie os valores finais para ControladorFP.ino.
 */

const int PINO_TENSAO = A0;
const int PINO_CORRENTE = A1;
const int pinosRele[] = {4, 5, 6, 7, 8};

// --- AJUSTE AQUI DURANTE A CALIBRAÇÃO ---
float V_CAL = 160.75;
float I_CAL = 11.17;
float ATRASO_V = 2.94; // atraso da tensão, em amostras de 500 us

// Amostragem em ritmo fixo: o atraso vale o mesmo tempo aqui e no ControladorFP
const unsigned long PERIODO_AMOSTRA_US = 500;
const int AMOSTRAS_POR_JANELA = 667; // ~20 ciclos de 60 Hz
const int TAM_BUFFER_V = 16;         // potência de 2 (índice com & 15)

float offsetV = 512.0;
float offsetI = 512.0;
float Vrms = 0, Irms = 0, potAtiva = 0, potAparente = 0, fatorPot = 0;
int a0Min = 0, a0Max = 0;

long lerVccMilivolts() {
  ADMUX = _BV(REFS0) | _BV(MUX3) | _BV(MUX2) | _BV(MUX1);
  delay(2);
  ADCSRA |= _BV(ADSC);
  while (bit_is_set(ADCSRA, ADSC));
  long resultado = ADCL;
  resultado |= ADCH << 8;
  return 1126400L / resultado;
}

void medir() {
  long vcc = lerVccMilivolts();
  analogRead(PINO_TENSAO);
  analogRead(PINO_CORRENTE);

  if (ATRASO_V < 0) ATRASO_V = 0;
  if (ATRASO_V > TAM_BUFFER_V - 3) ATRASO_V = TAM_BUFFER_V - 3;
  int k = (int)ATRASO_V;
  float f = ATRASO_V - k;

  float bufV[TAM_BUFFER_V];
  int idx = 0;
  double somaV2 = 0, somaI2 = 0, somaP = 0;
  long somaBrutoV = 0, somaBrutoI = 0;
  int validas = 0;
  a0Min = 1023;
  a0Max = 0;

  unsigned long proxima = micros();
  for (int n = 0; n < AMOSTRAS_POR_JANELA + TAM_BUFFER_V; n++) {
    while ((long)(micros() - proxima) < 0) {}
    proxima += PERIODO_AMOSTRA_US;

    int brutoV = analogRead(PINO_TENSAO);
    int brutoI = analogRead(PINO_CORRENTE);
    float v = brutoV - offsetV;
    float i = brutoI - offsetI;
    bufV[idx] = v;

    if (n >= TAM_BUFFER_V) {
      float vk = bufV[(idx - k) & (TAM_BUFFER_V - 1)];
      float vk1 = bufV[(idx - k - 1) & (TAM_BUFFER_V - 1)];
      float vAtrasada = vk + f * (vk1 - vk);
      somaV2 += v * v;
      somaI2 += i * i;
      somaP += vAtrasada * i;
      somaBrutoV += brutoV;
      somaBrutoI += brutoI;
      if (brutoV < a0Min) a0Min = brutoV;
      if (brutoV > a0Max) a0Max = brutoV;
      validas++;
    }
    idx = (idx + 1) & (TAM_BUFFER_V - 1);
  }

  float vRatio = V_CAL * ((vcc / 1000.0) / 1024.0);
  float iRatio = I_CAL * ((vcc / 1000.0) / 1024.0);
  Vrms = vRatio * sqrt(somaV2 / validas);
  Irms = iRatio * sqrt(somaI2 / validas);
  potAtiva = vRatio * iRatio * somaP / validas;
  potAparente = Vrms * Irms;
  fatorPot = (potAparente > 0.5) ? potAtiva / potAparente : 0;

  offsetV = (float)somaBrutoV / validas;
  offsetI = (float)somaBrutoI / validas;
}

void lerComandoSerial() {
  if (!Serial.available()) return;
  String linha = Serial.readStringUntil('\n');
  linha.trim();
  if (linha.length() < 2) return;

  char cmd = tolower(linha.charAt(0));
  float valor = linha.substring(1).toFloat();

  if (cmd == 'v') {
    V_CAL = valor;
  } else if (cmd == 'i') {
    I_CAL = valor;
  } else if (cmd == 'a') {
    ATRASO_V = valor;
  } else {
    Serial.println(F("Comando invalido. Use v<valor>, i<valor> ou a<valor>."));
    return;
  }
  Serial.print(F(">> Novo valor: V_CAL="));
  Serial.print(V_CAL, 2);
  Serial.print(F(" I_CAL="));
  Serial.print(I_CAL, 2);
  Serial.print(F(" ATRASO_V="));
  Serial.println(ATRASO_V, 2);
}

void setup() {
  Serial.begin(9600);
  Serial.setTimeout(50);

  for (int i = 0; i < 5; i++) {
    pinMode(pinosRele[i], OUTPUT);
    digitalWrite(pinosRele[i], HIGH);
  }

  Serial.println(F("=== Calibracao Sensores FP ==="));
  Serial.println(F("Reles D4-D8 desligados."));
  Serial.println(F("Ajuste ao vivo: v<valor> (V_CAL), i<valor> (I_CAL), a<valor> (ATRASO_V)"));

  medir();
  medir();
}

void loop() {
  lerComandoSerial();
  medir();

  Serial.print(F("A0 ["));
  Serial.print(a0Min);
  Serial.print(F("-"));
  Serial.print(a0Max);
  Serial.print(F("] | V="));
  Serial.print(Vrms, 1);
  Serial.print(F(" I="));
  Serial.print(Irms, 3);
  Serial.print(F(" P="));
  Serial.print(potAtiva, 1);
  Serial.print(F(" FP="));
  Serial.print(fatorPot, 3);
  Serial.print(F(" | V_CAL="));
  Serial.print(V_CAL, 2);
  Serial.print(F(" I_CAL="));
  Serial.print(I_CAL, 2);
  Serial.print(F(" ATRASO_V="));
  Serial.print(ATRASO_V, 2);
  if (a0Max >= 760 || a0Min <= 20) {
    Serial.print(F("  <- A0 CORTANDO: gire o trimpot do ZMPT para reduzir"));
  }
  Serial.println();
}
