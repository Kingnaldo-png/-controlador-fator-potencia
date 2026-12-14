"""Gera GIFs, diagramas e gráficos usados na apresentação (apresentacao/midia)."""

import io
import math
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image

# MIDIA_TEMA=claro gera as figuras com fundo branco (relatório impresso)
SAIDA = Path(os.environ.get("MIDIA_SAIDA", Path(__file__).parent / "midia"))
SAIDA.mkdir(parents=True, exist_ok=True)

if os.environ.get("MIDIA_TEMA") == "claro":
    BG = "#FFFFFF"
    PANEL = "#F1F5F9"
    FG = "#0F172A"
    MUTED = "#475569"
    AMBER = "#B45309"
    TEAL = "#0F766E"
    BLUE = "#1D4ED8"
    RED = "#B91C1C"
    GREEN = "#15803D"
    PURPLE = "#6D28D9"
    GRAY = "#94A3B8"
else:
    BG = "#0F172A"
    PANEL = "#1E293B"
    FG = "#E2E8F0"
    MUTED = "#94A3B8"
    AMBER = "#F59E0B"
    TEAL = "#2DD4BF"
    BLUE = "#60A5FA"
    RED = "#F87171"
    GREEN = "#4ADE80"
    PURPLE = "#A78BFA"
    GRAY = "#475569"

ESTAGIOS = [1, 2, 4, 8, 15]
VAR_POR_UF = 2 * math.pi * 60 * 127**2 * 1e-6

plt.rcParams.update({
    "font.family": "Segoe UI",
    "font.size": 13,
    "text.color": FG,
    "axes.labelcolor": FG,
    "axes.edgecolor": GRAY,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.facecolor": BG,
    "figure.facecolor": BG,
    "savefig.facecolor": BG,
})


def nova_fig(w=9.6, h=5.4):
    fig = plt.figure(figsize=(w, h), dpi=100)
    return fig


def fig_para_img(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def salvar_gif(frames, nome, ms=120, pausa_final=1500):
    pal = frames[len(frames) // 2].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    dur = [ms] * len(q)
    dur[-1] = pausa_final
    q[0].save(SAIDA / nome, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True)
    print("gif", nome, len(frames))


def salvar_png(fig, nome):
    fig.savefig(SAIDA / nome, dpi=130)
    plt.close(fig)
    print("png", nome)


def bloco(ax, x, y, w, h, texto, cor, fs=12, sub=None, preenchido=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=PANEL if preenchido else BG, ec=cor, lw=2.2))
    if sub:
        ax.text(x + w / 2, y + h * 0.62, texto, ha="center", va="center", fontsize=fs, color=FG, weight="bold")
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=fs - 3, color=MUTED)
    else:
        ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, color=FG, weight="bold")


def seta(ax, p1, p2, cor, texto=None, fs=10, desloc=(0, 0.18), estilo="-|>", lw=2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=estilo, mutation_scale=16, color=cor, lw=lw))
    if texto:
        mx, my = (p1[0] + p2[0]) / 2 + desloc[0], (p1[1] + p2[1]) / 2 + desloc[1]
        ax.text(mx, my, texto, ha="center", va="center", fontsize=fs, color=cor)


def eixo_diagrama(fig, xlim=(0, 16), ylim=(0, 9)):
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return ax


def combinacao(c):
    ativo = [False] * 5
    r = c
    for k in range(4, -1, -1):
        if r >= ESTAGIOS[k]:
            ativo[k] = True
            r -= ESTAGIOS[k]
    return ativo


# ---------------------------------------------------------------- GIFs

def gif_defasagem():
    t = np.linspace(0, 2 / 60, 600)
    w = 2 * math.pi * 60
    fases = list(np.linspace(0, 60, 22)) + [60] * 6 + list(np.linspace(60, 0, 22)) + [0] * 4
    frames = []
    for phi in fases:
        fig = nova_fig()
        ax = fig.add_axes([0.07, 0.14, 0.9, 0.7])
        v = np.sin(w * t)
        i = 0.8 * np.sin(w * t - math.radians(phi))
        p = v * i
        ax.fill_between(t * 1000, p, 0, where=p >= 0, color=AMBER, alpha=0.25, lw=0)
        ax.fill_between(t * 1000, p, 0, where=p < 0, color=RED, alpha=0.35, lw=0)
        ax.plot(t * 1000, v, color=BLUE, lw=2.6, label="tensão v(t)")
        ax.plot(t * 1000, i, color=TEAL, lw=2.6, label="corrente i(t)")
        ax.plot(t * 1000, p, color=AMBER, lw=1.4, ls="--", label="potência p(t) = v·i")
        ax.axhline(0, color=GRAY, lw=1)
        ax.set_ylim(-1.2, 1.2)
        ax.set_xlim(0, 33.3)
        ax.set_xlabel("tempo (ms) — rede de 60 Hz")
        ax.set_yticks([])
        ax.legend(loc="lower left", fontsize=10, facecolor=PANEL, edgecolor=GRAY, ncol=3)
        fp = math.cos(math.radians(phi))
        cor = GREEN if fp >= 0.95 else (AMBER if fp >= 0.92 else RED)
        fig.text(0.07, 0.9, f"Defasagem φ = {phi:4.1f}°", fontsize=20, weight="bold")
        fig.text(0.55, 0.9, f"FP = cos φ = {fp:.3f}", fontsize=20, weight="bold", color=cor)
        fig.text(0.97, 0.03, "áreas vermelhas = energia que volta para a rede", ha="right", fontsize=10, color=RED)
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_defasagem.gif", ms=110, pausa_final=110)


