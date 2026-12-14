# Controlador Automático de Fator de Potência

Projeto didático monofásico (127 V / 220 V, 60 Hz) com **Arduino Uno**, sensores analógicos **ZMPT101B** + **ACS712**, LCD I2C e banco capacitivo binário de 5 estágios (1–2–4–8–15 μF).

Quando o FP indutivo cai abaixo de **0,92** (ANEEL), o firmware calcula a capacitância para alvo **0,95** e aciona a combinação de relés.

## Conteúdo do repositório

```
controlador-fator-potencia/
├── README.md
├── docs/
│   ├── BOM.md              ← checklist de compras
│   ├── SETUP_IDE.md        ← Arduino IDE + bibliotecas
│   ├── PINAGEM_5V.md       ← montagem lado 5 V
│   ├── PINAGEM_AC.md       ← montagem lado rede AC
│   ├── CALIBRACAO.md       ← trimpot + V_CAL / I_CAL / ATRASO_V
│   └── TESTES.md           ← ensaios com carga indutiva
├── firmware/
│   ├── ControladorFP/      ← firmware completo
│   └── CalibracaoSensores/ ← sketch auxiliar (banco OFF)
├── scripts/
│   ├── compilar.ps1        ← valida build no Uno
│   └── upload.ps1          ← grava sketch na porta COM
└── apresentacao/
    ├── Controlador_FP_Apresentacao.pptx  ← slides (roteiro nas anotações)
    ├── gerar_midia.py      ← GIFs, diagramas e gráficos (midia/)
    └── gerar_pptx.py       ← monta o PowerPoint
```

## Compilar / gravar

```powershell
cd C:\Users\DEIAF\Projects\controlador-fator-potencia
.\scripts\compilar.ps1
.\scripts\upload.ps1 -Sketch CalibracaoSensores -Port COMx
.\scripts\upload.ps1 -Sketch ControladorFP -Port COMx
```

## Ordem de execução (passo a passo)

1. Comprar materiais — `docs/BOM.md`
2. Instalar IDE e bibliotecas — `docs/SETUP_IDE.md`
3. Montar só 5 V e validar LCD/Serial — `docs/PINAGEM_5V.md`
4. Montar potência AC (disjuntor desligado) — `docs/PINAGEM_AC.md`
5. Calibrar com `CalibracaoSensores` — `docs/CALIBRACAO.md`
6. Gravar `ControladorFP` e testar — `docs/TESTES.md`

## Pinagem rápida

| Função | Pino |
|--------|------|
| ZMPT101B OUT | A0 |
| ACS712 OUT | A1 |
| LCD SDA / SCL | A4 / A5 |
| Relés 1…5 (1/2/4/8/15 μF) | D4…D8 |
| Relé | LOW = ligado |

## Segurança

Há tensão de rede. Trabalhe com o disjuntor desligado ao alterar fiação; isole fase/neutro do lado 5 V; não toque bornes energizados. Capacitores AC devem ser permanentes (250 V ou 440 VAC).

## Bibliotecas

- hd44780 (Bill Perry), para o LCD I2C
