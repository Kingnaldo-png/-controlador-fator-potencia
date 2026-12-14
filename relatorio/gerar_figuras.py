"""Figuras do relatório (tema claro) em relatorio/midia."""

import os
import sys
from pathlib import Path

AQUI = Path(__file__).parent
os.environ["MIDIA_TEMA"] = "claro"
os.environ["MIDIA_SAIDA"] = str(AQUI / "midia")
sys.path.insert(0, str(AQUI.parent / "apresentacao"))

import gerar_midia as gm  # noqa: E402
from gerar_midia import (AMBER, BLUE, FG, GRAY, GREEN, MUTED, PANEL, PURPLE, RED, TEAL, bloco,  # noqa: E402
                         eixo_diagrama, nova_fig, salvar_png, seta)
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle  # noqa: E402


def ciclo_vida():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    fases = [
        ("1. Concepção", "necessidade · requisitos\ncliente + equipe", GREEN),
        ("2. Especificação", "RF / RNF · casos de uso\nanalista de sistemas", GREEN),
        ("3. Arquitetura", "HW + SW · escolha do MCU\nprojetista", BLUE),
        ("4. Simulação", "Proteus · Wokwi · Tinkercad\nengenheiro", BLUE),
        ("5. Prototipação", "montagem + firmware\ndesenvolvedor", TEAL),
        ("6. Integração", "sensores · atuadores · rede\ndesenvolvedor", TEAL),
        ("7. Verificação e\nvalidação", "testes · calibração\nequipe de testes + cliente", PURPLE),
        ("8. Certificação", "NBR 5410 · IEC 61010\nIEC 61000 · INMETRO · ANATEL", AMBER),
        ("9. Produção", "PCB · caixa · lote\nfabricante", AMBER),
        ("10. Operação e\nmanutenção", "instalação · ART · suporte\neletricista + usuário", RED),
        ("11. Descarte", "reciclagem (PNRS)\ncapacitores e placas", GRAY),
    ]
    pos = [(0.3, 6.3), (3.5, 6.3), (6.7, 6.3), (9.9, 6.3), (13.1, 6.3),
           (13.1, 3.6), (9.9, 3.6), (6.7, 3.6), (3.5, 3.6), (0.3, 3.6), (0.3, 0.9)]
    w, h = 2.7, 1.9
    for (t, s, c), (x, y) in zip(fases, pos):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=PANEL, ec=c, lw=2.2))
        ax.text(x + w / 2, y + h * 0.70, t, ha="center", va="center", fontsize=12.5, weight="bold", color=FG)
        ax.text(x + w / 2, y + h * 0.27, s, ha="center", va="center", fontsize=9.5, color=MUTED)
    for k in range(4):
        x, y = pos[k]
        seta(ax, (x + w, y + h / 2), (pos[k + 1][0], y + h / 2), FG)
    seta(ax, (13.1 + w / 2, 6.3), (13.1 + w / 2, 3.6 + h), FG)
    for k in range(5, 9):
        x, y = pos[k]
        seta(ax, (x, y + h / 2), (pos[k + 1][0] + w, y + h / 2), FG)
    seta(ax, (0.3 + w / 2, 3.6), (0.3 + w / 2, 0.9 + h), FG)
    seta(ax, (9.9 + w / 2, 3.6 + h), (9.9 + w / 2, 6.3), RED, "falhou → corrigir", fs=10, desloc=(1.1, 0),
         estilo="-|>")
    ax.text(9.5, 1.85, "Fases 1–7 executadas neste projeto (protótipo acadêmico).\n"
                       "Fases 8–11 descrevem o que um produto comercial ainda exigiria.",
            ha="center", va="center", fontsize=12.5, color=FG)
    salvar_png(fig, "ciclo_vida.png")


def ator(ax, x, y, nome, cor):
    ax.add_patch(Ellipse((x, y + 1.0), 0.45, 0.45, fc="white", ec=cor, lw=2))
    ax.plot([x, x], [y + 0.78, y + 0.15], color=cor, lw=2)
    ax.plot([x - 0.4, x + 0.4], [y + 0.55, y + 0.55], color=cor, lw=2)
    ax.plot([x, x - 0.3], [y + 0.15, y - 0.35], color=cor, lw=2)
    ax.plot([x, x + 0.3], [y + 0.15, y - 0.35], color=cor, lw=2)
    ax.text(x, y - 0.7, nome, ha="center", va="center", fontsize=12, weight="bold", color=FG)


def casos_uso():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    ax.add_patch(Rectangle((3.3, 0.35), 9.4, 8.3, fc="white", ec=FG, lw=1.8))
    ax.text(8.0, 8.3, "Sistema CAFP", ha="center", fontsize=14, weight="bold", color=FG)
    casos = [
        ("UC01 Medir V, I, P, S e FP", 7.3),
        ("UC02 Exibir no LCD / Serial", 6.2),
        ("UC03 Corrigir FP automaticamente", 5.1),
        ("UC04 Monitorar pelo app", 4.0),
        ("UC05 Comandar banco (modo manual)", 2.9),
        ("UC06 Calibrar sensores", 1.8),
        ("UC07 Simular sem hardware", 0.85),
    ]
    for t, y in casos:
        ax.add_patch(Ellipse((8.0, y), 5.6, 0.85, fc=PANEL, ec=BLUE, lw=1.8))
        ax.text(8.0, y, t, ha="center", va="center", fontsize=11.5, color=FG)
    ator(ax, 1.4, 5.6, "Usuário /\noperador", GREEN)
    ator(ax, 1.4, 1.6, "Técnico de\ncalibração", PURPLE)
    ator(ax, 14.6, 5.9, "Rede elétrica\n+ carga", RED)
    ator(ax, 14.6, 1.9, "Temporizador\n(3 s)", AMBER)
    for y in (6.2, 4.0, 2.9, 0.85):
        ax.plot([1.85, 5.2], [6.1, y], color=GREEN, lw=1.2)
    ax.plot([1.85, 5.2], [2.1, 1.8], color=PURPLE, lw=1.2)
    for y in (7.3, 5.1):
        ax.plot([14.15, 10.8], [6.4, y], color=RED, lw=1.2)
    ax.plot([14.15, 10.8], [2.4, 5.1], color=AMBER, lw=1.2)
    for y_de in (6.2, 5.1):
        ax.annotate("", xy=(5.3, 7.2), xytext=(5.25, y_de),
                    arrowprops=dict(arrowstyle="-|>", color=MUTED, ls="--", connectionstyle="arc3,rad=-0.35"))
    ax.text(4.0, 6.75, "«include»", fontsize=9, color=MUTED, va="center", rotation=90)
    salvar_png(fig, "casos_uso.png")


