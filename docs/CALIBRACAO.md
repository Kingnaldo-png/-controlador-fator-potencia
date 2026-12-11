# Procedimento de Calibração

Execute **antes** de habilitar o chaveamento automático dos capacitores.
Use o sketch `firmware/CalibracaoSensores/` (banco forçado em OFF).

## Pré-requisitos

| ✓ | Item |
|---|------|
| ☐ | Circuito 5 V validado (`docs/PINAGEM_5V.md`) |
| ☐ | Circuito AC montado com disjuntor (`docs/PINAGEM_AC.md`) |
| ☐ | Multímetro e alicate amperímetro |
| ☐ | Carga **resistiva** pura (lâmpada halógena ~100 W ou ferro) |
| ☐ | Monitor Serial a **9600** baud |

## Etapa 1 — Ganho do ZMPT101B (trimpot)

| ✓ | Passo |
|---|-------|
| ☐ | Upload de `CalibracaoSensores` |
| ☐ | Ligar disjuntor; relés devem permanecer desligados |
| ☐ | No Serial, observar `A0 [min-max]` |
| ☐ | Girar o trimpot azul do ZMPT até min≈280 e max≈740 |
| ☐ | Confirmar que o máximo **varia** entre as linhas e não fica parado em ~780 |

O amplificador do módulo ZMPT101B, alimentado com 5 V, não passa de ~780 no ADC.
Se o máximo ficar sempre no mesmo valor, o pico da senoide está cortado: a tensão
lida fica errada e o FP não passa de ~0,98 mesmo com carga resistiva. O sketch
avisa com `A0 CORTANDO` no fim da linha.

## Etapa 2 — V_CAL e I_CAL

| ✓ | Passo |
|---|-------|
| ☐ | Ligar carga resistiva conhecida |
| ☐ | Medir tensão real com multímetro → V_real |
| ☐ | Medir corrente real com alicate → I_real |
| ☐ | Comparar com `V=` e `I=` no Serial |
| ☐ | Calcular os novos valores (fórmula abaixo) |
| ☐ | Digitar no Monitor Serial `v<valor>` e `i<valor>` (ex.: `v101.17`) |
| ☐ | Repetir até o Serial coincidir com os instrumentos (±2–3%) |

Fórmula:

- `novo V_CAL = V_CAL atual × (V multímetro / V Serial)`
- `novo I_CAL = I_CAL atual × (I alicate / I Serial)`

## Etapa 3 — ATRASO_V (defasagem dos sensores)

O sinal do ZMPT101B chega adiantado em relação ao ACS712 (cerca de 32° nesta bancada).
O firmware compensa atrasando a tensão em `ATRASO_V` amostras de 500 µs.

| ✓ | Passo |
|---|-------|
| ☐ | Manter carga resistiva (FP real = 1,00), **nunca** LED ou fluorescente |
| ☐ | Observar `FP=` no Serial (não é limitado a 1,000 neste sketch) |
| ☐ | Digitar `a<valor>` no Serial, ex.: `a2.6`, `a2.9`, `a3.2` |
| ☐ | Ficar com o valor que der o **FP mais alto**, entre 0,99 e 1,00 |

Se o FP aparecer acima de 1,00, a escala de tensão ou corrente ainda está errada: refaça a Etapa 2.

## Registro final (copiar para ControladorFP.ino)

| Parâmetro | Valor final | Data |
|-----------|-------------|------|
| V_CAL | 160.75 (trimpot reajustado para A0 ≈ 280–740) | 11/12/2026 |
| I_CAL | 11.17 | 11/12/2026 |
| ATRASO_V | 2.94 (FP ≈ 0,99 com lâmpada incandescente) | 11/12/2026 |
| Tensão da rede (127/220) | 128,7 V medido | |
| Modelo ACS712 (5A/20A) | | |
| Endereço I2C LCD | 0x27 / 0x3F | |

## Após calibrar

1. Cole os três valores em `firmware/ControladorFP/ControladorFP.ino`
2. Confirme `CONTROLE_AUTOMATICO = true`
3. Faça upload do `ControladorFP`
4. Siga `docs/TESTES.md`