def desenhar_triangulo(ax, P, Q, escala):
    S = math.hypot(P, Q)
    x0, y0 = 1.0, 1.0
    px = x0 + P * escala
    qy = y0 + Q * escala
    ax.add_patch(Polygon([[x0, y0], [px, y0], [px, qy]], closed=True, fc=BLUE, alpha=0.12, ec="none"))
    ax.annotate("", xy=(px, y0), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=3))
    ax.annotate("", xy=(px, qy), xytext=(px, y0), arrowprops=dict(arrowstyle="-|>", color=RED, lw=3))
    ax.annotate("", xy=(px, qy), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=3))
    ax.text((x0 + px) / 2, y0 - 0.35, f"P = {P:.0f} W", ha="center", color=GREEN, fontsize=14, weight="bold")
    ax.text(px + 0.15, (y0 + qy) / 2, f"Q = {Q:.0f} VAr", ha="left", va="center", color=RED, fontsize=14, weight="bold")
    ang = math.degrees(math.atan2(Q, P))
    ax.text((x0 + px) / 2 - 0.4, (y0 + qy) / 2 + 0.35, f"S = {S:.0f} VA", ha="right", color=AMBER, fontsize=14,
            weight="bold", rotation=ang * 0.0)
    from matplotlib.patches import Arc
    ax.add_patch(Arc((x0, y0), 1.6, 1.6, theta1=0, theta2=ang, color=FG, lw=1.5))
    ax.text(x0 + 0.95, y0 + 0.18, "φ", fontsize=14)


def gif_triangulo():
    P = 350.0
    Q_motor = 250.0
    passos = []
    for c in [0] * 8 + list(range(0, 23)) + [22] * 12:
        passos.append(c)
    frames = []
    for c in passos:
        Q = Q_motor - c * VAR_POR_UF
        fp = P / math.hypot(P, Q)
        fig = nova_fig()
        ax = eixo_diagrama(fig, (0, 16), (0, 9))
        desenhar_triangulo(ax, P, Q, escala=0.022)
        cor = GREEN if fp >= 0.95 - 0.002 else (AMBER if fp >= 0.92 else RED)
        ax.text(11.2, 7.6, "Triângulo de potências", fontsize=16, weight="bold")
        ax.text(11.2, 6.7, f"Capacitores ligados: {c} µF", fontsize=15, color=TEAL)
        ax.text(11.2, 5.9, f"Qc = {c * VAR_POR_UF:.0f} VAr", fontsize=15, color=TEAL)
        ax.text(11.2, 4.8, f"FP = {fp:.3f}", fontsize=30, weight="bold", color=cor)
        ativo = combinacao(c)
        for k, uf in enumerate(ESTAGIOS):
            x = 11.2 + k * 0.95
            ax.add_patch(FancyBboxPatch((x, 2.9), 0.9, 1.0, boxstyle="round,pad=0.02,rounding_size=0.1",
                                        fc=GREEN if ativo[k] else PANEL, ec=GREEN if ativo[k] else GRAY, lw=1.6,
                                        alpha=0.9 if ativo[k] else 1))
            ax.text(x + 0.45, 3.4, f"{uf}µF", ha="center", va="center", fontsize=11,
                    color=BG if ativo[k] else MUTED, weight="bold")
        ax.text(11.2, 2.3, "carga: lâmpada + motor (exemplo, 127 V)", fontsize=10, color=MUTED)
        ax.axhline(0.4, xmin=0, xmax=0, color=BG)
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_triangulo.gif", ms=160, pausa_final=2500)


def gif_banco_binario():
    frames = []
    for c in list(range(0, 31)):
        fig = nova_fig()
        ax = eixo_diagrama(fig, (0, 16), (0, 9))
        ax.text(8, 8.1, "Banco capacitivo binário — 5 relés, 31 combinações", ha="center", fontsize=19, weight="bold")
        ativo = combinacao(c)
        for k, uf in enumerate(ESTAGIOS):
            x = 1.2 + k * 2.85
            on = ativo[k]
            ax.add_patch(FancyBboxPatch((x, 3.6), 2.3, 3.2, boxstyle="round,pad=0.03,rounding_size=0.2",
                                        fc="#14532D" if on else PANEL, ec=GREEN if on else GRAY, lw=2.5))
            ax.text(x + 1.15, 6.25, f"Relé {k + 1}", ha="center", fontsize=13, color=FG)
            ax.text(x + 1.15, 5.65, f"D{4 + k}", ha="center", fontsize=12, color=MUTED)
            ax.add_patch(Circle((x + 1.15, 4.75), 0.42, fc=GREEN if on else "#334155", ec="none"))
            ax.text(x + 1.15, 4.75, "ON" if on else "OFF", ha="center", va="center", fontsize=10,
                    color=BG if on else MUTED, weight="bold")
            ax.text(x + 1.15, 3.95, f"{uf} µF", ha="center", fontsize=15, weight="bold", color=TEAL if on else MUTED)
            ax.text(x + 1.15, 3.0, "LOW" if on else "HIGH", ha="center", fontsize=10, color=AMBER if on else GRAY,
                    family="Consolas")
        soma = " + ".join(str(ESTAGIOS[k]) for k in range(4, -1, -1) if ativo[k]) or "0"
        ax.text(8, 1.75, f"C = {soma} = {c} µF", ha="center", fontsize=24, weight="bold", color=FG)
        ax.add_patch(Rectangle((1.2, 0.8), 13.6, 0.35, fc=PANEL, ec=GRAY))
        ax.add_patch(Rectangle((1.2, 0.8), 13.6 * c / 30, 0.35, fc=TEAL, ec="none"))
        ax.text(14.8, 0.45, "30 µF", ha="right", fontsize=10, color=MUTED)
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_banco_binario.gif", ms=380, pausa_final=2000)


