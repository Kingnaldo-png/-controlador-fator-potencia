"""Monta a apresentação do projeto em PowerPoint (apresentacao/Controlador_FP_Apresentacao.pptx)."""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Emu, Inches, Pt

AQUI = Path(__file__).parent
MIDIA = AQUI / "midia"
FOTOS = MIDIA / "fotos"
SAIDA = AQUI / "Controlador_FP_Apresentacao.pptx"

BG = RGBColor(0x0F, 0x17, 0x2A)
PANEL = RGBColor(0x1E, 0x29, 0x3B)
FG = RGBColor(0xE2, 0xE8, 0xF0)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
TEAL = RGBColor(0x2D, 0xD4, 0xBF)
BLUE = RGBColor(0x60, 0xA5, 0xFA)
RED = RGBColor(0xF8, 0x71, 0x71)
GREEN = RGBColor(0x4A, 0xDE, 0x80)
PURPLE = RGBColor(0xA7, 0x8B, 0xFA)
GRAY = RGBColor(0x47, 0x55, 0x69)
FONTE = "Segoe UI"
MONO = "Consolas"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
LAYOUT = prs.slide_layouts[6]
SW, SH = 13.333, 7.5
slides_info = []


# ---------------------------------------------------------------- utilitários

def fundo(slide, cor=BG):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = cor


def caixa_texto(slide, x, y, w, h, texto="", tam=18, cor=FG, negrito=False, alinh=PP_ALIGN.LEFT, fonte=FONTE,
                ancora=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancora
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    linhas = texto.split("\n") if isinstance(texto, str) else texto
    for k, linha in enumerate(linhas):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = alinh
        r = p.add_run()
        r.text = linha
        r.font.size = Pt(tam)
        r.font.color.rgb = cor
        r.font.bold = negrito
        r.font.name = fonte
    return tb


def item(slide, x, y, w, texto, tam=19, cor_marcador=AMBER, h=None):
    """Bullet com termo em negrito opcional: 'Termo: descrição'."""
    h = h or tam / 72 * 1.9
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "▸  "
    r.font.size = Pt(tam)
    r.font.color.rgb = cor_marcador
    r.font.name = FONTE
    if ": " in texto and texto.index(": ") < 40:
        termo, resto = texto.split(": ", 1)
        r = p.add_run()
        r.text = termo + ": "
        r.font.bold = True
        r.font.size = Pt(tam)
        r.font.color.rgb = FG
        r.font.name = FONTE
        texto = resto
    r = p.add_run()
    r.text = texto
    r.font.size = Pt(tam)
    r.font.color.rgb = FG
    r.font.name = FONTE
    return tb


def lista(slide, x, y, w, itens, tam=19, espaco=None, cor=AMBER):
    espaco = espaco or tam / 72 * 2.05
    formas = []
    for k, t in enumerate(itens):
        formas.append(item(slide, x, y + k * espaco, w, t, tam=tam, cor_marcador=cor))
    return formas


def retangulo(slide, x, y, w, h, cor_borda=GRAY, preench=PANEL, raio=True, espessura=1.5):
    forma = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if raio else MSO_SHAPE.RECTANGLE, Inches(x),
                                   Inches(y), Inches(w), Inches(h))
    if raio:
        forma.adjustments[0] = 0.08
    forma.fill.solid()
    forma.fill.fore_color.rgb = preench
    forma.line.color.rgb = cor_borda
    forma.line.width = Pt(espessura)
    forma.shadow.inherit = False
    forma.text_frame.text = ""
    return forma


def cartao(slide, x, y, w, h, titulo, corpo, cor=AMBER, tam_t=18, tam_c=14):
    r = retangulo(slide, x, y, w, h, cor_borda=cor)
    tf = r.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.12)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    rr = p.add_run()
    rr.text = titulo
    rr.font.size = Pt(tam_t)
    rr.font.bold = True
    rr.font.color.rgb = cor
    rr.font.name = FONTE
    for linha in corpo.split("\n"):
        p = tf.add_paragraph()
        p.space_before = Pt(4)
        rr = p.add_run()
        rr.text = linha
        rr.font.size = Pt(tam_c)
        rr.font.color.rgb = FG
        rr.font.name = FONTE
    return r


def imagem(slide, caminho, x, y, w, h, borda=None):
    """Insere a imagem centralizada dentro da caixa (x, y, w, h) mantendo a proporção."""
    with Image.open(caminho) as im:
        iw, ih = im.size
    escala = min(w / iw, h / ih)
    lw, lh = iw * escala, ih * escala
    px = x + (w - lw) / 2
    py = y + (h - lh) / 2
    pic = slide.shapes.add_picture(str(caminho), Inches(px), Inches(py), Inches(lw), Inches(lh))
    if borda:
        pic.line.color.rgb = borda
        pic.line.width = Pt(1.5)
    return pic


def legenda(slide, x, y, w, texto, cor=MUTED, tam=12, alinh=PP_ALIGN.CENTER):
    return caixa_texto(slide, x, y, w, 0.35, texto, tam=tam, cor=cor, alinh=alinh)


def titulo(slide, texto, sub=None, secao=None):
    barra = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.42), Inches(0.09), Inches(0.62))
    barra.fill.solid()
    barra.fill.fore_color.rgb = AMBER
    barra.line.fill.background()
    if secao:
        caixa_texto(slide, 0.75, 0.18, 8, 0.3, secao.upper(), tam=11, cor=TEAL, negrito=True)
    caixa_texto(slide, 0.75, 0.36, 12, 0.7, texto, tam=30, cor=FG, negrito=True)
    if sub:
        caixa_texto(slide, 0.77, 1.0, 12, 0.4, sub, tam=15, cor=MUTED)


def tabela(slide, x, y, w, linhas, larguras, tam=13, alt_linha=0.36, cor_cab=AMBER):
    nl, nc = len(linhas), len(linhas[0])
    gt = slide.shapes.add_table(nl, nc, Inches(x), Inches(y), Inches(w), Inches(alt_linha * nl))
    t = gt.table
    for j, lg in enumerate(larguras):
        t.columns[j].width = Inches(lg)
    for i, linha in enumerate(linhas):
        t.rows[i].height = Inches(alt_linha)
        for j, valor in enumerate(linha):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = PANEL if i == 0 else (BG if i % 2 else RGBColor(0x16, 0x20, 0x33))
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.text = ""
            r = tf.paragraphs[0].add_run()
            r.text = str(valor)
            r.font.size = Pt(tam)
            r.font.name = FONTE
            r.font.bold = i == 0
            r.font.color.rgb = cor_cab if i == 0 else FG
    tbl = gt._element.graphic.graphicData.tbl
    estilo = tbl.find("{http://schemas.openxmlformats.org/drawingml/2006/main}tblPr")
    if estilo is not None:
        estilo.set("firstRow", "0")
        estilo.set("bandRow", "0")
    return gt


def notas(slide, texto):
    slide.notes_slide.notes_text_frame.text = texto.strip()


def transicao(slide):
    slide._element.append(parse_xml(f'<p:transition {nsdecls("p")} spd="med"><p:fade/></p:transition>'))


