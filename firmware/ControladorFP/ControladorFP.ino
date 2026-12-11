/*
 * Controlador Automático de Fator de Potência
 * Arduino Uno + ZMPT101B (A0) + ACS712 (A1) + LCD I2C + banco binário 5 estágios
 *
 * Biblioteca: hd44780 (Bill Perry)
 * Relés: lógica invertida (LOW = ligado)
 *
 * V_CAL, I_CAL e ATRASO_V vêm do sketch CalibracaoSensores (docs/CALIBRACAO.md)
 */

#include <Wire.h>
#include <hd44780.h>
#include <hd44780ioClass/hd44780_I2Cexp.h>

hd44780_I2Cexp lcd;
bool lcdOk = false;

const int PINO_TENSAO = A0;
const int PINO_CORRENTE = A1;

// Constantes de calibração (copiar do CalibracaoSensores)
float V_CAL = 101.17;
float I_CAL = 11.17;
float ATRASO_V = 2.94; // atraso da tensão, em amostras de 500 us

// Precisa ser igual ao CalibracaoSensores para o ATRASO_V valer o mesmo tempo
const unsigned long PERIODO_AMOSTRA_US = 500;
const int AMOSTRAS_POR_JANELA = 667; // ~20 ciclos de 60 Hz
const int TAM_BUFFER_V = 16;         // potência de 2 (índice com & 15)

const int NUM_ESTAGIOS = 5;
const int pinosRele[NUM_ESTAGIOS] = {4, 5, 6, 7, 8};
const int valorCap_uF[NUM_ESTAGIOS] = {1, 2, 4, 8, 15}; // total = 30 uF
const int CAP_MAX_uF = 30;

const float FP_MINIMO = 0.92;  // limite ANEEL
const float FP_ALVO = 0.95;    // alvo após correção
const float FP_MAX_CAP = 0.98; // evita sobrecompensação capacitiva
const float FREQ_REDE = 60.0;
const unsigned long INTERVALO_CONTROLE = 3000; // ms entre manobras

// true = chaveia capacitores; false = só mede
const bool CONTROLE_AUTOMATICO = true;

int capAtual_uF = 0;
unsigned long ultimoAjuste = 0;

float offsetV = 512.0;
float offsetI = 512.0;
float Vrms = 0, Irms = 0, potAtiva = 0, potAparente = 0, fatorPot = 0;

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

  int k = (int)ATRASO_V;
  float f = ATRASO_V - k;

  float bufV[TAM_BUFFER_V];
  int idx = 0;
  double somaV2 = 0, somaI2 = 0, somaP = 0;
  long somaBrutoV = 0, somaBrutoI = 0;
  int validas = 0;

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

void acionarBanco(int capDesejado_uF) {
  if (capDesejado_uF < 0) capDesejado_uF = 0;
  if (capDesejado_uF > CAP_MAX_uF) capDesejado_uF = CAP_MAX_uF;
  capAtual_uF = capDesejado_uF;

  int restante = capAtual_uF;
  // Guloso: maior → menor (15, 8, 4, 2, 1)
  for (int i = NUM_ESTAGIOS - 1; i >= 0; i--) {
    if (restante >= valorCap_uF[i]) {
      digitalWrite(pinosRele[i], LOW);  // liga
      restante -= valorCap_uF[i];
    } else {
      digitalWrite(pinosRele[i], HIGH); // desliga
    }
  }
}

void atualizarLCD(float vrms, float irms, float fp) {
  if (!lcdOk) return;
  lcd.setCursor(0, 0);
  lcd.print("V:");
  lcd.print(vrms, 0);
  lcd.print(" I:");
  lcd.print(irms, 2);
  lcd.print("A   ");

  lcd.setCursor(0, 1);
  lcd.print("FP:");
  lcd.print(fp, 2);
  lcd.print(" C:");
  lcd.print(capAtual_uF);
  lcd.print("uF  ");
}

void setup() {
  Serial.begin(9600);

  for (int i = 0; i < NUM_ESTAGIOS; i++) {
    pinMode(pinosRele[i], OUTPUT);
    digitalWrite(pinosRele[i], HIGH); // desligado (lógica invertida)
  }
  capAtual_uF = 0;

  if (lcd.begin(16, 2) == 0) {
    lcdOk = true;
    lcd.backlight();
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Controlador FP");
    lcd.setCursor(0, 1);
    lcd.print("Iniciando...");
  } else {
    Serial.println(F("LCD nao encontrado (VCC 5V, GND, SDA A4, SCL A5)."));
  }

  medir();
  medir();

  if (lcdOk) lcd.clear();
  ultimoAjuste = millis();
}

void loop() {
  medir();

  float vrms = Vrms;
  float irms = Irms;
  float p = potAtiva;
  float s = potAparente;
  float fp = fatorPot;

  if (isnan(fp) || isinf(fp) || s < 1.0) {
    fp = 1.0;
  }
  if (fp > 1.0) fp = 1.0;
  if (fp < 0.0) fp = 0.0;

  atualizarLCD(vrms, irms, fp);

  Serial.print("V=");
  Serial.print(vrms, 1);
  Serial.print(" I=");
  Serial.print(irms, 3);
  Serial.print(" P=");
  Serial.print(p, 1);
  Serial.print(" S=");
  Serial.print(s, 1);
  Serial.print(" FP=");
  Serial.print(fp, 3);
  Serial.print(" C=");
  Serial.print(capAtual_uF);
  Serial.println("uF");

  if (!CONTROLE_AUTOMATICO) {
    return;
  }

  unsigned long agora = millis();
  if (agora - ultimoAjuste < INTERVALO_CONTROLE) {
    return;
  }

  // Sobrecompensação: reduzir banco
  if (fp > FP_MAX_CAP && capAtual_uF > 0) {
    int novo = capAtual_uF - 1;
    if (novo < 0) novo = 0;
    acionarBanco(novo);
    ultimoAjuste = agora;
    return;
  }

  // Correção indutiva: FP abaixo do mínimo ANEEL
  if (fp < FP_MINIMO && p > 5.0 && vrms > 50.0) {
    float fp1 = fp;
    if (fp1 < 0.05) fp1 = 0.05; // evita acos/tan extremos

    float qc = p * (tan(acos(fp1)) - tan(acos(FP_ALVO)));
    if (qc < 0) qc = 0;

    float denom = 2.0 * PI * FREQ_REDE * vrms * vrms;
    float creq_uF = 0;
    if (denom > 0) {
      creq_uF = (qc / denom) * 1e6;
    }

    // Sensores a montante: soma capacitância já conectada
    int alvo = (int)(capAtual_uF + creq_uF + 0.5);
    if (alvo > CAP_MAX_uF) alvo = CAP_MAX_uF;
    if (alvo < 0) alvo = 0;

    if (alvo != capAtual_uF) {
      acionarBanco(alvo);
      ultimoAjuste = agora;
      Serial.print("Ajuste Qc=");
      Serial.print(qc, 1);
      Serial.print(" VAr -> C=");
      Serial.print(alvo);
      Serial.println("uF");
    } else {
      ultimoAjuste = agora;
    }
    return;
  }

  // FP entre o alvo e o limite de sobrecompensação: mantém o banco
  if (fp >= FP_ALVO && capAtual_uF > 0 && fp < FP_MAX_CAP) {
    ultimoAjuste = agora;
  }
}