def gif_amostragem_atraso():
    w = 2 * math.pi * 60
    T = 1 / 60
    t = np.linspace(0, 2 * T, 800)
    adiant = math.radians(31.8)
    ts = np.arange(0, 2 * T, 500e-6)
    frames = []
    total_pontos = len(ts)
    etapas = []
    for n in range(0, total_pontos + 1, 3):
        etapas.append(("amostra", n, 0.0))
    for k in range(18):
        etapas.append(("atraso", total_pontos, k / 17))
    etapas += [("atraso", total_pontos, 1.0)] * 8
    for modo, n, frac in etapas:
        fig = nova_fig()
        ax = fig.add_axes([0.07, 0.15, 0.9, 0.66])
        desloc = adiant * (1 - frac)
        v = np.sin(w * t + desloc)
        i = 0.75 * np.sin(w * t)
        ax.plot(t * 1000, v, color=BLUE, lw=2.4, label="tensão (ZMPT101B)")
        ax.plot(t * 1000, i, color=TEAL, lw=2.4, label="corrente (ACS712)")
        vs = np.sin(w * ts[:n] + desloc)
        is_ = 0.75 * np.sin(w * ts[:n])
        ax.scatter(ts[:n] * 1000, vs, s=22, color=BLUE, zorder=3, edgecolor=BG)
        ax.scatter(ts[:n] * 1000, is_, s=22, color=TEAL, zorder=3, edgecolor=BG)
        ax.axhline(0, color=GRAY, lw=1)
        ax.set_xlim(0, 33.3)
        ax.set_ylim(-1.25, 1.25)
        ax.set_yticks([])
        ax.set_xlabel("tempo (ms)")
        ax.legend(loc="lower left", fontsize=10, facecolor=PANEL, edgecolor=GRAY, ncol=2)
        if modo == "amostra":
            fig.text(0.07, 0.9, "1) Amostragem a cada 500 µs (2 kHz) — A0 e A1", fontsize=18, weight="bold")
            fig.text(0.07, 0.84, f"{n} amostras — sinal do ZMPT chega ~32° adiantado", fontsize=12, color=MUTED)
        else:
            atraso_ms = 1.472 * frac
            erro = math.degrees(desloc)
            fp = math.cos(desloc)
            fig.text(0.07, 0.9, "2) Buffer circular atrasa a tensão (ATRASO_V)", fontsize=18, weight="bold")
            fig.text(0.07, 0.84, f"atraso = {atraso_ms:.2f} ms ({frac * 2.94:.2f} amostras)   erro de fase = {erro:.1f}°",
                     fontsize=12, color=MUTED)
            cor = GREEN if fp > 0.99 else (AMBER if fp > 0.92 else RED)
            fig.text(0.95, 0.9, f"FP lido = {fp:.3f}", ha="right", fontsize=20, weight="bold", color=cor)
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_amostragem_atraso.gif", ms=140, pausa_final=2500)


def fp_com_corte(amplitude, centro=509, topo=783, piso=0):
    th = np.linspace(0, 2 * math.pi, 4000, endpoint=False)
    v = np.clip(centro + amplitude * np.sin(th), piso, topo)
    i = np.sin(th)
    v = v - v.mean()
    return float(np.mean(v * i) / (np.sqrt(np.mean(v * v)) * np.sqrt(np.mean(i * i)))), th, v


def gif_corte_zmpt():
    amps = list(np.linspace(180, 404, 26)) + [404] * 8 + list(np.linspace(404, 230, 16)) + [230] * 8
    frames = []
    for a in amps:
        fp, th, _ = fp_com_corte(a)
        fig = nova_fig()
        ax = fig.add_axes([0.08, 0.14, 0.62, 0.68])
        thp = np.linspace(0, 4 * math.pi, 1200)
        ideal = 509 + a * np.sin(thp)
        real = np.clip(ideal, 0, 783)
        ax.plot(thp, ideal, color=GRAY, lw=1.4, ls="--", label="senoide ideal")
        ax.plot(thp, real, color=BLUE, lw=2.8, label="leitura em A0")
        ax.axhline(783, color=RED, lw=1.5)
        ax.text(0.1, 800, "limite do amplificador do módulo ≈ 783", color=RED, fontsize=10)
        ax.axhline(1023, color=GRAY, lw=1, ls=":")
        ax.text(0.1, 1035, "fundo de escala do ADC = 1023", color=MUTED, fontsize=9)
        ax.fill_between(thp, real, ideal, where=ideal > 783, color=RED, alpha=0.3)
        ax.set_ylim(0, 1100)
        ax.set_xticks([])
        ax.set_ylabel("contagem do ADC (A0)")
        ax.legend(loc="lower left", fontsize=10, facecolor=PANEL, edgecolor=GRAY)
        mn = int(max(0, 509 - a))
        mx = int(min(783, 509 + a))
        cortando = 509 + a > 783
        fig.text(0.08, 0.9, "Ganho do trimpot do ZMPT101B", fontsize=19, weight="bold")
        fig.text(0.74, 0.70, "faixa A0", fontsize=13, color=MUTED)
        fig.text(0.74, 0.62, f"[{mn} – {mx}]", fontsize=20, weight="bold", family="Consolas")
        cortadas = float(np.mean(509 + a * np.sin(th) > 783)) * 100
        fig.text(0.74, 0.50, "amostras cortadas", fontsize=13, color=MUTED)
        fig.text(0.74, 0.40, f"{cortadas:.0f} %", fontsize=30, weight="bold", color=RED if cortando else GREEN)
        fig.text(0.74, 0.28, "CORTANDO" if cortando else "sem corte", fontsize=16, weight="bold",
                 color=RED if cortando else GREEN)
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_corte_zmpt.gif", ms=130, pausa_final=2500)
    print("FP com corte (amplitude 404):", round(fp_com_corte(404)[0], 4), " sem corte (230):",
          round(fp_com_corte(230)[0], 4))