def animar(slide, formas, passo=450, dur=500):
    """Entrada em fade, uma forma após a outra, iniciando sozinha ao abrir o slide."""
    if not formas:
        return
    contador = [2]

    def novo():
        contador[0] += 1
        return contador[0]

    clique = novo()
    filhos = []
    for k, f in enumerate(formas):
        a, b, c, d = novo(), novo(), novo(), novo()
        spid = f.shape_id
        filhos.append(
            f'<p:par><p:cTn id="{a}" fill="hold"><p:stCondLst><p:cond delay="{k * passo}"/></p:stCondLst>'
            f'<p:childTnLst><p:par><p:cTn id="{b}" presetID="10" presetClass="entr" presetSubtype="0" '
            f'fill="hold" grpId="0" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst><p:set><p:cBhvr><p:cTn id="{c}" dur="1" fill="hold"><p:stCondLst>'
            f'<p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set><p:animEffect transition="in" filter="fade">'
            f'<p:cBhvr><p:cTn id="{d}" dur="{dur}"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
            f'</p:animEffect></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        )
    xml = (
        f'<p:timing {nsdecls("p")}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" '
        f'nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" '
        f'nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="{clique}" fill="hold"><p:stCondLst>'
        f'<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst>'
        f'<p:childTnLst>{"".join(filhos)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
    )
    slide._element.append(parse_xml(xml))


def novo_slide():
    s = prs.slides.add_slide(LAYOUT)
    fundo(s)
    slides_info.append(s)
    return s


def rodape_todos():
    total = len(slides_info)
    for n, s in enumerate(slides_info, start=1):
        if n == 1:
            continue
        caixa_texto(s, 0.5, 7.08, 10.5, 0.3, "Controlador Automático de Fator de Potência · UFMT · Sistemas Embarcados · Prof. Jésus Franco Bueno",
                    tam=10, cor=GRAY)
        caixa_texto(s, 11.8, 7.08, 1.0, 0.3, f"{n} / {total}", tam=10, cor=GRAY, alinh=PP_ALIGN.RIGHT)


# ---------------------------------------------------------------- slides

def s_capa():
    s = novo_slide()
    pic = imagem(s, FOTOS / "ilustr_bancada.jpg", 0, 0, SW, SH)
    pic.left, pic.top, pic.width, pic.height = 0, 0, prs.slide_width, prs.slide_height
    veu = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    veu.fill.solid()
    veu.fill.fore_color.rgb = BG
    veu.fill.transparency = 0.2
    veu.line.fill.background()
    _transparencia(veu, 22000)
    t1 = caixa_texto(s, 0.8, 1.2, 11.5, 0.5, "UFMT · DISCIPLINA DE SISTEMAS EMBARCADOS", tam=16, cor=TEAL, negrito=True)
    t2 = caixa_texto(s, 0.8, 1.7, 11.5, 1.8, "Controlador Automático\nde Fator de Potência", tam=50, negrito=True)
    t3 = caixa_texto(s, 0.8, 3.65, 11.5, 0.5, "Arduino Uno · ZMPT101B · ACS712 · banco capacitivo binário · ESP32 · app Flutter",
                     tam=19, cor=AMBER)
    t4 = caixa_texto(s, 0.8, 4.55, 11.5, 1.6,
                     ["Alunos: Reinaldo Santana · Guilherme Emanuel Ferraz · João Vitor Soares · Nicholas Amarante",
                      "Professor: Jésus Franco Bueno"], tam=17, cor=FG)
    t6 = caixa_texto(s, 0.8, 5.75, 11.5, 0.6,
                     "github.com/Kingnaldo-png/-controlador-fator-potencia  ·  "
                     "github.com/JUSTMAZZO/-controlador-fator-potencia", tam=12, cor=MUTED)
    t5 = caixa_texto(s, 10.3, 7.05, 2.9, 0.3, "imagem ilustrativa", tam=9, cor=MUTED, alinh=PP_ALIGN.RIGHT)
    animar(s, [t1, t2, t3, t4, t6], passo=350)
    notas(s, """
[~40 s] Boa tarde, professor Jésus e colegas. Somos Reinaldo Santana, Guilherme Emanuel Ferraz, João Vitor Soares e
Nicholas Amarante, e este é o nosso trabalho da disciplina de Sistemas Embarcados.
Nosso projeto é um controlador automático de fator de potência para uma instalação monofásica de 127 V.
Ele mede tensão e corrente com sensores analógicos, calcula o fator de potência num Arduino Uno e liga capacitores
automaticamente para corrigir o FP quando ele cai abaixo do limite da ANEEL.
Além do controlador, integramos uma ponte Wi-Fi com ESP32 e um aplicativo Flutter para monitorar e comandar o sistema pelo celular.
Vamos mostrar todas as etapas: teoria, projeto, montagem, firmware, os problemas que enfrentamos na calibração e a integração com o app.
""")


def _transparencia(forma, alpha_milesimos):
    """alpha em milésimos de % (100000 = opaco)."""
    sp = forma.fill._xPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill")
    clr = sp[0]
    for a in clr.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}alpha"):
        clr.remove(a)
    clr.append(parse_xml(f'<a:alpha {nsdecls("a")} val="{100000 - alpha_milesimos}"/>'))


def s_roteiro():
    s = novo_slide()
    titulo(s, "Roteiro")
    itens = [
        ("01", "Fator de potência: teoria e motivação", BLUE),
        ("02", "Objetivos, requisitos e referências", BLUE),
        ("03", "Arquitetura, componentes e circuitos", TEAL),
        ("04", "Banco capacitivo binário", TEAL),
        ("05", "Firmware: medição e controle", AMBER),
        ("06", "Depuração e calibração na bancada", AMBER),
        ("07", "Integração: ESP32, app Flutter e CI", PURPLE),
        ("08", "Resultados, lições e próximos passos", GREEN),
    ]
    formas = []
    for k, (num, txt, cor) in enumerate(itens):
        col, lin = k // 4, k % 4
        x, y = 0.8 + col * 6.1, 1.6 + lin * 1.25
        r = retangulo(s, x, y, 5.7, 1.0, cor_borda=cor)
        tf = r.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.25)
        p = tf.paragraphs[0]
        a = p.add_run()
        a.text = num + "   "
        a.font.size = Pt(26)
        a.font.bold = True
        a.font.color.rgb = cor
        a.font.name = FONTE
        b = p.add_run()
        b.text = txt
        b.font.size = Pt(19)
        b.font.color.rgb = FG
        b.font.name = FONTE
        formas.append(r)
    animar(s, formas, passo=250)
    notas(s, """
[~30 s] Este é o roteiro. Começamos pela teoria do fator de potência e por que ele importa.
Depois os objetivos e as referências que usamos, a arquitetura e os circuitos, o banco de capacitores binário,
o firmware de medição e controle, e a parte mais trabalhosa: depuração e calibração na bancada.
Fechamos com a integração Wi-Fi com ESP32 e o aplicativo, e com os resultados e próximos passos.
""")


def s_fp_teoria():
    s = novo_slide()
    titulo(s, "O que é fator de potência?", "Relação entre a potência que realiza trabalho e a potência total entregue",
           secao="01 · Teoria")
    formas = lista(s, 0.6, 1.7, 5.6, [
        "P (W): potência ativa, vira trabalho",
        "Q (VAr): reativa, oscila entre fonte e carga",
        "S (VA): aparente, S = Vrms · Irms",
        "FP = P / S = cos φ (senoides puras)",
        "Motores atrasam a corrente: FP indutivo",
    ], tam=17, espaco=0.7)
    g = imagem(s, MIDIA / "gif_defasagem.gif", 6.2, 1.5, 6.7, 3.8)
    leg = legenda(s, 6.2, 5.35, 6.7, "Animação: quanto maior a defasagem φ, menor o FP e mais energia volta para a rede")
    eq = cartao(s, 0.7, 5.5, 5.4, 1.3, "Definição usada no firmware",
                "FP = P / (Vrms · Irms)   com   P = média de v(t) · i(t)", cor=TEAL, tam_t=15, tam_c=15)
    animar(s, formas + [g, leg, eq], passo=400)
    notas(s, """
[~1 min] Numa carga resistiva, como uma lâmpada incandescente, tensão e corrente estão em fase e toda a potência é ativa.
Em cargas indutivas, como motores, a corrente atrasa em relação à tensão. Parte da energia fica indo e voltando
entre a rede e a carga: é a potência reativa, Q.
A animação mostra isso: as áreas vermelhas da potência instantânea são energia que volta para a rede.
Quanto maior o ângulo φ, menor o fator de potência.
No firmware não usamos o cosseno diretamente: calculamos P como a média do produto v vezes i e dividimos pela potência aparente.
Essa definição vale também para formas de onda não senoidais.
""")