def sequencia():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    linhas = [("Carga /\nRede", 1.2, RED), ("Sensores\nZMPT·ACS", 3.6, TEAL), ("Arduino\nUno", 6.2, GREEN),
              ("Relés +\nbanco", 8.8, AMBER), ("ESP32", 11.3, PURPLE), ("App\nFlutter", 14.2, BLUE)]
    for nome, x, c in linhas:
        ax.add_patch(FancyBboxPatch((x - 0.85, 7.7), 1.7, 1.0, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=PANEL, ec=c, lw=2))
        ax.text(x, 8.2, nome, ha="center", va="center", fontsize=11, weight="bold", color=FG)
        ax.plot([x, x], [7.7, 0.3], color=GRAY, lw=1.2, ls="--")
    msgs = [
        (1.2, 3.6, 7.2, "tensão e corrente da carga", RED),
        (3.6, 6.2, 6.7, "sinais 0–5 V (A0, A1) · 2 kHz", TEAL),
        (6.2, 6.2, 6.2, "medir(): V, I, P, S, FP (333 ms)", GREEN),
        (6.2, 11.3, 5.6, "$V,I,P,S,FP,C,AUTO,... (UART)", PURPLE),
        (14.2, 11.3, 5.0, "GET /api/status (1 s)", BLUE),
        (11.3, 14.2, 4.5, "JSON com as medidas", PURPLE),
        (6.2, 6.2, 3.95, "FP < 0,92 por 3 s → calcula C", GREEN),
        (6.2, 8.8, 3.1, "D4–D8 LOW (binário)", GREEN),
        (8.8, 1.2, 2.5, "capacitores em paralelo → Q diminui", AMBER),
        (14.2, 11.3, 2.0, "POST /api/mode · /api/cap", BLUE),
        (11.3, 6.2, 1.5, "MODE:MAN / CAP:n (UART)", PURPLE),
        (6.2, 8.8, 0.9, "aciona a combinação pedida", GREEN),
    ]
    for x1, x2, y, t, c in msgs:
        if x1 == x2:
            ax.add_patch(Rectangle((x1 - 0.12, y - 0.25), 0.24, 0.5, fc=c, ec=c))
            ax.text(x1 + 0.3, y, t, fontsize=10.5, color=c, va="center")
        else:
            seta(ax, (x1, y), (x2, y), c, t, fs=10.5, desloc=(0, 0.2), lw=1.6)
    salvar_png(fig, "sequencia.png")


def graf_simulacao():
    serie = gm.simular_controle()
    t = [s[0] for s in serie]
    fp = [s[1] for s in serie]
    cap = [s[2] for s in serie]
    fig = nova_fig(12, 5.5)
    ax = fig.add_axes([0.08, 0.14, 0.82, 0.8])
    ax.step(t, fp, where="post", color=BLUE, lw=3, label="FP")
    ax.axhline(0.92, color=RED, ls="--", lw=1.5)
    ax.text(0.3, 0.925, "mínimo ANEEL 0,92", color=RED, fontsize=12)
    ax.axhline(0.95, color=GREEN, ls=":", lw=1.5)
    ax.text(0.3, 0.955, "alvo 0,95", color=GREEN, fontsize=12)
    ax.set_ylim(0.75, 1.02)
    ax.set_xlabel("tempo (s)")
    ax.set_ylabel("fator de potência")
    ax.grid(color=GRAY, alpha=0.3)
    ax2 = ax.twinx()
    ax2.step(t, cap, where="post", color=AMBER, lw=2.5, label="C ligada (µF)")
    ax2.set_ylim(0, 32)
    ax2.set_ylabel("capacitância ligada (µF)", color=AMBER)
    ax.annotate("motor liga em t = 7 s", xy=(7, 0.814), xytext=(10, 0.79), fontsize=12, color=FG,
                arrowprops=dict(arrowstyle="->", color=FG))
    l1, n1 = ax.get_legend_handles_labels()
    l2, n2 = ax2.get_legend_handles_labels()
    ax.legend(l1 + l2, n1 + n2, loc="lower right", fontsize=12, facecolor="white", edgecolor=GRAY)
    salvar_png(fig, "graf_simulacao.png")


TODAS = [gm.diag_arquitetura, gm.diag_potencia, gm.diag_pinagem, gm.diag_fluxograma, gm.diag_medicao,
         gm.diag_divisor, gm.graf_fase_cal, gm.graf_evolucao, ciclo_vida, casos_uso, sequencia, graf_simulacao]

if __name__ == "__main__":
    for f in TODAS:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]:
            f()