def simular_controle():
    dt = 0.5
    tempos = np.arange(0, 36 + dt, dt)
    cap = 0
    ultimo = 0.0
    serie = []
    for tt in tempos:
        P, Q = (200.0, 0.0) if tt < 7 else (350.0, 250.0)
        Qr = Q - cap * VAR_POR_UF
        S = math.hypot(P, Qr)
        fp = P / S
        serie.append((tt, fp, cap))
        if tt - ultimo >= 3.0:
            if fp > 0.98 and cap > 0 and Qr < 0:
                cap -= 1
                ultimo = tt
            elif fp < 0.92 and P > 5:
                qc = P * (math.tan(math.acos(fp)) - math.tan(math.acos(0.95)))
                creq = qc / (2 * math.pi * 60 * 127**2) * 1e6
                alvo = min(30, max(0, int(cap + creq + 0.5)))
                if alvo != cap:
                    cap = alvo
                ultimo = tt
    return serie


def gif_controle():
    serie = simular_controle()
    frames = []
    for n in range(2, len(serie) + 1, 1):
        tt = [s[0] for s in serie[:n]]
        fp = [s[1] for s in serie[:n]]
        cap = [s[2] for s in serie[:n]]
        fig = nova_fig()
        ax1 = fig.add_axes([0.08, 0.45, 0.88, 0.38])
        ax2 = fig.add_axes([0.08, 0.12, 0.88, 0.26])
        ax1.plot(tt, fp, color=BLUE, lw=2.8)
        ax1.axhline(0.92, color=AMBER, ls="--", lw=1.4)
        ax1.axhline(0.95, color=GREEN, ls="--", lw=1.2)
        ax1.text(36, 0.925, "0,92 ANEEL", color=AMBER, ha="right", fontsize=10)
        ax1.text(36, 0.955, "0,95 alvo", color=GREEN, ha="right", fontsize=10)
        ax1.set_xlim(0, 36)
        ax1.set_ylim(0.75, 1.02)
        ax1.set_ylabel("FP")
        ax1.set_xticklabels([])
        ax2.step(tt, cap, where="post", color=TEAL, lw=2.8)
        ax2.set_xlim(0, 36)
        ax2.set_ylim(-1, 32)
        ax2.set_ylabel("C (µF)")
        ax2.set_xlabel("tempo (s)")
        ax1.axvline(7, color=RED, lw=1, ls=":")
        ax1.text(7.3, 0.77, "motor liga", color=RED, fontsize=10)
        fig.text(0.08, 0.9, "Laço de controle (simulação com o algoritmo do firmware)", fontsize=17, weight="bold")
        fig.text(0.96, 0.84, f"FP = {fp[-1]:.3f}   C = {cap[-1]} µF", ha="right", fontsize=15, color=FG,
                 family="Consolas")
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_controle.gif", ms=110, pausa_final=3000)


def gif_fluxo_dados():
    frames = []
    nos = [(1.0, "Arduino Uno", "medição + relés", TEAL), (6.0, "ESP32", "SoftAP + HTTP", PURPLE),
           (11.0, "Celular", "app Flutter", AMBER)]
    for f in range(36):
        fig = nova_fig()
        ax = eixo_diagrama(fig, (0, 16), (0, 9))
        ax.text(8, 8.2, "Fluxo de dados da ponte Wi-Fi", ha="center", fontsize=20, weight="bold")
        for x, nome, sub, cor in nos:
            bloco(ax, x, 3.8, 4.0, 2.0, nome, cor, fs=17, sub=sub)
        ax.annotate("", xy=(6.0, 5.2), xytext=(5.0, 5.2), arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2))
        ax.annotate("", xy=(5.0, 4.4), xytext=(6.0, 4.4), arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=2))
        ax.annotate("", xy=(11.0, 5.2), xytext=(10.0, 5.2), arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2))
        ax.annotate("", xy=(10.0, 4.4), xytext=(11.0, 4.4), arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=2))
        fr = (f % 18) / 18
        for x0 in (5.0, 10.0):
            ax.add_patch(Circle((x0 + fr, 5.2), 0.13, fc=TEAL))
            ax.add_patch(Circle((x0 + 1 - fr, 4.4), 0.13, fc=AMBER))
        ax.text(5.5, 6.4, "UART 9600 bps", ha="center", fontsize=11, color=MUTED)
        ax.text(10.5, 6.4, "Wi-Fi  192.168.4.1", ha="center", fontsize=11, color=MUTED)
        ax.text(3.0, 2.6, "telemetria  →", ha="center", fontsize=13, color=TEAL, weight="bold")
        ax.text(3.0, 2.0, "$V,I,P,S,FP,C,AUTO,...", ha="center", fontsize=11, color=TEAL, family="Consolas")
        ax.text(13.0, 2.6, "←  comandos", ha="center", fontsize=13, color=AMBER, weight="bold")
        ax.text(13.0, 2.0, "MODE:AUTO | CAP:23 | CAL:...", ha="center", fontsize=11, color=AMBER, family="Consolas")
        ax.text(8, 2.3, "GET /api/status a cada 1 s\nPOST /api/mode · /api/cap · /api/cal", ha="center", fontsize=11,
                color=FG, family="Consolas")
        frames.append(fig_para_img(fig))
    salvar_gif(frames, "gif_fluxo_dados.gif", ms=70, pausa_final=70)