def s_motivacao():
    s = novo_slide()
    titulo(s, "Por que corrigir o fator de potência?", "Capacitores fornecem localmente a potência reativa que o motor consome",
           secao="01 · Teoria")
    formas = lista(s, 0.7, 1.7, 5.6, [
        "ANEEL: FP mínimo de 0,92 (PRODIST / REN 1000)",
        "Abaixo disso: cobrança de excedente reativo",
        "Mais corrente para a mesma potência: perdas I²R",
        "Cabos e transformadores sobrecarregados",
        "Solução: capacitores em paralelo cancelam Q",
    ], tam=17, espaco=0.72)
    g = imagem(s, MIDIA / "gif_triangulo.gif", 6.3, 1.45, 6.7, 3.8)
    leg = legenda(s, 6.3, 5.3, 6.7, "Exemplo: 350 W com FP 0,81 → 22 µF trazem o FP para ≈ 0,95")
    eq = cartao(s, 0.7, 5.5, 5.6, 1.3, "Potência reativa de um capacitor",
                "Qc = 2π·f·C·V²  →  a 127 V e 60 Hz: ≈ 6,1 VAr por µF", cor=AMBER, tam_t=15, tam_c=15)
    animar(s, formas + [g, leg, eq], passo=400)
    notas(s, """
[~1 min] A ANEEL exige fator de potência mínimo de 0,92. Abaixo disso, consumidores do grupo A pagam pelo excedente reativo.
Mas o problema é técnico também: para entregar a mesma potência útil com FP baixo, circula mais corrente,
o que aumenta perdas nos cabos e ocupa capacidade de transformadores.
A correção clássica é colocar capacitores em paralelo com a carga. O capacitor fornece potência reativa de sinal oposto,
e o triângulo de potências encolhe, como na animação.
Um número útil: a 127 V e 60 Hz, cada microfarad fornece cerca de 6 VAr. No exemplo, 22 µF levam um FP de 0,81 para 0,95.
""")


def s_objetivos():
    s = novo_slide()
    titulo(s, "Objetivos e requisitos", secao="02 · Projeto")
    cards = [
        ("Medir", "Vrms, Irms, P, S e FP\nem tempo real, ~3 leituras/s", BLUE),
        ("Decidir", "FP < 0,92 → calcular C\npara alvo 0,95", AMBER),
        ("Atuar", "5 relés · 31 níveis\nde 0 a 30 µF", TEAL),
        ("Estabilidade", "3 s entre manobras\ne limite superior 0,98", GREEN),
        ("Interface", "LCD 16x2 local\n+ Monitor Serial", PURPLE),
        ("Remoto", "ESP32 + app Flutter\nmonitor, manual e calibração", PURPLE),
    ]
    formas = []
    for k, (t, c, cor) in enumerate(cards):
        x = 0.7 + (k % 3) * 4.1
        y = 1.55 + (k // 3) * 2.45
        formas.append(cartao(s, x, y, 3.8, 2.1, t, c, cor=cor, tam_t=22, tam_c=16))
    rest = caixa_texto(s, 0.7, 6.5, 12, 0.4,
                       "Restrições: custo baixo de estudante, componentes de prateleira, monofásico 127 V, segurança na bancada",
                       tam=14, cor=MUTED)
    animar(s, formas + [rest], passo=300)
    notas(s, """
[~50 s] Definimos seis requisitos. Medir tensão, corrente, potências e FP em tempo real.
Decidir: se o FP cair abaixo de 0,92, calcular a capacitância necessária para chegar a 0,95.
Atuar com cinco relés, que geram 31 níveis de capacitância.
Estabilidade: esperar 3 segundos entre manobras para os relés não ficarem oscilando, e reduzir o banco se o FP passar de 0,98.
Interface local com LCD e Serial, e, na versão integrada, monitoramento remoto pelo celular.
Tudo com componentes baratos e de prateleira.
""")


def s_referencias():
    s = novo_slide()
    titulo(s, "Ponto de partida: duas referências", "Decisões do projeto a partir do guia prático e do TCC",
           secao="02 · Projeto")
    c1 = cartao(s, 0.7, 1.6, 5.9, 1.3, "Guia prático",
                "Controlador Automático de Fator de Potência com\nArduino Uno e Sensores Analógicos", cor=BLUE)
    c2 = cartao(s, 6.8, 1.6, 5.9, 1.3, "TCC — Igor Lordello",
                "Controlador de fator de potência\nutilizando Arduino", cor=TEAL)
    t = tabela(s, 0.7, 3.3, 12.0, [
        ["Decisão", "Escolha", "Motivo"],
        ["Sensor de tensão", "ZMPT101B (A0)", "isolação por transformador, saída 0–5 V"],
        ["Sensor de corrente", "ACS712-20A (A1)", "efeito Hall, isolado, em série com a carga"],
        ["Banco", "1 · 2 · 4 · 8 · 15 µF", "binário: 5 relés cobrem 0–30 µF de 1 em 1"],
        ["Critério", "mín. 0,92 · alvo 0,95", "norma ANEEL + margem"],
        ["Anti-oscilação", "3 s entre manobras", "vida útil dos relés e capacitores"],
    ], [2.6, 3.2, 6.2], tam=14, alt_linha=0.42)
    animar(s, [c1, c2, t], passo=450)
    notas(s, """
[~50 s] Partimos de duas referências: um guia prático de controlador com Arduino e sensores analógicos,
e o TCC do Igor Lordello sobre controlador de fator de potência com Arduino.
Delas tiramos as principais decisões: ZMPT101B para tensão, que tem um pequeno transformador e já isola a rede;
ACS712 de 20 A para corrente, que é um sensor Hall ligado em série;
banco binário de cinco estágios; e o critério de 0,92 com alvo de 0,95.
O intervalo de 3 segundos entre manobras protege relés e capacitores.
""")


def s_arquitetura():
    s = novo_slide()
    titulo(s, "Arquitetura do sistema", secao="03 · Hardware")
    g = imagem(s, MIDIA / "diag_arquitetura.png", 0.6, 1.15, 12.1, 5.85)
    animar(s, [g])
    notas(s, """
[~1 min] Aqui está a visão geral. A rede de 127 V passa pelo disjuntor e alimenta a carga.
O ZMPT101B mede a tensão e entrega um sinal de 0 a 5 V no pino A0; o ACS712 mede a corrente e entrega o sinal no A1.
O Arduino Uno amostra os dois sinais a 2 kHz, calcula o fator de potência e decide quantos microfarads ligar.
Ele mostra os valores no LCD por I2C e comanda o módulo de relés pelos pinos D4 a D8.
Os capacitores entram em paralelo com a carga. Na integração, o Uno envia a telemetria por UART para um ESP32,
que cria uma rede Wi-Fi própria e atende o aplicativo Flutter no celular.
""")


def s_componentes():
    s = novo_slide()
    titulo(s, "Componentes", "Lista completa em docs/BOM.md", secao="03 · Hardware")
    g = imagem(s, FOTOS / "ilustr_componentes.jpg", 0.6, 1.5, 6.6, 3.75, borda=GRAY)
    leg = legenda(s, 0.6, 5.3, 6.6, "imagem ilustrativa dos módulos utilizados")
    t = tabela(s, 7.5, 1.5, 5.3, [
        ["Item", "Função"],
        ["Arduino Uno R3", "medição e controle"],
        ["ZMPT101B", "sensor de tensão (A0)"],
        ["ACS712-20A", "sensor de corrente (A1)"],
        ["Módulo relé 8 canais", "chaveia os capacitores"],
        ["LCD 16x2 + I2C", "display local"],
        ["Capacitores 1–15 µF", "banco de 30 µF, 250 V+"],
        ["Fonte 5 V / 2 A", "relés e ESP32"],
        ["ESP32 DevKit", "ponte Wi-Fi"],
        ["Disjuntor + bornes", "proteção e conexões"],
    ], [2.6, 2.7], tam=13, alt_linha=0.4)
    animar(s, [g, leg, t], passo=400)
    notas(s, """
[~40 s] Estes são os componentes. O núcleo é o Arduino Uno com os dois sensores analógicos.
O módulo de relés de 8 canais usa só 5 canais, um por capacitor.
Os capacitores precisam ser de filme para corrente alternada, com tensão nominal de 250 V ou mais.
A fonte externa de 5 V e 2 A alimenta os relés e o ESP32, para não sobrecarregar o regulador do Arduino.
A foto é ilustrativa; a lista completa com especificações está no arquivo BOM do repositório.
""")


def s_pinagem():
    s = novo_slide()
    titulo(s, "Montagem do lado 5 V", "Primeiro só a parte de baixa tensão: sensores, LCD e relés sem rede",
           secao="03 · Hardware")
    g = imagem(s, MIDIA / "diag_pinagem.png", 0.4, 1.4, 8.4, 4.75)
    g2 = imagem(s, FOTOS / "esquema-pinagem-arduino-fp.jpg", 8.95, 1.6, 4.0, 2.3, borda=GRAY)
    l2 = legenda(s, 8.95, 3.95, 4.0, "esquema visual do repositório (docs/imagens)", tam=10)
    formas = lista(s, 8.95, 4.4, 4.1, [
        "Relés com lógica invertida: LOW liga",
        "GND comum entre Uno, módulos e fonte",
        "Teste: LCD e Serial antes da rede",
    ], tam=13, espaco=0.55)
    animar(s, [g, g2, l2] + formas, passo=350)
    notas(s, """
[~50 s] A montagem foi feita em duas fases, por segurança. Primeiro só o lado de 5 V, sem rede elétrica.
O ZMPT vai no A0, o ACS712 no A1, o LCD no barramento I2C pelos pinos A4 e A5,
e os cinco relés nos pinos D4 a D8. D2 e D3 ficaram para a comunicação com o ESP32.
Um detalhe importante: o módulo de relés tem lógica invertida, ele liga com nível baixo.
Por isso o firmware coloca todos os pinos em HIGH logo no setup, para nenhum capacitor ligar ao energizar.
Todos os terras precisam ser comuns.
""")


def s_potencia():
    s = novo_slide()
    titulo(s, "Montagem do lado AC (rede 127 V)", "Sempre com o disjuntor desligado ao mexer na fiação",
           secao="03 · Hardware")
    g = imagem(s, MIDIA / "diag_potencia.png", 0.4, 1.4, 8.6, 4.85)
    formas = [
        cartao(s, 9.25, 1.5, 3.7, 1.45, "ZMPT101B em paralelo", "fase e neutro após o disjuntor", cor=BLUE, tam_c=13),
        cartao(s, 9.25, 3.1, 3.7, 1.45, "ACS712 em série", "fase entra em IP+, sai em IP−\npara a carga", cor=TEAL,
               tam_c=13),
        cartao(s, 9.25, 4.7, 3.7, 1.45, "Banco no barramento", "relé COM/NO em série com cada\ncapacitor, até o neutro",
               cor=AMBER, tam_c=13),
    ]
    aviso = caixa_texto(s, 0.6, 6.35, 12.4, 0.5,
                        "⚠  Tensão de rede: isolar o lado 5 V, bornes protegidos, capacitores AC de 250/440 V, "
                        "descarregar antes de tocar.", tam=13, cor=RED)
    animar(s, [g] + formas + [aviso], passo=400)
    notas(s, """
[~50 s] Este é o lado de potência. O ZMPT fica em paralelo, entre fase e neutro, depois do disjuntor.
O ACS712 fica em série: a fase que vai para a carga entra no IP+ e sai pelo IP−. Essa foi uma dúvida nossa na montagem.
Cada capacitor está em série com o contato normalmente aberto de um relé, ligado entre a fase e o neutro.
Um ponto de projeto: os sensores ficam antes do banco. Assim o Arduino mede o FP já corrigido e o sistema é realimentado.
Sempre trabalhamos com o disjuntor desligado ao mexer na fiação.
""")


def s_banco():
    s = novo_slide()
    titulo(s, "Banco capacitivo binário", "Cinco relés geram todos os valores inteiros de 0 a 30 µF",
           secao="04 · Banco")
    g = imagem(s, MIDIA / "gif_banco_binario.gif", 0.5, 1.45, 7.6, 4.3)
    formas = lista(s, 8.4, 1.6, 4.6, [
        "1, 2, 4, 8: binário puro, cobre 0 a 15",
        "15 µF no lugar de 16: cobre 16 a 30",
        "Algoritmo guloso: 15 → 8 → 4 → 2 → 1",
        "Resolução: 1 µF ≈ 6 VAr a 127 V",
        "Faixa: 0 a ≈ 183 VAr",
    ], tam=15, espaco=0.62)
    cod = caixa_texto(s, 8.4, 4.85, 4.6, 1.5,
                      "for (i = 4; i >= 0; i--)\n  if (resto >= cap[i]) {\n    digitalWrite(rele[i], LOW);\n"
                      "    resto -= cap[i];\n  } else digitalWrite(rele[i], HIGH);",
                      tam=12, cor=TEAL, fonte=MONO)
    leg = legenda(s, 0.5, 5.8, 7.6, "Animação: as 31 combinações dos relés D4–D8")
    animar(s, [g, leg] + formas + [cod], passo=350)
    notas(s, """
[~1 min] Em vez de cinco capacitores iguais, usamos valores em progressão binária: 1, 2, 4 e 8 microfarads cobrem de 0 a 15.
O último estágio é de 15 e não de 16, que é um valor comercial e completa a faixa até 30.
Com isso, cinco relés produzem 31 níveis, de 1 em 1 microfarad.
A animação mostra a contagem. Para escolher os relés, o firmware usa um algoritmo guloso: tenta o maior capacitor primeiro e vai descendo.
Cada microfarad equivale a cerca de 6 VAr a 127 V, então o banco compensa até uns 180 VAr.
""")


def s_linha_tempo():
    s = novo_slide()
    titulo(s, "Etapas de criação", "Reconstruídas a partir dos commits do Git", secao="05 · Desenvolvimento")
    g = imagem(s, MIDIA / "diag_linha_tempo.png", 0.4, 1.35, 12.5, 5.6)
    animar(s, [g])
    notas(s, """
[~1 min] Esta é a linha do tempo, tirada do histórico do Git. Todo o projeto foi versionado, e cada mudança gerou um commit.
No primeiro dia montamos o plano, o firmware inicial e a documentação: lista de materiais, pinagem, calibração e testes.
Ainda no primeiro dia resolvemos o offset do sensor de corrente e o LCD que não mostrava nada, trocando de biblioteca,
e criamos um sketch de diagnóstico do ACS712.
Na segunda sessão fizemos a calibração de tensão e corrente, trocamos todo o método de medição por causa da fase,
e descobrimos o corte de sinal do ZMPT.
Em paralelo, o fork do JUSTMAZZO adicionou a ponte ESP32, o aplicativo Flutter e a compilação automática do APK.
""")


def s_fluxograma():
    s = novo_slide()
    titulo(s, "Firmware ControladorFP", "Arduino C++ · sem bibliotecas de medição · ~12,7 kB de flash",
           secao="05 · Firmware")
    g = imagem(s, MIDIA / "diag_fluxograma.png", 0.4, 1.35, 12.5, 5.6)
    animar(s, [g])
    notas(s, """
[~1 min] O firmware principal segue este fluxo. No setup ele desliga todos os relés, inicializa o LCD e a Serial.
No loop, mede uma janela de 667 amostras, que dá cerca de 20 ciclos de rede, e calcula tensão, corrente, potências e FP.
Mostra no LCD e na Serial. Se já passaram 3 segundos desde a última manobra, decide:
se o FP está abaixo de 0,92, calcula a capacitância necessária e soma ao que já está ligado;
se está acima de 0,98 com o banco ligado, tira 1 microfarad para não sobrecompensar.
O resultado vai para a função acionarBanco, que faz a escolha gulosa dos relés.
""")


def s_medicao():
    s = novo_slide()
    titulo(s, "Medição: amostragem a 2 kHz", "Substituímos a EmonLib por uma medição própria", secao="05 · Firmware")
    g = imagem(s, MIDIA / "diag_medicao.png", 0.4, 1.35, 8.3, 4.7)
    formas = lista(s, 8.9, 1.5, 4.2, [
        "Período fixo: micros() a cada 500 µs",
        "Janela: 667 amostras ≈ 20 ciclos",
        "Offset: média da janela anterior",
        "Vcc real lido pelo bandgap de 1,1 V",
        "Atraso fracionário: interpolação linear",
    ], tam=14, espaco=0.62)
    c = cartao(s, 8.9, 4.75, 4.2, 1.6, "Por que não EmonLib?",
               "A correção de fase dela (PHASECAL)\nnão compensa os ~32° do ZMPT", cor=RED, tam_t=15, tam_c=13)
    animar(s, [g] + formas + [c], passo=350)
    notas(s, """
[~1 min] Começamos com a biblioteca EmonLib, que é a padrão para esse tipo de medição. Mas, como vamos ver na calibração,
a correção de fase dela não dava conta do atraso do nosso sensor. Então escrevemos a medição do zero.
O Arduino lê A0 e A1 a cada 500 microssegundos, com período fixo controlado por micros().
Subtrai o offset, que é a média da janela anterior, e guarda a tensão num buffer circular de 16 posições.
Com esse buffer podemos atrasar a tensão por um número fracionário de amostras, o ATRASO_V, usando interpolação linear.
No fim calculamos os valores eficazes, a potência ativa pela média do produto e o FP. A escala usa a tensão real de alimentação,
medida pela referência interna de 1,1 V do microcontrolador.
""")


def s_medicao_anim():
    s = novo_slide()
    titulo(s, "Compensando a defasagem do sensor", "O transformador do ZMPT101B adianta o sinal de tensão em ~32°",
           secao="05 · Firmware")
    g = imagem(s, MIDIA / "gif_amostragem_atraso.gif", 0.5, 1.4, 8.2, 4.6)
    formas = lista(s, 9.0, 1.6, 4.1, [
        "32° a 60 Hz = 1,47 ms",
        "1,47 ms ÷ 0,5 ms = 2,94 amostras",
        "v[n − 2,94] por interpolação",
        "Ajustável ao vivo pelo comando a<valor>",
    ], tam=15, espaco=0.7)
    c = cartao(s, 9.0, 4.6, 4.1, 1.4, "Resultado", "FP da lâmpada: 0,805 → 0,993", cor=GREEN, tam_t=15, tam_c=16)
    animar(s, [g] + formas + [c], passo=400)
    notas(s, """
[~1 min] Esta animação mostra a ideia. Primeiro, as amostras a cada 500 microssegundos.
Repare que, mesmo com uma lâmpada, que é resistiva, a tensão lida chega adiantada em relação à corrente.
Isso vem do transformador e do filtro do módulo ZMPT. Sem compensar, o Arduino achava que a lâmpada tinha FP 0,8.
Na segunda parte, o buffer atrasa a tensão até ela se alinhar com a corrente, e o FP lido vai para perto de 1.
32 graus a 60 Hz são 1,47 milissegundos, ou 2,94 amostras. Como o valor não é inteiro, interpolamos entre duas amostras.
""")


def s_controle():
    s = novo_slide()
    titulo(s, "Algoritmo de controle", "Calcula direto a capacitância necessária, sem tentativa e erro",
           secao="05 · Firmware")
    eqs = caixa_texto(s, 0.7, 1.55, 5.6, 1.6,
                      "Qc = P · [ tan(acos FP) − tan(acos 0,95) ]\nC = Qc / (2π · 60 · Vrms²)\n"
                      "C_novo = C_atual + C  (limitado a 0–30 µF)",
                      tam=16, cor=AMBER, fonte=MONO)
    ex = tabela(s, 0.7, 3.4, 5.6, [
        ["Exemplo (simulação)", "Valor"],
        ["P (lâmpada + motor)", "350 W"],
        ["Q do motor", "250 VAr"],
        ["FP medido", "0,814"],
        ["Qc calculado", "135 VAr"],
        ["C calculado", "22 µF (15+4+2+1)"],
        ["FP após correção", "0,949 ✓"],
    ], [3.2, 2.4], tam=13, alt_linha=0.4)
    g = imagem(s, MIDIA / "gif_controle.gif", 6.5, 1.45, 6.5, 3.66)
    leg = legenda(s, 6.5, 5.15, 6.5, "Simulação do laço com as mesmas regras do firmware")
    animar(s, [eqs, ex, g, leg], passo=450)
    notas(s, """
[~1 min] O controle não sai ligando capacitor por capacitor. Ele calcula de uma vez a potência reativa que falta para chegar em 0,95
e converte em microfarads pela tensão medida.
Como os sensores ficam antes do banco, a medição já inclui os capacitores ligados, então somamos ao valor atual.
No exemplo, uma carga de 350 W com motor tem FP 0,81. O cálculo dá 135 VAr, ou 22 microfarads: 15 + 4 + 2 + 1.
O FP vai para 0,949, acima do mínimo, e o sistema para de mexer. A simulação ao lado roda exatamente essas regras.
""")


def s_depuracao():
    s = novo_slide()
    titulo(s, "Depuração na bancada", "Problemas reais e como os resolvemos", secao="06 · Bancada")
    g = imagem(s, FOTOS / "recorte_02_a1_flutuando.png", 0.5, 1.5, 6.4, 1.7, borda=GRAY)
    l1 = legenda(s, 0.5, 3.25, 6.4, "A1 desconectado: 18,9 A e FP = 1,000 com uma lâmpada de ~200 W", cor=RED)
    cards = [
        cartao(s, 7.2, 1.45, 5.7, 1.25, "Corrente falsa de 36 A / 18,9 A",
               "pino A1 solto copia A0 (multiplexador do ADC) → reconectar", cor=RED, tam_t=15, tam_c=13),
        cartao(s, 7.2, 2.85, 5.7, 1.25, "LCD aceso mas sem texto",
               "LiquidCrystal_I2C → hd44780 (detecta o backpack) + contraste", cor=PURPLE, tam_t=15, tam_c=13),
        cartao(s, 7.2, 4.25, 5.7, 1.25, "Erro de compilação",
               "offsetI é privado na EmonLib → leitura RMS própria", cor=AMBER, tam_t=15, tam_c=13),
        cartao(s, 7.2, 5.65, 5.7, 1.1, "V ≈ 6 V \"sem carga\"",
               "era o disjuntor desligado: ruído de fundo do sensor", cor=BLUE, tam_t=15, tam_c=13),
    ]
    g2 = imagem(s, FOTOS / "recorte_04_sem_lampada.png", 0.5, 3.95, 6.4, 1.7, borda=GRAY)
    l2 = legenda(s, 0.5, 5.7, 6.4, "A1 religado, disjuntor ligado e sem lâmpada: I ≈ 0,04 A (ruído)", cor=GREEN)
    animar(s, [g, l1] + cards + [g2, l2], passo=400)
    notas(s, """
[~1 min 20 s] A bancada trouxe vários problemas. O mais curioso: com a lâmpada desligada, o Monitor Serial mostrava 36 A.
Depois 18,9 A com FP exatamente 1. O pino A1 estava desconectado. Pino analógico solto no Arduino copia o canal lido antes,
porque o conversor tem um único capacitor de amostragem compartilhado. Então a "corrente" era a própria tensão: daí o FP 1.
O LCD acendia mas não mostrava nada: trocamos a biblioteca LiquidCrystal_I2C pela hd44780, que detecta sozinha o endereço
e a pinagem do módulo I2C, e ajustamos o contraste.
Também tivemos erro de compilação por usar um atributo privado da EmonLib, e uma leitura de 6 V que era só o disjuntor desligado.
Embaixo, o caso correto: disjuntor ligado sem lâmpada, tensão presente e corrente perto de zero.
""")


def s_calib_vi():
    s = novo_slide()
    titulo(s, "Calibração 1 e 2: faixa do ADC, tensão e corrente", "Carga de referência: lâmpada incandescente de 500 W (resistiva)",
           secao="06 · Calibração")
    g1 = imagem(s, FOTOS / "recorte_05_lampada_sem_cal.png", 0.5, 1.55, 6.1, 1.6, borda=GRAY)
    l1 = legenda(s, 0.5, 3.2, 6.1, "Antes: V = 298 V e I = 2,17 A (valores padrão)", cor=RED)
    g2 = imagem(s, FOTOS / "recorte_06_vcal_icall.png", 6.8, 1.55, 6.1, 1.6, borda=GRAY)
    l2 = legenda(s, 6.8, 3.2, 6.1, "Depois: V = 128,9 V e I = 1,63 A", cor=GREEN)
    t = tabela(s, 0.5, 4.0, 7.6, [
        ["Grandeza", "Instrumento", "Serial", "Nova constante"],
        ["Tensão", "128,7 V (multímetro)", "298,0 V", "V_CAL = 234,26 × 128,7/298 = 101,17"],
        ["Corrente", "1,6 A (alicate)", "2,17 A", "I_CAL = 15,15 × 1,6/2,17 = 11,17"],
    ], [1.2, 2.0, 1.1, 3.3], tam=13, alt_linha=0.55)
    c = cartao(s, 8.4, 4.0, 4.5, 1.65, "Regra de três",
               "CAL novo = CAL atual × instrumento ÷ Serial\nFP ainda 0,805 → falta a fase", cor=AMBER, tam_t=15,
               tam_c=13)
    g0 = imagem(s, FOTOS / "recorte_01_zmpt_sem_sinal.png", 0.5, 5.85, 4.3, 1.1, borda=GRAY)
    l0 = caixa_texto(s, 5.0, 5.9, 7.9, 1.0,
                     "Etapa 1 (trimpot): no início A0 ficava em [506–511], sem sinal de tensão. Girando o trimpot "
                     "do ZMPT, a faixa abriu (depois vimos que abriu demais).", tam=13, cor=MUTED)
    animar(s, [g1, l1, g2, l2, t, c, g0, l0], passo=400)
    notas(s, """
[~1 min] A calibração tem três etapas. Na primeira, ajustamos o trimpot do ZMPT para o sinal ocupar bem a faixa do conversor.
Na segunda, com uma lâmpada incandescente como carga de referência, comparamos o Serial com o multímetro e o alicate.
O Serial dizia 298 V e 2,17 A; os instrumentos, 128,7 V e 1,6 A. Uma regra de três corrige as constantes de escala.
Depois disso tensão e corrente ficaram dentro de 1 a 2 por cento.
Mas repare no FP: 0,805. Uma lâmpada incandescente é resistiva, o FP real é 1. Faltava corrigir a fase.
""")


def s_calib_fase():
    s = novo_slide()
    titulo(s, "Calibração 3: a fase não fechava", "Correção de fase da EmonLib (FASE_CAL) com a lâmpada resistiva",
           secao="06 · Calibração")
    g = imagem(s, MIDIA / "graf_fase_cal.png", 0.4, 1.4, 7.9, 4.45)
    g2 = imagem(s, FOTOS / "recorte_08_fasecal_m50.png", 8.5, 1.5, 4.5, 1.2, borda=GRAY)
    l2 = legenda(s, 8.5, 2.75, 4.5, "FASE_CAL = −5: FP travado em 1,000 e P = 253 W", tam=11, cor=RED)
    formas = lista(s, 8.5, 3.4, 4.6, [
        "Positivos: FP piora (0,88 → 0,69)",
        "Negativos: P cresce e P/S passa de 1",
        "O sketch limitava FP a 1 e escondia o erro",
        "Conclusão: trocar o método de medição",
    ], tam=14, espaco=0.7)
    animar(s, [g, g2, l2] + formas, passo=400)
    notas(s, """
[~1 min 10 s] A EmonLib tem um parâmetro de correção de fase, o PHASECAL. Fizemos uma varredura com a lâmpada.
Com valores positivos o FP só piorava: 0,88, 0,85, até 0,69.
Com valores negativos o Serial passou a mostrar FP 1,000, o que parecia ótimo. Mas era porque o código limitava o FP a 1.
Calculando P dividido por S de verdade, dava entre 1,11 e 1,22, o que é fisicamente impossível.
A potência ativa crescia de 231 para 253 W com a mesma lâmpada.
O motivo: a EmonLib corrige a fase interpolando entre duas amostras consecutivas, e isso só funciona para defasagens pequenas.
Os 32 graus do nosso ZMPT exigiam extrapolar muito. Por isso reescrevemos a medição com o buffer de atraso.
""")


def s_calib_corte():
    s = novo_slide()
    titulo(s, "O último detalhe: o sinal do ZMPT estava cortando", "Com ATRASO_V, o FP parou em 0,98 para qualquer atraso",
           secao="06 · Calibração")
    g = imagem(s, MIDIA / "gif_corte_zmpt.gif", 0.4, 1.4, 6.9, 3.9)
    g1 = imagem(s, FOTOS / "recorte_09_atraso_corte.png", 7.5, 1.55, 5.4, 1.45, borda=GRAY)
    l1 = legenda(s, 7.5, 3.05, 5.4, "Antes: A0 [105–783], o máximo nunca muda → FP ≈ 0,98", tam=12, cor=RED)
    g2 = imagem(s, FOTOS / "recorte_10_final.png", 7.5, 3.85, 5.4, 1.45, borda=GRAY)
    l2 = legenda(s, 7.5, 5.35, 5.4, "Depois: A0 [280–740] → FP entre 0,989 e 0,997", tam=12, cor=GREEN)
    leg = caixa_texto(s, 0.5, 5.45, 6.8, 1.3,
                      "O amplificador do módulo, alimentado com 5 V, satura perto de 783 no ADC.\n"
                      "Reduzimos o ganho no trimpot e recalibramos: V_CAL = 101,17 × 128,7 / 81,0 = 160,75.",
                      tam=13, cor=FG)
    animar(s, [g, g1, l1, g2, l2, leg], passo=400)
    notas(s, """
[~1 min 10 s] Com o novo método o FP subiu para 0,98, mas parou ali: testamos atrasos de 2,6 a 3,5 e sempre dava cerca de 0,98.
Se não muda com a fase, o problema não é fase. Olhando o Monitor Serial com atenção, o valor máximo de A0 era sempre 783 ou 784,
em todas as linhas, enquanto o mínimo variava.
O amplificador operacional do módulo, alimentado com 5 V, não consegue passar de cerca de 3,8 V. O topo da senoide era achatado.
Tensão deformada não é proporcional à corrente, então o FP nunca chega a 1.
Giramos o trimpot para reduzir o ganho até a faixa de 280 a 740. Como o ganho mudou, recalculamos a constante de tensão.
O FP da lâmpada foi para entre 0,989 e 0,997. Agora o sketch de calibração avisa quando o sinal está cortando.
""")


def s_calib_resultado():
    s = novo_slide()
    titulo(s, "Resultado da calibração", secao="06 · Calibração")
    g = imagem(s, MIDIA / "graf_evolucao.png", 0.4, 1.2, 8.0, 4.5)
    t = tabela(s, 8.7, 1.5, 4.2, [
        ["Constante", "Valor final"],
        ["V_CAL", "160,75"],
        ["I_CAL", "11,17"],
        ["ATRASO_V", "2,94 amostras"],
        ["Faixa A0", "≈ 280 – 740"],
        ["Rede medida", "128,7 V"],
    ], [2.0, 2.2], tam=14, alt_linha=0.45)
    formas = lista(s, 8.7, 4.4, 4.3, [
        "Tensão e corrente: erro ≤ 2 %",
        "FP com carga resistiva: 0,993",
        "Comandos v, i, a ajustam ao vivo",
    ], tam=14, espaco=0.55, cor=GREEN)
    leg = caixa_texto(s, 0.6, 5.85, 7.8, 0.9,
                      "Sketch CalibracaoSensores: relés desligados, FP sem limite (mostra P/S > 1), "
                      "aviso \"A0 CORTANDO\". Procedimento em docs/CALIBRACAO.md.", tam=12, cor=MUTED)
    animar(s, [g, t] + formas + [leg], passo=400)
    notas(s, """
[~50 s] Este gráfico resume a evolução da precisão do FP com a mesma lâmpada, cujo valor real é 1.
Partimos de 0,805, a EmonLib chegou no máximo a 0,88, a medição própria com atraso foi a 0,98 e,
sem o corte do sinal, a 0,993. O restante é ruído do sensor de corrente, que está usando só 8 por cento da sua faixa de 20 A.
Os valores finais estão na tabela e já foram gravados no firmware do controlador.
Uma lição: deixar o sketch de calibração mostrar valores impossíveis, como FP maior que 1, ajudou a achar o problema.
""")


def s_esp32():
    s = novo_slide()
    titulo(s, "Integração: ponte Wi-Fi com ESP32", "Contribuição do fork JUSTMAZZO · firmware/PonteWiFiESP32",
           secao="07 · Integração")
    g = imagem(s, MIDIA / "diag_divisor.png", 0.4, 1.4, 7.6, 4.3)
    formas = lista(s, 8.3, 1.55, 4.8, [
        "ESP32 só comunica: medição e relés ficam no Uno",
        "SoftAP próprio: ControladorFP-UFMT",
        "Servidor HTTP em 192.168.4.1:80",
        "JSON escrito à mão, sem ArduinoJson",
        "Uno offline se ficar 5 s sem quadro",
        "Calibração salva na EEPROM do Uno",
    ], tam=14, espaco=0.6, cor=PURPLE)
    cod = caixa_texto(s, 0.6, 5.85, 12.4, 0.9,
                      "Uno → ESP32:  $V,I,P,S,FP,C,AUTO,V_CAL,I_CAL,FASE_CAL\\n        "
                      "ESP32 → Uno:  MODE:AUTO | MODE:MAN | CAP:<0..30> | CAL:<v>,<i>,<fase>",
                      tam=13, cor=TEAL, fonte=MONO)
    animar(s, [g] + formas + [cod], passo=350)
    notas(s, """
[~1 min] A integração com o repositório do JUSTMAZZO acrescenta acesso remoto. A decisão de arquitetura foi manter o ESP32 só como ponte:
toda a medição e o acionamento continuam no Uno, que já estava validado.
Os dois conversam por UART a 9600 bps. Como o ESP32 trabalha com 3,3 V, o sinal de 5 V do Uno passa por um divisor de 1 e 2 kΩ.
No sentido contrário, 3,3 V já é lido como nível alto pelo Uno.
O ESP32 cria uma rede Wi-Fi própria, então não depende de roteador na apresentação, e expõe uma API HTTP com JSON.
O protocolo serial é texto simples: o Uno manda uma linha de telemetria começando com cifrão, e o ESP32 manda comandos de modo,
capacitância e calibração, que o Uno grava na EEPROM.
""")


def s_api():
    s = novo_slide()
    titulo(s, "Fluxo de dados e API HTTP", secao="07 · Integração")
    g = imagem(s, MIDIA / "gif_fluxo_dados.gif", 0.4, 1.25, 7.4, 4.16)
    t = tabela(s, 8.0, 1.4, 5.0, [
        ["Rota", "Uso"],
        ["GET /api/status", "telemetria + estágios"],
        ["POST /api/mode", "{\"auto\": true | false}"],
        ["POST /api/cap", "{\"cap_uf\": 0..30}"],
        ["POST /api/cal", "v_cal, i_cal, fase_cal"],
    ], [2.2, 2.8], tam=13, alt_linha=0.45)
    js = caixa_texto(s, 8.0, 3.85, 5.0, 2.5,
                     '{ "v":128.9, "i":1.633, "p":169.4,\n  "s":210.5, "fp":0.805,\n  "cap_uf":0,\n'
                     '  "estagios":[false,false,false,false,false],\n  "auto":true, "uno_online":true,\n'
                     '  "age_ms":412 }', tam=12, cor=AMBER, fonte=MONO)
    leg = legenda(s, 0.4, 5.5, 7.4, "O app consulta /api/status a cada 1 s; comandos usam POST com CORS liberado")
    animar(s, [g, leg, t, js], passo=400)
    notas(s, """
[~50 s] Aqui está o caminho dos dados. A telemetria sai do Uno pela UART, o ESP32 guarda o último quadro e responde ao app.
O aplicativo consulta a rota de status uma vez por segundo. A resposta é um JSON com tensão, corrente, potências, FP,
capacitância, quais estágios estão ligados, o modo e há quanto tempo chegou o último quadro do Uno.
Para comandar, o app faz POST em três rotas: modo automático ou manual, capacitância manual e calibração remota.
""")


def s_app():
    s = novo_slide()
    titulo(s, "Aplicativo Flutter", "app/ · Android · Material 3 · fl_chart", secao="07 · Integração")
    g = imagem(s, FOTOS / "ilustr_app.jpg", 0.6, 1.45, 3.3, 5.15)
    l = legenda(s, 0.4, 6.62, 3.7, "mockup ilustrativo da aba Monitor", tam=10)
    cards = [
        cartao(s, 4.3, 1.4, 4.2, 2.55, "Monitor",
               "FP com cor por faixa\nV, I, P, S e Q\nestado dos 5 estágios\ngráfico com linhas 0,92 e 0,95",
               cor=BLUE, tam_t=18, tam_c=13),
        cartao(s, 8.7, 1.4, 4.2, 2.55, "Controle",
               "Automático ↔ Manual\nescolha dos estágios D4–D8\natalhos 0 · 5 · 10 · 15 · 23 · 30 µF",
               cor=AMBER, tam_t=18, tam_c=13),
        cartao(s, 4.3, 4.15, 4.2, 2.55, "Ajustes",
               "IP e porta do ESP32\ncalibração remota → EEPROM\nvincular Wi-Fi sem internet (Android)",
               cor=TEAL, tam_t=18, tam_c=13),
        cartao(s, 8.7, 4.15, 4.2, 2.55, "Modo Simulação",
               "bancada virtual 127 V / 60 Hz\npermite demonstrar o app\nsem o hardware ligado",
               cor=GREEN, tam_t=18, tam_c=13),
    ]
    animar(s, [g, l] + cards, passo=350)
    notas(s, """
[~1 min] O aplicativo foi feito em Flutter e tem três abas. O Monitor mostra o FP com cor verde, amarela ou vermelha,
as grandezas elétricas, quais capacitores estão ligados e um gráfico do FP com as linhas de 0,92 e 0,95.
A aba Controle alterna entre automático e manual e permite escolher os estágios, com atalhos de valores comuns.
A aba Ajustes configura o endereço do ESP32 e envia a calibração, que fica salva na EEPROM.
Um detalhe de Android: a rede do ESP32 não tem internet, e o celular tende a abandoná-la. O app força o tráfego por ela.
E o Modo Simulação permite demonstrar o app sem o hardware.
""")


def s_ci():
    s = novo_slide()
    titulo(s, "Versionamento e CI", "Git em todas as etapas + GitHub Actions para o APK", secao="07 · Integração")
    etapas = [("checkout", GRAY), ("Java 17", BLUE), ("Flutter 3.29.3", BLUE), ("pub get", TEAL),
              ("analyze", AMBER), ("test", AMBER), ("build apk", GREEN), ("artefato", GREEN)]
    formas = []
    for k, (t, cor) in enumerate(etapas):
        x = 0.6 + k * 1.55
        r = retangulo(s, x, 1.65, 1.35, 0.85, cor_borda=cor)
        tf = r.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        rr = p.add_run()
        rr.text = t
        rr.font.size = Pt(13)
        rr.font.bold = True
        rr.font.color.rgb = FG
        rr.font.name = FONTE
        formas.append(r)
    leg = legenda(s, 0.6, 2.6, 12.2, ".github/workflows/build-apk.yml · roda a cada push em app/ · gera controlador-fp-release-apk")
    arvore = caixa_texto(s, 0.6, 3.15, 6.2, 3.7,
                         "controlador-fator-potencia/\n├── firmware/\n│   ├── ControladorFP/\n│   ├── CalibracaoSensores/\n"
                         "│   ├── PonteWiFiESP32/\n│   ├── SomenteCorrente/ · DiagnosticoACS712/ · TesteLCD/\n"
                         "├── app/            (Flutter)\n├── docs/           (BOM, pinagem, calibração, testes)\n"
                         "├── scripts/        (compilar.ps1, upload.ps1)\n└── apresentacao/",
                         tam=13, cor=FG, fonte=MONO)
    itens = lista(s, 7.2, 3.3, 5.8, [
        "Cada alteração vira commit + push automático",
        "Sketches auxiliares isolam cada módulo",
        "arduino-cli compila tudo pelo script",
        "Testes do app: estado, telemetria e widgets",
        "CI pinado: Flutter 3.29.3 + Java 17 + Gradle 8.10",
    ], tam=14, espaco=0.62)
    animar(s, formas + [leg, arvore] + itens, passo=200)
    notas(s, """
[~50 s] O projeto inteiro foi versionado no Git, com commit e push a cada alteração. Isso nos deu a linha do tempo que mostramos
e permitiu voltar atrás quando uma mudança não funcionou.
Criamos sketches pequenos para testar cada módulo isolado: só corrente, diagnóstico do ACS712 e teste do LCD.
No fork, o aplicativo ganhou um pipeline no GitHub Actions: a cada push na pasta do app ele instala Java e Flutter,
analisa o código, roda os testes e gera o APK para baixar direto no celular.
As versões ficaram fixas porque versões diferentes de Flutter e Gradle quebravam o build.
""")


def s_integracao_pendente():
    s = novo_slide()
    titulo(s, "Unindo os dois repositórios", "O que já está alinhado e o que falta portar", secao="07 · Integração")
    c1 = cartao(s, 0.6, 1.5, 6.0, 2.6, "Repositório principal",
                "medição própria a 2 kHz com ATRASO_V\ncalibração validada na bancada\nLCD com hd44780\n"
                "aviso de corte do ZMPT", cor=GREEN, tam_t=18, tam_c=14)
    c2 = cartao(s, 6.8, 1.5, 6.0, 2.6, "Fork JUSTMAZZO",
                "ponte ESP32 + API HTTP\napp Flutter + CI do APK\nEEPROM e comandos MODE/CAP/CAL\n"
                "firmware ainda com EmonLib e FASE_CAL", cor=PURPLE, tam_t=18, tam_c=14)
    formas = lista(s, 0.7, 4.4, 12, [
        "Portar o protocolo serial e a EEPROM para o ControladorFP com ATRASO_V",
        "Campo fase_cal da API passa a transportar ATRASO_V (mesma posição no quadro)",
        "Trocar LiquidCrystal_I2C por hd44780 no firmware do fork",
        "Validar o laço completo com carga indutiva real e o app conectado",
    ], tam=16, espaco=0.58)
    animar(s, [c1, c2] + formas, passo=350)
    notas(s, """
[~50 s] Sendo transparentes sobre o estado da integração: os dois repositórios evoluíram em paralelo.
O nosso tem a medição nova e a calibração validada. O fork tem a ponte, o app e o CI, mas o firmware do Uno dele ainda é a versão
antiga, com EmonLib e FASE_CAL, que vimos que não funciona com o nosso sensor.
O próximo passo é levar o protocolo serial e a EEPROM do fork para o nosso firmware. O campo de fase da API pode transportar o ATRASO_V
sem mudar o app, porque ocupa a mesma posição no quadro.
""")


def s_resultados():
    s = novo_slide()
    titulo(s, "Resultados e lições aprendidas", secao="08 · Conclusão")
    c1 = cartao(s, 0.6, 1.45, 6.0, 2.9, "Resultados",
                "V e I com erro ≤ 2 % contra multímetro e alicate\nFP de carga resistiva: 0,993\n"
                "Controle validado em simulação: 0,81 → 0,95\nBanco de 31 níveis com 5 relés\nApp + API com modo simulação",
                cor=GREEN, tam_t=19, tam_c=14)
    c2 = cartao(s, 6.8, 1.45, 6.0, 2.9, "Lições",
                "Medir antes de confiar: limitar FP a 1 escondeu o erro\nPino analógico solto gera leituras \"plausíveis\"\n"
                "Biblioteca pronta nem sempre serve ao sensor real\nOlhar os dados brutos (mín./máx. do ADC)\n"
                "Testar cada módulo isolado antes de integrar", cor=AMBER, tam_t=19, tam_c=14)
    c3 = cartao(s, 0.6, 4.55, 12.2, 2.2, "Limitação conhecida",
                "O FP calculado como P/S não tem sinal: o firmware não distingue carga indutiva de capacitiva.\n"
                "Se o motor desligar com capacitores ligados, o FP cai por excesso de capacitância e o controle pode reagir errado.\n"
                "Correção prevista: calcular Q com a tensão atrasada de 90° (≈ 8,3 amostras, cabe no buffer de 16).",
                cor=RED, tam_t=17, tam_c=13)
    animar(s, [c1, c2, c3], passo=500)
    notas(s, """
[~1 min 10 s] Como resultado, temos tensão e corrente com erro de até 2 por cento, FP de carga resistiva medido em 0,993,
o algoritmo de controle validado em simulação e a ponte com aplicativo funcionando inclusive em modo simulação.
As lições: não confiar num número que parece bom; o FP de 1,000 escondia um erro de 20 por cento.
Um pino solto produz leituras plausíveis. Biblioteca pronta nem sempre serve ao seu sensor.
E olhar os dados brutos, como o mínimo e o máximo do conversor, foi o que resolveu o último problema.
Uma limitação importante: o FP como P sobre S não diz se a carga é indutiva ou capacitiva.
Se o motor desligar com capacitores ligados, o controle pode reagir errado. A correção é calcular Q com a tensão atrasada de 90 graus,
que cabe no buffer que já temos.
""")


def s_futuro():
    s = novo_slide()
    titulo(s, "Conclusão e próximos passos", secao="08 · Conclusão")
    con = caixa_texto(s, 0.7, 1.45, 12, 1.3,
                      "Construímos um controlador de FP funcional e de baixo custo: da teoria à bancada, com medição própria "
                      "calibrada, banco binário de 31 níveis e acesso remoto por app. O maior aprendizado veio da calibração.",
                      tam=18, cor=FG)
    formas = lista(s, 0.7, 3.0, 12, [
        "Teste com carga indutiva real (motor / reator): FP ≥ 0,92 sem oscilação dos relés",
        "Sinal de Q para distinguir indutivo × capacitivo e retirar capacitores com segurança",
        "Unificar firmware: medição ATRASO_V + protocolo ESP32 + EEPROM",
        "ACS712 de 5 A ou mais voltas no sensor para cargas pequenas (menos ruído)",
        "Contatores ou relés de estado sólido com zero-crossing para chaveamento suave",
        "Registro histórico (cartão SD ou nuvem) e alarmes no app",
    ], tam=17, espaco=0.6, cor=TEAL)
    animar(s, [con] + formas, passo=350)
    notas(s, """
[~50 s] Para concluir: construímos um controlador de fator de potência funcional e barato, cobrindo da teoria até a bancada.
Os próximos passos são o teste com carga indutiva real, o sinal da potência reativa, a unificação do firmware com a ponte ESP32,
um sensor de corrente mais adequado para cargas pequenas, chaveamento mais suave dos capacitores e registro histórico no app.
""")


def s_fim():
    s = novo_slide()
    g = imagem(s, MIDIA / "gif_triangulo.gif", 7.0, 1.6, 5.8, 3.26)
    t1 = caixa_texto(s, 0.8, 2.2, 6, 1.0, "Obrigado!", tam=54, negrito=True)
    t2 = caixa_texto(s, 0.8, 3.4, 6, 0.6, "Perguntas?", tam=28, cor=AMBER)
    eq = caixa_texto(s, 0.8, 4.3, 6, 0.9,
                     ["Reinaldo Santana · Guilherme Emanuel Ferraz", "João Vitor Soares · Nicholas Amarante"],
                     tam=15, cor=FG)
    t3 = caixa_texto(s, 0.8, 5.5, 12, 1.0,
                     "github.com/Kingnaldo-png/-controlador-fator-potencia\ngithub.com/JUSTMAZZO/-controlador-fator-potencia",
                     tam=14, cor=MUTED, fonte=MONO)
    animar(s, [t1, t2, g, eq, t3], passo=350)
    notas(s, """
[~20 s + perguntas] Obrigado. O código, a documentação e esta apresentação estão nos repositórios. Ficamos abertos a perguntas.
Possíveis perguntas: por que binário e não estágios iguais (mais níveis com menos relés); por que não usar EmonLib
(a correção de fase dela não alcança 32°); como evitar oscilação (3 s entre manobras e faixa morta entre 0,92 e 0,98);
segurança (disjuntor, isolação dos sensores, capacitores AC).
""")


for f in [s_capa, s_roteiro, s_fp_teoria, s_motivacao, s_objetivos, s_referencias, s_arquitetura, s_componentes,
          s_pinagem, s_potencia, s_banco, s_linha_tempo, s_fluxograma, s_medicao, s_medicao_anim, s_controle,
          s_depuracao, s_calib_vi, s_calib_fase, s_calib_corte, s_calib_resultado, s_esp32, s_api, s_app, s_ci,
          s_integracao_pendente, s_resultados, s_futuro, s_fim]:
    f()

rodape_todos()
for sl in slides_info:
    timing = sl._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}timing")
    if timing is not None:
        sl._element.remove(timing)
    transicao(sl)
    if timing is not None:
        sl._element.append(timing)

prs.save(SAIDA)
print("salvo", SAIDA, len(slides_info), "slides")