# ---------------------------------------------------------------- diagramas estáticos

def diag_arquitetura():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    bloco(ax, 0.4, 5.6, 3.0, 1.4, "Rede 127 V", RED, fs=16, sub="disjuntor + carga")
    bloco(ax, 4.4, 6.4, 3.0, 1.2, "ZMPT101B", BLUE, fs=15, sub="tensão → A0")
    bloco(ax, 4.4, 4.6, 3.0, 1.2, "ACS712-20A", TEAL, fs=15, sub="corrente → A1")
    bloco(ax, 8.6, 4.6, 3.2, 3.0, "Arduino Uno", GREEN, fs=19, sub="medição 2 kHz\nFP = P / S\ncontrole 3 s")
    bloco(ax, 12.8, 6.6, 2.8, 1.1, "LCD 16x2 I2C", PURPLE, fs=14, sub="A4 / A5")
    bloco(ax, 12.8, 4.9, 2.8, 1.2, "Relés D4–D8", AMBER, fs=14, sub="lógica LOW = liga")
    bloco(ax, 12.8, 2.6, 2.8, 1.6, "Banco 30 µF", AMBER, fs=14, sub="1·2·4·8·15 µF")
    bloco(ax, 8.6, 1.6, 3.2, 1.6, "ESP32", PURPLE, fs=17, sub="ponte Wi-Fi")
    bloco(ax, 4.4, 1.6, 3.0, 1.6, "App Flutter", AMBER, fs=16, sub="Monitor · Controle · Ajustes")
    seta(ax, (3.4, 6.5), (4.4, 7.0), RED)
    seta(ax, (3.4, 6.1), (4.4, 5.2), RED)
    seta(ax, (7.4, 7.0), (8.6, 6.8), BLUE, "0–5 V", fs=11)
    seta(ax, (7.4, 5.2), (8.6, 5.4), TEAL, "0–5 V", fs=11)
    seta(ax, (11.8, 7.0), (12.8, 7.1), PURPLE, "I2C", fs=11)
    seta(ax, (11.8, 5.5), (12.8, 5.5), AMBER, "5 sinais", fs=11)
    seta(ax, (14.2, 4.9), (14.2, 4.2), AMBER)
    seta(ax, (10.2, 4.6), (10.2, 3.2), PURPLE, "UART 9600", fs=11, desloc=(0.9, 0))
    seta(ax, (8.6, 2.4), (7.4, 2.4), PURPLE, "Wi-Fi HTTP", fs=11, estilo="<|-|>")
    seta(ax, (12.8, 3.3), (2.0, 3.3), AMBER, None, lw=1.2)
    ax.text(2.0, 3.0, "capacitores em paralelo com a carga", fontsize=11, color=AMBER, ha="left")
    ax.plot([2.0, 2.0], [3.3, 5.6], color=AMBER, lw=1.2)
    salvar_png(fig, "diag_arquitetura.png")


def diag_potencia():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    yF, yN = 6.8, 1.2
    ax.plot([0.6, 15.4], [yF, yF], color=RED, lw=3)
    ax.plot([0.6, 15.4], [yN, yN], color=BLUE, lw=3)
    ax.text(0.3, yF, "F", color=RED, fontsize=18, weight="bold", va="center")
    ax.text(0.3, yN, "N", color=BLUE, fontsize=18, weight="bold", va="center")
    ax.add_patch(Rectangle((1.2, yF - 0.35), 1.2, 0.7, fc=BG, ec=FG, lw=2))
    ax.text(1.8, yF, "DJ", ha="center", va="center", fontsize=13, weight="bold")
    ax.text(1.8, yF + 0.6, "disjuntor", ha="center", fontsize=10, color=MUTED)
    ax.add_patch(Rectangle((3.4, 2.8), 1.6, 2.4, fc=PANEL, ec=BLUE, lw=2))
    ax.text(4.2, 4.0, "ZMPT\n101B", ha="center", va="center", fontsize=12, weight="bold")
    ax.plot([4.2, 4.2], [yF, 5.2], color=RED, lw=2)
    ax.plot([4.2, 4.2], [2.8, yN], color=BLUE, lw=2)
    ax.text(5.15, 3.0, "em paralelo", fontsize=10, color=BLUE)
    ax.add_patch(Rectangle((6.0, yF - 0.45), 1.8, 0.9, fc=PANEL, ec=TEAL, lw=2))
    ax.text(6.9, yF, "ACS712", ha="center", va="center", fontsize=12, weight="bold")
    ax.text(6.15, yF + 0.65, "IP+", fontsize=10, color=TEAL)
    ax.text(7.35, yF + 0.65, "IP−", fontsize=10, color=TEAL)
    ax.text(6.9, yF - 0.85, "em série", ha="center", fontsize=10, color=TEAL)
    ax.add_patch(Circle((9.0, 4.0), 0.75, fc=PANEL, ec=AMBER, lw=2))
    ax.text(9.0, 4.0, "carga", ha="center", va="center", fontsize=12, weight="bold")
    ax.plot([9.0, 9.0], [yF, 4.75], color=RED, lw=2)
    ax.plot([9.0, 9.0], [3.25, yN], color=BLUE, lw=2)
    ax.text(9.0, 2.4, "lâmpada / motor", ha="center", fontsize=10, color=MUTED)
    for k, uf in enumerate(ESTAGIOS):
        x = 10.6 + k * 1.0
        ax.plot([x, x], [yF, 6.0], color=RED, lw=1.8)
        ax.plot([x, x + 0.3], [6.0, 5.4], color=AMBER, lw=2.2)
        ax.add_patch(Circle((x, 6.0), 0.06, fc=FG))
        ax.plot([x, x], [5.35, 4.1], color=FG, lw=1.8)
        ax.plot([x - 0.3, x + 0.3], [4.1, 4.1], color=FG, lw=3)
        ax.plot([x - 0.3, x + 0.3], [3.8, 3.8], color=FG, lw=3)
        ax.plot([x, x], [3.8, yN], color=BLUE, lw=1.8)
        ax.text(x, 3.3, f"{uf}µF", ha="center", fontsize=10, color=AMBER)
        ax.text(x + 0.05, 6.25, f"K{k + 1}", ha="center", fontsize=9, color=MUTED)
    ax.text(12.6, 2.4, "relés COM → NO   |   capacitores 250/440 VAC", ha="center", fontsize=11, color=AMBER)
    ax.text(8, 0.45, "Os sensores ficam antes do banco: o Arduino enxerga o FP já corrigido (realimentação).",
            ha="center", fontsize=13, color=FG)
    salvar_png(fig, "diag_potencia.png")


def diag_pinagem():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    ax.add_patch(FancyBboxPatch((6.0, 1.2), 4.0, 6.4, boxstyle="round,pad=0.05,rounding_size=0.3", fc="#1D4ED8",
                                ec=BLUE, lw=2))
    ax.text(8.0, 7.0, "ARDUINO UNO", ha="center", fontsize=17, weight="bold", color="white")
    esq = [("A0", "ZMPT101B  OUT", BLUE), ("A1", "ACS712  OUT", TEAL), ("A4", "LCD  SDA", PURPLE),
           ("A5", "LCD  SCL", PURPLE), ("5V", "VCC sensores + LCD", RED), ("GND", "GND comum", GRAY)]
    dir_ = [("D2", "ESP32 TX2 (GPIO17)", PURPLE), ("D3", "ESP32 RX2 via divisor", PURPLE), ("D4", "IN1 relé 1 µF", AMBER),
            ("D5", "IN2 relé 2 µF", AMBER), ("D6", "IN3 relé 4 µF", AMBER), ("D7", "IN4 relé 8 µF", AMBER),
            ("D8", "IN5 relé 15 µF", AMBER)]
    for k, (pino, alvo, cor) in enumerate(esq):
        y = 6.2 - k * 0.85
        ax.text(6.25, y, pino, fontsize=13, weight="bold", va="center", family="Consolas", color="white")
        ax.plot([5.9, 3.8], [y, y], color=cor, lw=3)
        ax.add_patch(FancyBboxPatch((0.4, y - 0.3), 3.4, 0.6, boxstyle="round,pad=0.02,rounding_size=0.1", fc=PANEL,
                                    ec=cor, lw=1.6))
        ax.text(2.1, y, alvo, ha="center", va="center", fontsize=12)
    for k, (pino, alvo, cor) in enumerate(dir_):
        y = 6.4 - k * 0.78
        ax.text(9.75, y, pino, fontsize=13, weight="bold", va="center", ha="right", family="Consolas",
                color="white")
        ax.plot([10.1, 12.2], [y, y], color=cor, lw=3)
        ax.add_patch(FancyBboxPatch((12.2, y - 0.28), 3.4, 0.56, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=PANEL, ec=cor, lw=1.6))
        ax.text(13.9, y, alvo, ha="center", va="center", fontsize=12)
    ax.text(8, 0.5, "Relés alimentados pela fonte externa 5 V / 2 A (JD-VCC) · todos os GND interligados", ha="center",
            fontsize=13, color=MUTED)
    salvar_png(fig, "diag_pinagem.png")


def diag_fluxograma():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    caixas = [
        (0.5, 6.6, "setup()", "relés HIGH · LCD · Serial", GREEN),
        (0.5, 4.8, "medir()", "667 amostras · 500 µs\n≈ 20 ciclos", BLUE),
        (0.5, 3.0, "Vrms · Irms · P · S", "FP = P / S", BLUE),
        (0.5, 1.2, "LCD + Serial", "V  I  FP  C", PURPLE),
    ]
    for x, y, t, s, c in caixas:
        bloco(ax, x, y, 3.6, 1.3, t, c, fs=15, sub=s)
    for y in (6.6, 4.8, 3.0):
        seta(ax, (2.3, y), (2.3, y - 0.5), FG)
    ax.add_patch(Polygon([[7.2, 6.3], [9.3, 5.2], [7.2, 4.1], [5.1, 5.2]], closed=True, fc=PANEL, ec=AMBER, lw=2))
    ax.text(7.2, 5.2, "passou 3 s\ndesde a última\nmanobra?", ha="center", va="center", fontsize=12)
    seta(ax, (4.1, 1.85), (7.2, 4.1), FG, "", estilo="-|>")
    ax.add_patch(Polygon([[12.0, 7.8], [14.3, 6.8], [12.0, 5.8], [9.7, 6.8]], closed=True, fc=PANEL, ec=RED, lw=2))
    ax.text(12.0, 6.8, "FP < 0,92 ?", ha="center", va="center", fontsize=13)
    ax.add_patch(Polygon([[12.0, 4.6], [14.3, 3.6], [12.0, 2.6], [9.7, 3.6]], closed=True, fc=PANEL, ec=GREEN, lw=2))
    ax.text(12.0, 3.6, "FP > 0,98\ne banco > 0 ?", ha="center", va="center", fontsize=12)
    seta(ax, (9.3, 5.2), (9.9, 6.6), FG, "sim", fs=11, desloc=(-0.3, 0.2))
    seta(ax, (12.0, 5.8), (12.0, 4.6), FG, "não", fs=11, desloc=(0.4, 0))
    bloco(ax, 14.0, 7.3, 1.9, 1.2, "Qc → C", RED, fs=13, sub="soma ao banco")
    seta(ax, (14.3, 6.8), (14.9, 7.3), FG, "sim", fs=11, desloc=(0.3, -0.2))
    bloco(ax, 14.0, 1.6, 1.9, 1.2, "−1 µF", GREEN, fs=14, sub="evita sobre-\ncompensar")
    seta(ax, (14.3, 3.6), (14.9, 2.8), FG, "sim", fs=11, desloc=(0.35, 0.1))
    seta(ax, (5.1, 5.2), (4.1, 5.45), MUTED, "não", fs=11, desloc=(0, 0.25))
    ax.text(12.0, 2.1, "não → volta a medir()", ha="center", fontsize=11, color=MUTED)
    ax.text(10.6, 1.0, "acionarBanco(C): guloso 15 → 8 → 4 → 2 → 1 µF", ha="center", fontsize=13, color=AMBER,
            family="Consolas")
    salvar_png(fig, "diag_fluxograma.png")


def diag_linha_tempo():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    eventos = [
        ("04/12", "Plano + firmware\ninicial + docs", GREEN),
        ("04/12", "ACS712: offset\ne LCD I2C", TEAL),
        ("04/12", "LCD com\nhd44780", PURPLE),
        ("04/12", "Diagnóstico\nACS712", TEAL),
        ("11/12", "Calibração V e I\n(V_CAL, I_CAL)", BLUE),
        ("11/12", "Nova medição:\nATRASO_V", AMBER),
        ("11/12", "Corte do ZMPT\nresolvido", RED),
        ("fork", "Ponte ESP32 +\napp Flutter + CI", PURPLE),
    ]
    ax.plot([0.8, 15.2], [4.5, 4.5], color=GRAY, lw=4)
    for k, (data, texto, cor) in enumerate(eventos):
        x = 1.2 + k * 1.95
        cima = k % 2 == 0
        ax.add_patch(Circle((x, 4.5), 0.22, fc=cor, ec=BG, lw=2))
        y = 6.3 if cima else 2.7
        ax.plot([x, x], [4.5, y - (0.7 if cima else -0.7)], color=cor, lw=1.5)
        ax.add_patch(FancyBboxPatch((x - 0.95, y - 0.7), 1.9, 1.4, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=PANEL, ec=cor, lw=1.8))
        ax.text(x, y + 0.25, data, ha="center", fontsize=12, color=cor, weight="bold")
        ax.text(x, y - 0.25, texto, ha="center", va="center", fontsize=10.5)
    ax.text(8, 0.6, "Repositório principal (Kingnaldo-png) + fork JUSTMAZZO com 6 commits de ESP32 / app / CI",
            ha="center", fontsize=13, color=MUTED)
    salvar_png(fig, "diag_linha_tempo.png")


def diag_medicao():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    etapas = [
        ("ADC A0 / A1", "a cada 500 µs\n(micros())", BLUE),
        ("− offset", "média da janela\nanterior", TEAL),
        ("Buffer 16", "atrasa v em\nATRASO_V amostras", AMBER),
        ("Somatórios", "Σv² · Σi² · Σv·i\n667 amostras", PURPLE),
        ("Escala", "V_CAL · I_CAL\nVcc pelo bandgap", GREEN),
    ]
    for k, (t, s, c) in enumerate(etapas):
        x = 0.4 + k * 3.1
        bloco(ax, x, 4.6, 2.7, 2.0, t, c, fs=15, sub=s)
        if k < 4:
            seta(ax, (x + 2.7, 5.6), (x + 3.1, 5.6), FG)
    ax.text(8, 3.4, r"$V_{rms}=k_V\sqrt{\frac{1}{N}\sum v^2}\qquad I_{rms}=k_I\sqrt{\frac{1}{N}\sum i^2}$",
            ha="center", fontsize=22)
    ax.text(8, 2.1, r"$P=k_V k_I\,\frac{1}{N}\sum v[n-d]\cdot i[n]\qquad S=V_{rms}I_{rms}\qquad FP=P/S$",
            ha="center", fontsize=22)
    ax.text(8, 0.8, "d = ATRASO_V = 2,94 amostras ≈ 1,47 ms ≈ 32° — compensa o adiantamento do transformador do ZMPT",
            ha="center", fontsize=13, color=MUTED)
    salvar_png(fig, "diag_medicao.png")


def diag_divisor():
    fig = nova_fig(12, 6.75)
    ax = eixo_diagrama(fig)
    bloco(ax, 0.6, 2.4, 3.6, 4.4, "Arduino Uno", GREEN, fs=18, sub="SoftwareSerial\n9600 bps")
    bloco(ax, 11.8, 2.4, 3.6, 4.4, "ESP32 DevKit", PURPLE, fs=18, sub="Serial2\nUART2")
    ax.text(4.4, 5.8, "D3 (TX 5 V)", fontsize=13, family="Consolas")
    ax.text(11.6, 5.8, "GPIO16 (RX2)", fontsize=13, ha="right", family="Consolas")
    ax.plot([4.2, 6.6], [5.5, 5.5], color=AMBER, lw=2.5)
    ax.add_patch(Rectangle((6.6, 5.25), 1.4, 0.5, fc=PANEL, ec=AMBER, lw=2))
    ax.text(7.3, 5.5, "1 kΩ", ha="center", va="center", fontsize=12)
    ax.plot([8.0, 11.8], [5.5, 5.5], color=AMBER, lw=2.5)
    ax.plot([9.2, 9.2], [5.5, 4.6], color=AMBER, lw=2.5)
    ax.add_patch(Rectangle((8.95, 3.4), 0.5, 1.2, fc=PANEL, ec=AMBER, lw=2))
    ax.text(9.65, 4.0, "2 kΩ", va="center", fontsize=12)
    ax.plot([9.2, 9.2], [3.4, 2.9], color=GRAY, lw=2.5)
    ax.plot([8.9, 9.5], [2.9, 2.9], color=GRAY, lw=3)
    ax.text(9.2, 2.5, "GND", ha="center", fontsize=11, color=MUTED)
    ax.text(10.5, 5.15, "≈ 3,33 V", fontsize=12, color=AMBER, ha="center")
    ax.text(4.4, 3.7, "D2 (RX)", fontsize=13, family="Consolas")
    ax.text(11.6, 3.7, "GPIO17 (TX2)", fontsize=13, ha="right", family="Consolas")
    seta(ax, (11.8, 3.4), (4.2, 3.4), TEAL, "3,3 V já é HIGH para o Uno", fs=12, desloc=(-1.6, -0.35))
    ax.text(8, 1.2, "5 V = 3,33 V × (1 kΩ + 2 kΩ) / 2 kΩ  ·  ESP32 alimentado pelo VIN na fonte 5 V / 2 A  ·  GND comum",
            ha="center", fontsize=13, color=MUTED)
    salvar_png(fig, "diag_divisor.png")


# ---------------------------------------------------------------- gráficos da calibração

def graf_fase_cal():
    fig = nova_fig(12, 6.75)
    ax = fig.add_axes([0.09, 0.14, 0.87, 0.82])
    pos_x = [0.5, 1.0, 1.7, 2.5, 3.5]
    pos_y = [0.880, 0.850, 0.805, 0.750, 0.690]
    S = 129.0 * 1.61
    neg_x = [-3.0, -3.5, -4.0, -4.5, -5.0]
    neg_y = [p / S for p in [231.0, 237.0, 241.5, 246.5, 253.0]]
    ax.plot(pos_x, pos_y, "o-", color=AMBER, lw=3, ms=10, label="FASE_CAL positivo (FP medido)")
    ax.plot(neg_x, neg_y, "s-", color=RED, lw=3, ms=10, label="FASE_CAL negativo (P/S real)")
    ax.axhline(1.0, color=GREEN, lw=2, ls="--")
    ax.text(-5.2, 1.012, "FP = 1 (lâmpada incandescente é resistiva)", color=GREEN, fontsize=13)
    ax.fill_between([-5.5, 4], 1.0, 1.3, color=RED, alpha=0.08)
    ax.text(-1.2, 1.2, "P/S > 1 é fisicamente impossível\n→ extrapolação da EmonLib falha", color=RED, fontsize=14,
            ha="center")
    ax.set_xlim(-5.5, 4)
    ax.set_ylim(0.6, 1.3)
    ax.set_xlabel("FASE_CAL (EmonLib)")
    ax.set_ylabel("FP calculado")
    ax.grid(color=GRAY, alpha=0.3)
    ax.legend(loc="lower left", fontsize=13, facecolor=PANEL, edgecolor=GRAY)
    salvar_png(fig, "graf_fase_cal.png")


def graf_evolucao():
    fig = nova_fig(12, 6.75)
    ax = fig.add_axes([0.36, 0.14, 0.6, 0.8])
    etapas = ["EmonLib, FASE_CAL = 1,70", "EmonLib, melhor FASE_CAL (0,5)", "ATRASO_V = 3,20 (A0 cortando)",
              "ATRASO_V = 2,94 (trimpot corrigido)"]
    vals = [0.805, 0.880, 0.981, 0.993]
    cores = [RED, AMBER, AMBER, GREEN]
    ax.barh(etapas[::-1], vals[::-1], color=cores[::-1], height=0.55)
    for k, v in enumerate(vals[::-1]):
        ax.text(v + 0.003, k, f"{v:.3f}", va="center", fontsize=18, weight="bold")
    ax.axvline(1.0, color=GREEN, ls="--", lw=1.5)
    ax.set_xlim(0.7, 1.04)
    ax.tick_params(axis="y", labelsize=15, colors=FG)
    ax.set_xlabel("FP medido com a lâmpada incandescente (valor real = 1,000)")
    salvar_png(fig, "graf_evolucao.png")


if __name__ == "__main__":
    gif_defasagem()
    gif_triangulo()
    gif_banco_binario()
    gif_amostragem_atraso()
    gif_corte_zmpt()
    gif_controle()
    gif_fluxo_dados()
    diag_arquitetura()
    diag_potencia()
    diag_pinagem()
    diag_fluxograma()
    diag_linha_tempo()
    diag_medicao()
    diag_divisor()
    graf_fase_cal()
    graf_evolucao()
    for linha in simular_controle()[::6]:
        print("sim", linha)
