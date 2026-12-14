"""Preenche o modelo do Relatório Executivo com o projeto CAFP.

Entrada: modelo_limpo.docx (modelo do professor reparado pelo Word)
Saída:   Relatorio_Executivo_CAFP.docx (campos/índices são atualizados depois pelo Word)
"""

from copy import deepcopy
from pathlib import Path

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm
from docx.table import Table
from PIL import Image

AQUI = Path(__file__).parent
RAIZ = AQUI.parent
MIDIA = AQUI / "midia"
FOTOS = RAIZ / "apresentacao" / "midia" / "fotos"
SAIDA = AQUI / "Relatorio_Executivo_CAFP.docx"

ACRONIMO = "CAFP"
NOME = "Controlador Automático de Fator de Potência"
TITULO = f"{ACRONIMO} – {NOME}"
ALUNOS = ["Reinaldo Santana", "Guilherme Emanuel Ferraz", "João Vitor Soares", "Nicholas Amarante"]
REPO = "https://github.com/Kingnaldo-png/-controlador-fator-potencia"
FORK = "https://github.com/JUSTMAZZO/-controlador-fator-potencia"

d = docx.Document(AQUI / "modelo_limpo.docx")
P = list(d.paragraphs)
T = list(d.tables)
remover = []


# ---------------------------------------------------------------- utilidades XML

def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


def rpr(negrito=False, italico=False, cor=None, tam=None, fonte=None):
    r = el("w:rPr")
    if fonte:
        r.append(el("w:rFonts", **{"w:ascii": fonte, "w:hAnsi": fonte, "w:cs": fonte}))
    if negrito:
        r.append(el("w:b"))
        r.append(el("w:bCs"))
    if italico:
        r.append(el("w:i"))
        r.append(el("w:iCs"))
    if cor:
        r.append(el("w:color", **{"w:val": cor}))
    if tam:
        r.append(el("w:sz", **{"w:val": tam}))
        r.append(el("w:szCs", **{"w:val": tam}))
    return r


def run(texto, base=None, **fmt):
    r = el("w:r")
    if base is not None:
        r.append(deepcopy(base))
    elif fmt:
        r.append(rpr(**fmt))
    partes = texto.split("\n")
    for k, parte in enumerate(partes):
        if k:
            r.append(el("w:br"))
        t = el("w:t")
        t.text = parte
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        r.append(t)
    return r


def runs_marcados(texto, base=None, **fmt):
    """'**negrito**' vira run em negrito; o resto herda base/fmt."""
    saida = []
    for k, trecho in enumerate(texto.split("**")):
        if not trecho:
            continue
        if k % 2:
            if base is not None:
                b = deepcopy(base)
                pos = 1 if len(b) and b[0].tag in (qn("w:rStyle"), qn("w:rFonts")) else 0
                if b.find(qn("w:b")) is None:
                    b.insert(pos, el("w:bCs"))
                    b.insert(pos, el("w:b"))
                saida.append(run(trecho, base=b))
            else:
                saida.append(run(trecho, **{**fmt, "negrito": True}))
        else:
            saida.append(run(trecho, base=base, **fmt))
    return saida


def ppr(antes=None, depois=None, jc=None, primeira=None, esq=None, pendente=None, manter_prox=False, linha=None):
    p = el("w:pPr")
    if manter_prox:
        p.append(el("w:keepNext"))
    if antes is not None or depois is not None or linha is not None:
        sp = el("w:spacing")
        if antes is not None:
            sp.set(qn("w:before"), str(antes))
        if depois is not None:
            sp.set(qn("w:after"), str(depois))
        if linha is not None:
            sp.set(qn("w:line"), str(linha))
            sp.set(qn("w:lineRule"), "auto")
        p.append(sp)
    if primeira is not None or esq is not None or pendente is not None:
        ind = el("w:ind")
        if esq is not None:
            ind.set(qn("w:left"), str(esq))
        if pendente is not None:
            ind.set(qn("w:hanging"), str(pendente))
        if primeira is not None:
            ind.set(qn("w:firstLine"), str(primeira))
        p.append(ind)
    if jc:
        p.append(el("w:jc", **{"w:val": jc}))
    return p


def limpar_runs(p_el):
    for filho in list(p_el):
        if filho.tag != qn("w:pPr"):
            p_el.remove(filho)


def substituir(par, antigo, novo):
    for r in par.runs:
        if antigo in r.text:
            r.text = r.text.replace(antigo, novo)
            return True
    if antigo in par.text:
        texto = par.text.replace(antigo, novo)
        base = par.runs[0]._r.rPr
        base = deepcopy(base) if base is not None else None
        limpar_runs(par._p)
        par._p.append(run(texto, base=base))
        return True
    return False


# ---------------------------------------------------------------- cursor de inserção

LEG_PPR = deepcopy(P[63]._p.pPr)
LEG_RPR = rpr(italico=True, cor="44546A")
LARG_UTIL_CM = 15.0


class Cursor:
    def __init__(self, ref):
        self.ref = ref._p if hasattr(ref, "_p") else (ref._tbl if hasattr(ref, "_tbl") else ref)

    def _por(self, e):
        self.ref.addnext(e)
        self.ref = e
        return e

    def paragrafo(self, texto="", pp=None, **fmt):
        p = el("w:p")
        p.append(pp if pp is not None else ppr(antes=120, depois=0))
        for r in runs_marcados(texto, **fmt):
            p.append(r)
        return self._por(p)

    def texto(self, *paragrafos):
        for t in paragrafos:
            self.paragrafo(t)

    def itens(self, *linhas):
        for t in linhas:
            p = el("w:p")
            p.append(ppr(antes=60, depois=0, esq=709, pendente=284))
            p.append(run("•\t"))
            for r in runs_marcados(t):
                p.append(r)
            self._por(p)

    def subtitulo(self, texto):
        return self.paragrafo(f"**{texto}**", pp=ppr(antes=240, depois=60, primeira=0, manter_prox=True))

    def legenda(self, tipo, texto, acima=False):
        p = el("w:p")
        pp = deepcopy(LEG_PPR)
        if acima:
            pp.insert(0, el("w:keepNext"))
        p.append(pp)
        p.append(run(f"{tipo} ", base=LEG_RPR))
        fld = el("w:fldSimple", **{"w:instr": f" SEQ {tipo} \\* ARABIC "})
        fld.append(run("1", base=LEG_RPR))
        p.append(fld)
        p.append(run(f" – {texto}", base=LEG_RPR))
        return self._por(p)

    def fonte(self, texto):
        return self.paragrafo(texto, pp=ppr(antes=0, depois=120, jc="center", primeira=0), tam=18)

    def figura(self, caminho, legenda, largura_cm=LARG_UTIL_CM, fonte="(Fonte: elaborado pelos autores.)"):
        with Image.open(caminho) as im:
            w, h = im.size
        largura = min(largura_cm, LARG_UTIL_CM)
        if h / w * largura > 11.5:
            largura = 11.5 * w / h
        par = d.add_paragraph()
        par._p.insert(0, ppr(antes=120, depois=60, jc="center", primeira=0, manter_prox=True))
        par.add_run().add_picture(str(caminho), width=Cm(largura))
        self._por(par._p)
        self.legenda("Figura", legenda)
        if fonte:
            self.ref.find(qn("w:pPr")).find(qn("w:spacing")).set(qn("w:after"), "0")
            self.fonte(fonte)

    def tabela(self, cab, linhas, larguras, legenda=None, tam=18, destaque=None):
        if legenda:
            self.legenda("Tabela", legenda, acima=True)
        t = d.add_table(rows=1 + len(linhas), cols=len(cab))
        tbl = t._tbl
        tblpr = tbl.tblPr
        for velho in tblpr.findall(qn("w:tblStyle")) + tblpr.findall(qn("w:tblLook")):
            tblpr.remove(velho)
        tblpr.append(el("w:jc", **{"w:val": "center"}))
        tblpr.append(deepcopy(T[0]._tbl.tblPr.find(qn("w:tblBorders"))))
        tblpr.append(el("w:tblLayout", **{"w:type": "fixed"}))
        tblpr.append(el("w:tblLook", **{"w:val": "0400"}))
        for k, larg in enumerate(larguras):
            tbl.tblGrid.getchildren()[k].set(qn("w:w"), str(int(larg * 567)))
        for i, linha in enumerate([cab] + linhas):
            for j, valor in enumerate(linha):
                c = t.cell(i, j)
                c.width = Cm(larguras[j])
                tc = c._tc
                if i == 0:
                    tcpr = tc.get_or_add_tcPr()
                    tcpr.append(el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": "D9E2F3"}))
                p = c.paragraphs[0]._p
                limpar_runs(p)
                pp = p.find(qn("w:pPr"))
                if pp is not None:
                    p.remove(pp)
                p.insert(0, ppr(antes=30, depois=30, primeira=0, jc="center" if i == 0 else "left", linha=240))
                negrito = i == 0 or (destaque is not None and i - 1 in destaque)
                for r in runs_marcados(str(valor), tam=tam, negrito=negrito):
                    p.append(r)
            if i == 0:
                trpr = t.rows[0]._tr.get_or_add_trPr()
                trpr.append(el("w:tblHeader"))
        self._por(tbl)
        self.paragrafo("", pp=ppr(antes=0, depois=0))
        return t


def apos(par):
    return Cursor(par)


def marcar_remocao(*pars):
    remover.extend(pars)


def preencher_celula(cel, texto):
    paras = cel.paragraphs
    base = None
    if paras[0].runs:
        base = paras[0].runs[-1]._r.rPr
        base = deepcopy(base) if base is not None else None
    for extra in paras[1:]:
        extra._p.getparent().remove(extra._p)
    p = paras[0]._p
    limpar_runs(p)
    pp = p.find(qn("w:pPr"))
    if pp is not None and pp.find(qn("w:jc")) is None:
        jc = el("w:jc", **{"w:val": "left"})
        rp = pp.find(qn("w:rPr"))
        if rp is not None:
            rp.addprevious(jc)
        else:
            pp.append(jc)
    for r in runs_marcados(texto, base=base):
        p.append(r)


def ficha(modelo_tbl, valores):
    novo = deepcopy(modelo_tbl)
    t = Table(novo, d._body)
    preencher_celula(t.rows[0].cells[0], valores[0])
    for k, v in enumerate(valores[1:], start=1):
        preencher_celula(t.rows[k].cells[1], v)
    return novo


# ================================================================ CAPA E FOLHA DE ROSTO

substituir(P[2], "Acrônimo - Nome do Projeto de Sistema Embarcado", TITULO)
for par, nome in zip(P[8:12], ALUNOS):
    substituir(par, "Discente: ", f"Discente: {nome}")
substituir(P[23], "fevereiro de 2026", "dezembro de 2026")
substituir(P[25], "Acrônimo - Nome do Projeto de Sistemas Embarcados", TITULO)
substituir(P[35], "Acrônimo", ACRONIMO)

for sec in d.sections:
    for h in (sec.header, sec.first_page_header):
        if h.is_linked_to_previous:
            continue
        for par in h.paragraphs:
            substituir(par, "Nome do Projeto de Sistema Embarcado", TITULO)


# ---------------------------------------------------------------- índices de figuras e tabelas

def campo_toc(sdt, instr):
    conteudo = sdt.find(qn("w:sdtContent"))
    for filho in list(conteudo):
        conteudo.remove(filho)
    p = el("w:p")
    p.append(ppr(antes=0, depois=0, primeira=0, jc="left"))
    r1 = el("w:r")
    r1.append(el("w:fldChar", **{"w:fldCharType": "begin"}))
    r2 = el("w:r")
    it = el("w:instrText")
    it.text = instr
    it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r2.append(it)
    r3 = el("w:r")
    r3.append(el("w:fldChar", **{"w:fldCharType": "separate"}))
    r4 = run("Atualize o campo (F9) para gerar o índice.")
    r5 = el("w:r")
    r5.append(el("w:fldChar", **{"w:fldCharType": "end"}))
    for r in (r1, r2, r3, r4, r5):
        p.append(r)
    conteudo.append(p)


for par_titulo, rotulo in ((P[41], "Figura"), (P[44], "Tabela")):
    sdt = par_titulo._p.getnext()
    assert sdt.tag == qn("w:sdt"), sdt.tag
    campo_toc(sdt, f' TOC \\h \\z \\c "{rotulo}" ')

# o \t "Heading 1,1,..." não casa com os nomes localizados ("Título 1") no Word em português
for it in P[50]._p.getnext().iter(qn("w:instrText")):
    if it.text and it.text.strip().startswith("TOC"):
        it.text = ' TOC \\o "1-4" \\h \\z \\u '
for nivel in range(1, 7):
    st_ppr = d.styles[f"Heading {nivel}"].element.get_or_add_pPr()
    if st_ppr.find(qn("w:outlineLvl")) is None:
        st_ppr.append(el("w:outlineLvl", **{"w:val": nivel - 1}))


# ================================================================ RESUMO EXECUTIVO

c = apos(P[55])
c.subtitulo("Visão do usuário")
c.texto(
    f"O **{TITULO}** é um equipamento instalado junto ao quadro de energia que acompanha, o tempo todo, "
    "como a energia elétrica está sendo aproveitada pelas máquinas. Motores, ventiladores, bombas e reatores de "
    "iluminação consomem, além da energia que realmente produz trabalho, uma parcela que apenas “vai e volta” "
    "na instalação: ela não gira o motor nem acende a lâmpada, mas aquece os cabos, ocupa a capacidade da rede e é "
    "cobrada pela concessionária quando ultrapassa um limite. O número que indica essa qualidade de uso é o "
    "**fator de potência**: quanto mais perto de 1, melhor. A ANEEL exige, no mínimo, 0,92.",
    "O CAFP mostra em uma pequena tela a tensão da rede, a corrente consumida, o fator de potência e quanta "
    "compensação está ligada. Quando o fator cai abaixo de 0,92, ele liga sozinho, em degraus, um conjunto de "
    "capacitores (componentes que devolvem localmente aquela energia que “vai e volta”) até levar o valor para "
    "perto de 0,95. Quando a máquina é desligada, ele retira a compensação para não exagerar na correção. O usuário "
    "também pode acompanhar tudo pelo celular, por um aplicativo que se conecta à rede Wi-Fi do próprio "
    "equipamento, e, se quiser, assumir o comando manual dos capacitores.",
)
c.subtitulo("Visão do desenvolvedor")
c.texto(
    "Tecnicamente, o CAFP é um sistema embarcado de medição e controle em malha fechada construído com o "
    "microcontrolador **ATmega328P (Arduino Uno R3)**. As **entradas** são dois sensores analógicos: o "
    "**ZMPT101B** (tensão da rede, entrada A0) e o **ACS712-20A** (corrente da carga, entrada A1). Os dois sinais "
    "são amostrados a 2 kHz (uma amostra a cada 500 µs) durante 667 amostras, cerca de 20 ciclos de 60 Hz. Com "
    "essas amostras o firmware calcula a tensão e a corrente eficazes (Vrms e Irms), a potência ativa P, a "
    "potência aparente S e o fator de potência FP = P/S. Ele também compensa por software a defasagem de cerca "
    "de 32° que o transformador do ZMPT101B introduz.",
    "As **saídas** são cinco relés (pinos D4 a D8, acionados em nível baixo) que ligam capacitores de 1, 2, 4, 8 "
    "e 15 µF em paralelo com a carga. Por ser um banco binário, permitem 31 combinações, de 0 a 30 µF em passos "
    "de 1 µF. Há ainda um display LCD 16x2 com interface I2C. Um **ESP32** ligado ao Uno por UART (9600 bps) "
    "funciona como ponte Wi-Fi: cria a rede “ControladorFP-UFMT”, oferece uma API HTTP e atende um aplicativo "
    "Android feito em Flutter.",
)
c.subtitulo("Vantagens, custos e expansão")
c.texto("Em relação à correção manual (um operador liga e desliga capacitores) ou a um banco fixo sempre ligado, "
        "o CAFP apresenta as seguintes vantagens:")
c.itens(
    "acompanha a variação da carga ao longo do dia, evitando tanto a cobrança por baixo fator de potência quanto "
    "a sobrecompensação (fator capacitivo), que também é penalizada;",
    "dispensa operador e reage em poucos segundos, com intervalo mínimo de 3 s entre manobras para não desgastar "
    "relés e capacitores;",
    "o banco binário obtém 31 degraus com apenas 5 relés, enquanto um banco de estágios iguais com 5 relés teria "
    "só 5 degraus;",
    "funciona também como medidor de energia (V, I, P, S e FP) com visualização local e remota;",
    "usa componentes populares e de baixo custo, várias vezes mais baratos que um controlador de fator de "
    "potência comercial com transformadores de corrente.",
)
c.texto("A Tabela 1 apresenta uma estimativa de custo do protótipo, feita com preços médios de varejo online em "
        "dezembro de 2026. Os valores são aproximados e servem apenas para planejamento.")
c.tabela(
    ["Item", "Qtd", "Especificação", "Custo est. (R$)"],
    [
        ["Arduino Uno R3 + cabo USB", "1", "ATmega328P, 16 MHz", "60,00"],
        ["Sensor de tensão", "1", "ZMPT101B, 0–250 VAC", "20,00"],
        ["Sensor de corrente", "1", "ACS712-20A, efeito Hall", "20,00"],
        ["Módulo de relés", "1", "8 canais 5 V (5 usados)", "40,00"],
        ["Display", "1", "LCD 16x2 + módulo I2C", "30,00"],
        ["Capacitores de filme", "5", "1, 2, 4, 8 e 15 µF / 250–440 VAC", "80,00"],
        ["Fonte chaveada", "1", "5 V / 2 A", "25,00"],
        ["Módulo Wi-Fi", "1", "ESP32 DevKit (WROOM-32)", "45,00"],
        ["Disjuntor bipolar", "1", "10 A, curva C", "20,00"],
        ["Bornes, cabos, jumpers, resistores, base", "—", "diversos", "40,00"],
        ["**Total estimado**", "", "", "**380,00**"],
    ],
    [5.4, 1.2, 5.6, 2.8],
    legenda="Estimativa de custo dos componentes do protótipo CAFP",
)
c.texto(
    "Como expansões futuras, a equipe identificou: medir a potência reativa com sinal (distinguindo carga "
    "indutiva de capacitiva); substituir os sensores analógicos por um medidor dedicado (por exemplo, PZEM-004T); "
    "estender para sistemas trifásicos com contatores para capacitores maiores; registrar o histórico em nuvem; "
    "e projetar uma placa de circuito impresso com caixa adequada para instalação em quadro.",
    "**Resultados e limitações.** Após a calibração com uma lâmpada incandescente (carga resistiva, FP real = "
    "1,000), o protótipo passou a indicar FP entre 0,989 e 0,997, com tensão e corrente ajustadas aos valores do "
    "multímetro e do alicate amperímetro. A lógica de correção, simulada com um motor que entra em operação, eleva "
    "o FP de 0,814 para 0,949 com 22 µF. As principais desvantagens são: atende apenas cargas monofásicas de "
    "pequena potência (30 µF ≈ 182 VAr em 127 V); o firmware ainda não distingue carga indutiva de capacitiva; os "
    "relés eletromecânicos sofrem desgaste e transitórios ao ligar capacitores; os sensores analógicos são menos "
    "exatos que um medidor dedicado; e o ensaio com carga indutiva real ainda precisa ser concluído.",
)
marcar_remocao(P[53], P[54], P[55])


# ================================================================ PARTE TEÓRICA

c = apos(P[59])
c.texto(
    "Na pesquisa da equipe, não foi encontrada para sistemas embarcados uma ferramenta única equivalente ao "
    "CAD/BIM da construção civil, que simule o PSE completo e ainda estime custos até a certificação. O que existe "
    "são ferramentas que cobrem partes do ciclo:",
)
c.itens(
    "**Proteus VSM** e **SimulIDE**: simulam o microcontrolador executando o firmware compilado junto com o "
    "circuito eletrônico;",
    "**Tinkercad Circuits** e **Wokwi**: simulação online de Arduino e ESP32 com sensores, displays e relés;",
    "**LTspice** e **PSIM**: circuitos analógicos e de potência (filtros, fontes, capacitores e transitórios);",
    "**MATLAB/Simulink com Embedded Coder**: projeto baseado em modelos (model-based design), com geração "
    "automática de código e testes model/software/hardware-in-the-loop;",
    "**KiCad** e **Altium**: projeto de placa com lista de materiais, que permite estimar custo de fabricação.",
)
c.texto(
    "Custos de desenvolvimento, ensaios de conformidade e certificação continuam sendo planejados fora dessas "
    "ferramentas, com planilhas, normas técnicas e laboratórios acreditados. No CAFP, os sensores ZMPT101B e "
    "ACS712 não têm modelos fiéis nos simuladores: a defasagem do transformador e a saturação do amplificador "
    "operacional só apareceram no protótipo físico. Essas foram justamente as maiores fontes de erro do projeto, o "
    "que reforça a necessidade da prototipação por etapas.",
)

c = apos(P[61])
c.texto(
    "O ciclo de vida de um PSE descreve as fases pelas quais o produto passa desde a ideia até o descarte. A "
    "Figura 1 resume o ciclo adotado pela equipe, inspirado no modelo em V da engenharia de sistemas. Nesse "
    "modelo, cada fase de especificação tem uma fase de teste correspondente, e uma falha na verificação devolve o "
    "projeto para correção. As fases e os atores envolvidos são:",
)
c.itens(
    "**Concepção e levantamento de requisitos:** cliente/stakeholders, usuário final e analista de sistemas "
    "definem o problema (aqui, manter o FP ≥ 0,92 exigido pela ANEEL).",
    "**Especificação:** analista e projetista redigem requisitos funcionais e não-funcionais, casos de uso e "
    "critérios de aceitação.",
    "**Arquitetura de hardware e software:** projetista escolhe MCU, sensores, atuadores, alimentação e a "
    "estrutura do firmware.",
    "**Simulação e prototipação:** engenheiros e programadores montam e programam por partes, aumentando a "
    "complexidade aos poucos.",
    "**Integração, verificação e validação:** a equipe de testes verifica cada requisito em bancada; a "
    "validação é feita em conjunto pelo projetista e pelo usuário.",
    "**Certificação:** laboratórios acreditados e organismos certificadores avaliam a conformidade com normas "
    "como ABNT NBR 5410 (instalações de baixa tensão), IEC 61010-1 (segurança de equipamentos de medição e "
    "controle), IEC 61000 (compatibilidade eletromagnética) e IEC 60831 (capacitores de potência). Também entram "
    "a regulamentação do INMETRO, a homologação ANATEL do módulo Wi-Fi e a ART (Anotação de Responsabilidade "
    "Técnica) junto ao CREA, assinada pelo engenheiro responsável pelo projeto e pela instalação.",
    "**Produção:** fabricante e fornecedores (placa, caixa, montagem e testes de linha).",
    "**Operação e manutenção:** eletricista instalador, usuário e suporte técnico do projetista (recalibração, "
    "atualização de firmware, troca de capacitores).",
    "**Descarte:** destinação de placas e capacitores conforme a Política Nacional de Resíduos Sólidos "
    "(Lei 12.305/2010).",
)
c.texto("Neste trabalho acadêmico foram executadas as fases de concepção a validação. As fases de certificação, "
        "produção, operação e descarte foram apenas planejadas.")
c.figura(MIDIA / "ciclo_vida.png", "Ciclo de vida genérico proposto para um Projeto de Sistema Embarcado, "
                                    "aplicado ao CAFP")
marcar_remocao(P[61], P[62], P[63])


# ================================================================ PARTE 1 – REQUISITOS

substituir(P[65], "Acrônimo", ACRONIMO)
c = apos(P[66])
c.texto(
    "O levantamento (elicitação) de requisitos é a etapa em que se descobre o que o sistema deve fazer e sob "
    "quais restrições. Os atores envolvidos foram:",
)
c.itens(
    "**Stakeholders:** o professor da disciplina, como solicitante; o consumidor que paga a fatura de energia; e "
    "a concessionária e a ANEEL, que impõem o limite de FP pelo PRODIST, Módulo 8.",
    "**Usuário final:** o operador que observa o display ou o aplicativo e pode comandar o banco manualmente.",
    "**Projetista de sistema:** define a arquitetura e as restrições de hardware, ou seja, os requisitos "
    "não-funcionais.",
    "**Programador:** transforma os requisitos funcionais em firmware (Uno e ESP32) e no aplicativo.",
)
c.texto(
    "As técnicas usadas foram reuniões da equipe, análise de documentos (o TCC de Lordello (2018), um guia "
    "técnico de controlador de FP com Arduino e as normas da ANEEL) e prototipação incremental, na qual cada "
    "protótipo parcial gerou novos requisitos. Os casos de uso estão na Figura 2 e o fluxo de mensagens na "
    "Figura 3.",
)
marcar_remocao(P[66])

substituir(P[67], "Requisitos de Funcionais", "Requisitos Funcionais")
for par in (P[68], P[78]):
    substituir(par, "Acrônimo", ACRONIMO)
ident = {
    69: NOME, 70: "1.0", 71: "14/12/2026", 72: "Reinaldo Santana, Guilherme E. Ferraz, João Vitor Soares, "
                                              "Nicholas Amarante",
    73: "Prof. Dr. Jésus Franco Bueno (disciplina de Sistemas Embarcados – UFMT)",
    79: NOME, 80: "1.0", 81: "14/12/2026", 82: "Equipe CAFP (Reinaldo, Guilherme, João Vitor e Nicholas)",
}
for i, valor in ident.items():
    if not P[i].text.endswith(" "):
        P[i]._p.append(run(" "))
    P[i]._p.append(run(valor))
substituir(P[83], "exemplo - módulo de telemetria", "Placa controladora CAFP (protótipo de bancada)")
P[84]._p.append(run("ATmega328P – Arduino Uno R3 (medição, controle, LCD e relés)"))
P[85]._p.append(run("ESP32-WROOM-32 – DevKit (ponte Wi-Fi/HTTP para o aplicativo)"))

PRIO = {"E": "[X] Essencial  [ ] Importante  [ ] Desejável",
        "I": "[ ] Essencial  [X] Importante  [ ] Desejável",
        "D": "[ ] Essencial  [ ] Importante  [X] Desejável"}

RFS = [
    ["**RF01** – Medição das grandezas elétricas", "Medir tensão, corrente, potências e fator de potência", PRIO["E"],
     "Rede elétrica e carga (ator externo); usuário/operador",
     "O sistema deve amostrar a tensão (A0) e a corrente (A1) e calcular Vrms, Irms, P, S e FP a cada janela de "
     "667 amostras (≈ 333 ms).",
     "Sistema energizado; sensores ligados; constantes V_CAL, I_CAL e ATRASO_V gravadas no firmware.",
     "1. O firmware mede a tensão real de alimentação (Vcc) pela referência interna de 1,1 V.\n"
     "2. Amostra A0 e A1 a cada 500 µs (667 pares).\n"
     "3. Remove o nível médio (offset) e atrasa a tensão em ATRASO_V amostras.\n"
     "4. Calcula Vrms, Irms, P = média(v·i), S = Vrms·Irms e FP = P/S.",
     "Se S < 1 VA (sem carga), o FP é considerado 1,0. Valores de FP fora de [0; 1] são limitados.",
     "RN-01: FP = P/S. RN-02: o offset é a média da janela anterior.",
     "Com carga resistiva conhecida: erro de V e I ≤ 3 % em relação ao multímetro/alicate e FP ≥ 0,98."],
    ["**RF02** – Exibição local das medidas", "Exibir as grandezas no LCD e no monitor serial", PRIO["I"],
     "Usuário/operador; desenvolvedor",
     "O sistema deve mostrar V, I, FP e a capacitância ligada no LCD 16x2 e enviar V, I, P, S, FP e C pela "
     "serial (9600 bps).",
     "LCD I2C no endereço 0x27 ou 0x3F ligado em A4/A5.",
     "1. Ao fim de cada medição, a linha 1 do LCD mostra “V:127 I:1.65A”.\n"
     "2. A linha 2 mostra “FP:0.95 C:22uF”.\n"
     "3. A serial imprime “V=… I=… P=… S=… FP=… C=…uF”.",
     "LCD não encontrado: mensagem de diagnóstico na serial e o controle continua funcionando.",
     "—", "Display atualizado a cada ciclo de medição (≈ 0,4 s) e legível com backlight."],
    ["**RF03** – Correção automática do FP", "Corrigir automaticamente o fator de potência", PRIO["E"],
     "Temporizador de manobra (3 s); rede elétrica e carga",
     "Quando FP < 0,92, o sistema deve calcular a potência reativa a compensar (Qc) e a capacitância "
     "necessária, e ligar a combinação binária de capacitores mais próxima. Se FP > 0,98 com banco ligado, deve "
     "retirar 1 µF.",
     "Modo automático; P > 5 W; Vrms > 50 V; pelo menos 3 s desde a última manobra.",
     "1. Medir o FP (RF01).\n"
     "2. Qc = P·[tan(acos FP) − tan(acos 0,95)].\n"
     "3. C = Qc/(2π·60·V²), somada à capacitância já ligada.\n"
     "4. Selecionar os relés de forma gulosa: 15 → 8 → 4 → 2 → 1 µF.\n"
     "5. Acionar D4–D8 em nível baixo e reiniciar o temporizador.",
     "C necessária > 30 µF: o banco satura em 30 µF. FP entre 0,95 e 0,98: o banco é mantido.",
     "RN-03: FP mínimo de 0,92 (ANEEL/PRODIST Módulo 8). RN-04: alvo de 0,95. RN-05: intervalo mínimo de 3 s "
     "entre manobras.",
     "Com carga indutiva e FP inicial < 0,92, o FP deve ficar ≥ 0,92 após a estabilização, sem chaveamento "
     "contínuo dos relés."],
    ["**RF04** – Monitoramento remoto", "Monitorar o sistema pelo aplicativo", PRIO["I"], "Usuário/operador",
     "O ESP32 deve receber os quadros do Uno e disponibilizar as medidas em GET /api/status. O aplicativo deve "
     "exibi-las na aba Monitor.",
     "ESP32 alimentado e ligado ao Uno pela UART; celular conectado à rede “ControladorFP-UFMT”.",
     "1. O Uno envia “$V,I,P,S,FP,C,AUTO,V_CAL,I_CAL,FASE_CAL”.\n"
     "2. O ESP32 interpreta e guarda os valores.\n"
     "3. O app consulta 192.168.4.1/api/status a cada 1 s.\n"
     "4. O app exibe V, I, P, S, FP, C e o modo.",
     "Sem quadro do Uno por mais de 5 s: o ESP32 marca os dados como desatualizados e o app indica falha de "
     "comunicação.",
     "—", "Valores no app iguais aos do LCD, com atraso ≤ 2 s."],
    ["**RF05** – Comando manual do banco", "Comandar manualmente o banco de capacitores", PRIO["D"],
     "Usuário/operador",
     "Pelo aplicativo, o usuário deve poder alternar entre modo automático e manual e, no modo manual, escolher "
     "a capacitância de 0 a 30 µF.",
     "RF04 operando.",
     "1. Na aba Controle, o usuário seleciona “Manual”: POST /api/mode envia MODE:MAN ao Uno.\n"
     "2. Escolhe C (0–30 µF): POST /api/cap envia CAP:n.\n"
     "3. O Uno aciona a combinação binária correspondente.",
     "Valor fora da faixa: limitado a 0–30 µF. “Automático” devolve o controle ao RF03 (MODE:AUTO).",
     "RN-05 também vale no modo manual (proteção dos relés).",
     "Combinação de relés acionada coerente com o valor pedido e indicada no LCD."],
    ["**RF06** – Calibração dos sensores", "Calibrar os sensores de tensão, corrente e fase", PRIO["E"],
     "Técnico de calibração",
     "O sistema deve permitir ajustar V_CAL, I_CAL e ATRASO_V comparando as leituras com instrumentos de "
     "referência e uma carga resistiva.",
     "Sketch CalibracaoSensores gravado; multímetro, alicate amperímetro e lâmpada incandescente disponíveis.",
     "1. Ajustar o trimpot do ZMPT até A0 variar em ≈ 280–740 (sem corte).\n"
     "2. Enviar “v<valor>” até V igualar o multímetro.\n"
     "3. Enviar “i<valor>” até I igualar o alicate.\n"
     "4. Enviar “a<valor>” até o FP da lâmpada ficar próximo de 1.\n"
     "5. Copiar as constantes para o ControladorFP.",
     "A0 ≥ 760 ou ≤ 20: o sketch avisa “A0 CORTANDO” e pede para reduzir o ganho. No fork, o app envia "
     "CAL:v,i,f e grava em EEPROM.",
     "—", "Com a lâmpada: V e I com erro ≤ 3 % e FP ≥ 0,98."],
]
RNFS = [
    ["**RNF01** – Tempo real da medição", "Tempo Real", "Amostragem determinística", "Crítico",
     "As amostras devem ter período fixo, controlado por micros(), para que o atraso ATRASO_V corresponda sempre "
     "ao mesmo ângulo de fase.",
     "Período de 500 µs ± 8 µs; janela de 667 amostras (333 ms ± 1 ms).",
     "Uno a 16 MHz alimentado por USB ou 5 V; rede de 60 Hz.",
     "Medir o tempo da janela com millis() e a forma de onda com osciloscópio em um pino de teste.",
     "RF01, RF03"],
    ["**RNF02** – Recursos do microcontrolador", "Hardware & Memória", "Uso de Flash e SRAM", "Alto",
     "O firmware de controle deve caber no ATmega328P com folga para a ponte serial e futuras funções.",
     "Flash ≤ 60 % (medido: 12 716 B de 32 256 B = 39 %); SRAM ≤ 50 % (medido: 659 B de 2048 B = 32 %).",
     "Arduino IDE 2.x / avr-gcc, biblioteca hd44780.",
     "Relatório de compilação da Arduino IDE.", "RF01–RF03"],
    ["**RNF03** – Exatidão da medição", "Precisão", "Erro máximo de V, I e FP", "Alto",
     "As medidas devem ter erro limitado após a calibração.",
     "V e I: ± 3 %; FP: ± 0,01 com carga resistiva (medido: 0,989–0,997).",
     "Tensão de 110–135 V, corrente de 0,2–20 A, temperatura de 15–40 °C.",
     "Comparação com multímetro True RMS e alicate amperímetro (carga resistiva).", "RF01, RF06"],
    ["**RNF04** – Segurança elétrica", "Segurança", "Isolação e proteção da rede", "Crítico (Segurança)",
     "Partes em 127/220 V isoladas da baixa tensão; proteção por disjuntor; capacitores com tensão nominal "
     "adequada; relés desligados ao energizar.",
     "Capacitores ≥ 250 VAC; disjuntor bipolar de 10 A; relés em HIGH (desligados) no setup(); descarga dos "
     "capacitores antes de manuseio.",
     "Montagem em bancada com o disjuntor desligado; supervisão durante os ensaios.",
     "Inspeção visual, checklist de segurança (docs/TESTES.md) e teste de continuidade.", "RF03, RF05"],
    ["**RNF05** – Confiabilidade do chaveamento", "Confiabilidade", "Proteção contra oscilação e sobrecompensação",
     "Alto",
     "O controle não deve chavear continuamente os relés nem deixar a instalação capacitiva.",
     "Intervalo ≥ 3 s entre manobras; FP > 0,98 retira 1 µF; máximo de 30 µF.",
     "Carga variável (liga/desliga do motor).", "Ensaio com variação de carga e registro serial.",
     "RF03"],
    ["**RNF06** – Comunicação com a ponte Wi-Fi", "Comunicação", "UART Uno–ESP32 e rede local", "Médio",
     "A comunicação deve respeitar os níveis lógicos do ESP32 e detectar perda de enlace.",
     "UART a 9600 bps; divisor 1 kΩ/2 kΩ (5 V → 3,3 V); timeout de 5 s; SoftAP WPA2 com IP 192.168.4.1.",
     "Distância do celular ≤ 10 m em ambiente interno.",
     "Monitor serial do ESP32, multímetro no divisor e teste no app.", "RF04, RF05"],
]

c = apos(P[74])
modelo_rf = T[0]._tbl
for k, linha in enumerate(RFS):
    if k:
        c.paragrafo("", pp=ppr(antes=0, depois=0))
    c._por(ficha(modelo_rf, linha))
modelo_rf.getparent().remove(modelo_rf)

c = apos(P[77])
c.texto(
    "Os requisitos não-funcionais do CAFP vêm das condições de uso: o equipamento fica ligado diretamente à "
    "rede de 127/220 V, mede sinais de 60 Hz em tempo real com um microcontrolador de 8 bits e 2 KB de RAM, e "
    "comanda capacitores que armazenam energia. Por isso, as restrições mais críticas são de tempo real e de "
    "segurança elétrica.",
)
marcar_remocao(P[77])
c = apos(P[86])
modelo_rnf = T[1]._tbl
for k, linha in enumerate(RNFS):
    if k:
        c.paragrafo("", pp=ppr(antes=0, depois=0))
    c._por(ficha(modelo_rnf, linha))
modelo_rnf.getparent().remove(modelo_rnf)

c = apos(P[88])
c.texto(
    "A Figura 2 mostra os casos de uso. O usuário/operador interage com a exibição local, o monitoramento pelo "
    "aplicativo, o comando manual e o modo de simulação do app. O técnico de calibração usa a calibração. A rede "
    "elétrica com a carga e o temporizador de 3 s são atores externos que disparam a medição e a correção "
    "automática. Exibir e corrigir incluem (“include”) a medição.",
)
c.figura(MIDIA / "casos_uso.png", "Diagrama de casos de uso do CAFP")
c = apos(P[90])
c.texto(
    "A Figura 3 apresenta a sequência de mensagens de um ciclo típico: medição, envio do quadro ao ESP32, consulta "
    "do aplicativo, decisão de correção e acionamento dos relés. A parte inferior mostra um comando manual vindo "
    "do aplicativo.",
)
c.figura(MIDIA / "sequencia.png", "Diagrama de sequência: medição, monitoramento remoto e correção")


# ================================================================ PARTE 2 – CONCEITOS

substituir(P[94], "Acrônimo", ACRONIMO)
substituir(P[95], "componentes da Figura 2", "componentes da Figura 4")
limpar_runs(P[97]._p)
c = apos(P[96])
marcar_remocao(P[97])
c.legenda("Figura", "Componentes essenciais de um Projeto de Sistemas Embarcados")
c.ref.getchildren()[0].find(qn("w:spacing")).set(qn("w:after"), "0")
c = apos(P[98])
c.texto(
    "No CAFP esses componentes foram escolhidos como mostra a Figura 5: interface de usuário (LCD, serial e "
    "aplicativo), microcontrolador ATmega328P, entradas analógicas (sensores de tensão e corrente), saídas "
    "digitais (relés), comunicação serial (ESP32) e alimentação. A Figura 6 e a Tabela 2 detalham a ligação de "
    "cada pino.",
)
c.figura(MIDIA / "diag_arquitetura.png", "Arquitetura do CAFP")
c.figura(MIDIA / "diag_pinagem.png", "Mapa de ligações do Arduino Uno")
c.tabela(
    ["Pino", "Direção", "Função", "Ligado a"],
    [
        ["A0", "Entrada analógica", "Tensão da rede", "ZMPT101B – OUT"],
        ["A1", "Entrada analógica", "Corrente da carga", "ACS712-20A – OUT"],
        ["A4 / A5", "I2C (SDA/SCL)", "Display", "LCD 16x2 – módulo PCF8574"],
        ["D2", "Entrada digital (RX)", "Comandos do ESP32", "ESP32 GPIO17 (TX2), 3,3 V"],
        ["D3", "Saída digital (TX)", "Quadros para o ESP32", "Divisor 1 kΩ/2 kΩ → ESP32 GPIO16 (RX2)"],
        ["D4–D8", "Saídas digitais", "Estágios 1, 2, 4, 8 e 15 µF", "IN1–IN5 do módulo de relés (ativo em LOW)"],
        ["5V / GND", "Alimentação", "Sensores e LCD", "GND comum com fonte externa e ESP32"],
    ],
    [2.0, 3.4, 4.0, 5.6],
    legenda="Mapa de pinos do Arduino Uno no CAFP",
)

c = apos(P[101])
c.texto("O CAFP oferece três interfaces, para públicos diferentes:")
c.itens(
    "**Display LCD 16x2 I2C:** interface local e permanente para o operador, mostrando V, I, FP e a capacitância "
    "ligada. Usa a biblioteca hd44780, que detecta sozinha o endereço I2C (0x27 ou 0x3F).",
    "**Monitor serial (9600 bps):** interface do desenvolvedor e do técnico. Mostra todas as grandezas e as "
    "manobras (“Ajuste Qc=… VAr → C=…uF”) e, no sketch de calibração, recebe os comandos v, i e a.",
    "**Aplicativo Flutter (Android):** conecta-se à rede Wi-Fi do ESP32 e tem três abas: **Monitor** "
    "(grandezas em tempo real), **Controle** (modo automático/manual e escolha da capacitância) e **Ajustes** "
    "(constantes de calibração). Tem também um modo de simulação para demonstrar o app sem o hardware. O APK é "
    "gerado automaticamente por GitHub Actions.",
)

c = apos(P[103])
c.texto(
    "O microcontrolador principal é o **ATmega328P** (AVR de 8 bits, arquitetura Harvard, 16 MHz), na placa "
    "Arduino Uno R3. Ele foi escolhido por ter ADC de 10 bits com 6 canais, memória suficiente para o "
    "processamento em ponto flutuante, ampla documentação e bibliotecas, baixo custo e alimentação de 5 V "
    "compatível com os módulos de sensores e relés. A Tabela 3 compara a memória interna da família ATmega e a do "
    "ESP32, usado como microcontrolador secundário (ponte Wi-Fi). A Tabela 4 mostra o uso de memória dos "
    "firmwares.",
)
marcar_remocao(P[104])
substituir(P[105], "Tabela 1 - Tamanho da Memória interna", "")
limpar_runs(P[105]._p)
marcar_remocao(P[105])
cm = apos(P[105])
cm.legenda("Tabela", "Tamanho da memória interna dos MCUs considerados", acima=True)

mem = Table(T[2]._tbl, d._body)
for j, txt in enumerate(["MCU", "Flash (programa)", "EEPROM", "SRAM", "Tamanho da instrução"]):
    preencher_celula(mem.rows[0].cells[j], f"**{txt}**")
preencher_celula(mem.rows[4].cells[0], "**ATmega328P (escolhido)**")
nova = deepcopy(mem.rows[4]._tr)
mem._tbl.append(nova)
for j, txt in enumerate(["ESP32-WROOM-32 (secundário)", "4 MBytes (externa)", "— (NVS na flash)",
                         "520 KBytes", "16/24 bits (Xtensa LX6)"]):
    preencher_celula(mem.rows[5].cells[j], txt)
c = Cursor(T[2]._tbl)
c.paragrafo("(Fonte: datasheets Microchip ATmega48A/88A/168A/328P e Espressif ESP32.)",
            pp=ppr(antes=0, depois=120, jc="center", primeira=0), tam=18)
c.tabela(
    ["Sketch", "Flash usada", "SRAM (variáveis globais)", "Observação"],
    [
        ["ControladorFP", "12 716 B (39 %)", "659 B (32 %)", "Medição + controle + LCD"],
        ["CalibracaoSensores", "≈ 9,5 KB (29 %)", "≈ 260 B (13 %)", "Ajuste ao vivo pela serial"],
    ],
    [3.6, 3.2, 3.8, 4.4],
    legenda="Uso de memória dos firmwares no ATmega328P (32 256 B de Flash, 2048 B de SRAM)",
)
c.texto("Cerca de 64 B da pilha são usados pelo buffer circular de 16 amostras de tensão (float), alocado "
        "localmente em medir(). Por isso a SRAM livre durante a execução fica acima de 1,2 KB.")

c = apos(P[109])
c.texto(
    "São usadas duas entradas analógicas. Os módulos entregam ao ADC um sinal senoidal de 60 Hz deslocado para "
    "≈ 2,5 V (metade da alimentação), já que o ADC só mede tensões positivas:",
)
c.itens(
    "**A0 – ZMPT101B:** após o ajuste do trimpot, a leitura varia entre ≈ 280 e 740 contagens para 128,7 V. O "
    "amplificador interno satura em ≈ 783 contagens, o que impõe esse limite superior.",
    "**A1 – ACS712-20A:** sensibilidade de 100 mV/A em torno de 2,5 V; com a lâmpada de teste (1,65 A) a "
    "excursão é de ≈ ± 47 contagens.",
)
c = apos(P[111])
c.texto(
    "O ADC do ATmega328P é de aproximações sucessivas (SAR), com 10 bits (0–1023), multiplexado em 6 canais e "
    "referenciado em AVcc. Com o prescaler padrão do Arduino (128), cada conversão leva ≈ 104 µs. Por isso o par "
    "A0+A1 (≈ 208 µs) cabe no período de amostragem de 500 µs. Como AVcc varia com a fonte USB, o firmware mede a "
    "tensão real de alimentação comparando a referência interna (bandgap) de 1,1 V e corrige a escala: "
    "Vcc = 1 126 400 / leitura (mV).",
    "Com 2 kHz de amostragem há ≈ 33 amostras por ciclo de 60 Hz, bem acima do limite de Nyquist, o que permite "
    "calcular valores eficazes e potência com harmônicas até a 15ª. O ATmega328P **não possui DAC**, e o projeto "
    "não precisa de saída analógica.",
)
c = apos(P[114])
c.texto(
    "A única entrada digital usada é o pino **D2**, receptor (RX) da SoftwareSerial que recebe comandos do ESP32 "
    "(MODE:AUTO, MODE:MAN, CAP:n, CAL:v,i,f). Como o ESP32 trabalha com 3,3 V e o Uno reconhece nível alto acima "
    "de 3 V, a ligação é direta. No sentido contrário, é preciso um divisor resistivo (Figura 7).",
)
c.figura(MIDIA / "diag_divisor.png", "Adaptação de nível lógico da UART entre Arduino Uno (5 V) e ESP32 (3,3 V)")
c = apos(P[118])
c.texto(
    "Os pinos **D4 a D8** comandam as entradas IN1–IN5 do módulo de relés. O módulo tem optoacopladores e é "
    "**ativo em nível baixo**: LOW liga o relé e HIGH desliga. No setup(), todas as saídas são colocadas em HIGH "
    "antes de qualquer outra ação, garantindo que nenhum capacitor seja ligado durante a inicialização. O pino "
    "**D3** é a saída TX da comunicação serial com o ESP32.",
)
c = apos(P[120])
c.texto(
    "O CAFP **não usa PWM**. Os atuadores são relés eletromecânicos, que só têm dois estados (ligado ou "
    "desligado) e não podem ser modulados em alta frequência. Capacitores ligados à rede também não podem ser "
    "chaveados rapidamente, pois cada ligação provoca uma corrente de partida (inrush). Uma possível aplicação "
    "futura seria controlar o brilho do backlight do LCD.",
)

c = apos(P[123])
c.texto(
    "Um sensor converte uma grandeza física em um sinal elétrico que o microcontrolador consegue ler. No CAFP, "
    "os sensores precisam reduzir tensões e correntes da rede (até 250 V e 20 A) a sinais de 0–5 V, com isolação "
    "galvânica, preservando a forma de onda e a relação de fase entre tensão e corrente. Isso é essencial, pois o "
    "FP depende justamente dessa defasagem.",
)
c.itens(
    "**ZMPT101B (tensão):** transformador de tensão de precisão (relação 2 mA:2 mA) seguido de amplificador "
    "operacional com ganho ajustável por trimpot. O transformador adianta a tensão medida em ≈ 32° (≈ 1,47 ms), e "
    "esse erro de fase é compensado no firmware pelo atraso ATRASO_V = 2,94 amostras.",
    "**ACS712-20A (corrente):** sensor de efeito Hall ligado em série com a carga, com isolação de 2,1 kV RMS, "
    "saída de 2,5 V + 100 mV/A e resistência do caminho de corrente de 1,2 mΩ.",
)
c.texto(
    "**Necessidade de calibração e aferição.** As constantes de escala dependem do ganho do trimpot, das "
    "tolerâncias dos componentes e da tensão de alimentação. A defasagem do ZMPT varia de módulo para módulo. Por "
    "isso cada protótipo deve ser calibrado contra instrumentos de referência (multímetro e alicate True RMS) com "
    "uma carga de FP conhecido, e aferido periodicamente. O procedimento está na seção de calibração. A Figura 8 "
    "mostra os módulos e a Figura 9 a forma de ligação ao circuito de potência.",
)
with Image.open(FOTOS / "ilustr_componentes.jpg") as im:
    im.crop((250, 80, 440, 270)).resize((570, 570), Image.LANCZOS).save(MIDIA / "sensores_modulos.jpg", quality=92)
c.figura(MIDIA / "sensores_modulos.jpg", "Módulos dos sensores: ZMPT101B (tensão, azul) e ACS712 (corrente, "
                                         "vermelho)", largura_cm=7.5,
         fonte="(Imagem ilustrativa gerada por IA para a apresentação.)")
c.figura(MIDIA / "diag_potencia.png", "Ligação dos sensores ao circuito: ZMPT101B em paralelo e ACS712 em série "
                                      "com a carga")
marcar_remocao(P[123], P[124], P[125], P[127], P[128])

c = apos(P[131])
c.texto(
    "O atuador é o conjunto **módulo de relés + banco de capacitores**. Cada relé (contato COM–NO, 10 A/250 VAC) "
    "liga um capacitor de filme de polipropileno entre fase e neutro, em paralelo com a carga. A potência reativa "
    "de cada capacitor é Qc = 2π·f·C·V², ou seja, ≈ 6,08 VAr por µF em 127 V. Os valores binários (Tabela 5) "
    "permitem qualquer valor inteiro de 0 a 30 µF. A escolha é feita de forma gulosa, do maior para o menor "
    "estágio.",
)
c.tabela(
    ["Estágio", "Pino / relé", "C (µF)", "Q em 127 V (VAr)", "Q em 220 V (VAr)"],
    [
        ["1", "D4 / K1", "1", "6,1", "18,2"],
        ["2", "D5 / K2", "2", "12,2", "36,5"],
        ["3", "D6 / K3", "4", "24,3", "73,0"],
        ["4", "D7 / K4", "8", "48,6", "146,0"],
        ["5", "D8 / K5", "15", "91,2", "273,7"],
        ["**Total**", "", "**30**", "**182,4**", "**547,4**"],
    ],
    [2.2, 3.0, 2.2, 3.6, 3.6],
    legenda="Estágios do banco binário de capacitores",
)
c.texto("Exemplo: para 22 µF são ligados 15 + 4 + 2 + 1 µF (K5, K3, K2 e K1). Os capacitores devem ter tensão "
        "nominal ≥ 250 VAC (preferencialmente 440 VAC) e ser descarregados antes de qualquer manuseio.")

c = apos(P[133])
c.texto(
    "O sistema tem dois domínios de alimentação. O **circuito de potência** (127 V) passa pelo disjuntor "
    "bipolar e alimenta a carga e o banco. O **circuito de controle** (5 V) é alimentado assim: o Arduino Uno "
    "pela USB (durante o desenvolvimento) ou pelo pino 5 V; os sensores e o LCD pelo 5 V do Uno (≈ 40 mA); e o "
    "módulo de relés (≈ 70 mA por bobina, até 350 mA com 5 relés) e o ESP32 (picos de ≈ 240 mA no Wi-Fi) por uma "
    "**fonte chaveada externa de 5 V/2 A**, com o jumper JD-VCC separando a alimentação das bobinas. Todos os GND "
    "de controle são interligados.",
    "O consumo total do controle fica abaixo de 1 A, ou seja, menos de 5 W. **Não é necessária refrigeração "
    "ativa**: os componentes dissipam pouca potência e os capacitores de filme têm perdas desprezíveis. "
    "Recomenda-se uma caixa ventilada, longe de fontes de calor, respeitando a faixa de temperatura dos "
    "capacitores (−25 a +70 °C) e do ACS712 (−40 a +85 °C).",
)


# ================================================================ PROTOTIPAÇÃO

c = apos(P[139])
c.texto("A montagem seguiu o desenvolvimento por partes descrito acima, sempre com o disjuntor desligado durante as "
        "alterações:")
c.itens(
    "**Etapa 1 – circuito de 5 V:** Uno, LCD (teste com o sketch TesteLCD), ACS712 sem carga "
    "(DiagnosticoACS712) e módulo de relés acionado sem capacitores.",
    "**Etapa 2 – sensores na rede:** ZMPT101B em paralelo com a rede e ACS712 em série com uma lâmpada "
    "incandescente; calibração de tensão, corrente e fase.",
    "**Etapa 3 – banco de capacitores:** relés COM→NO ligando os capacitores entre fase e neutro, a jusante dos "
    "sensores. Assim o controlador enxerga o FP já corrigido e o sistema opera em malha fechada.",
    "**Etapa 4 – ponte Wi-Fi:** ESP32 ligado pela UART com divisor de nível e alimentado pela fonte de 5 V/2 A.",
)
c.figura(FOTOS / "ilustr_bancada.jpg", "Representação da bancada de testes do protótipo",
         fonte="(Imagem ilustrativa gerada por IA – substituir pela fotografia do protótipo montado.)")
marcar_remocao(P[140], P[141])

c = apos(P[144])
c.texto(
    f"O código está no repositório {REPO} (firmware do Uno, sketches de teste e documentação). O fork {FORK} "
    "acrescenta o firmware do ESP32, o aplicativo Flutter e a integração contínua. O firmware principal "
    "(ControladorFP.ino) tem quatro blocos: medir(), que faz a amostragem e o cálculo das grandezas (Figura 11); "
    "acionarBanco(), que faz a seleção binária gulosa; atualizarLCD(); e loop(), com a lógica de controle "
    "(Figura 12). A EmonLib foi testada e descartada, porque seu ajuste de fase (PHASECAL) não consegue "
    "compensar o adiantamento de ≈ 32° do ZMPT: valores negativos produziam P/S > 1. Ela foi substituída pela "
    "amostragem com atraso fracionário mostrada abaixo.",
)
c.figura(MIDIA / "diag_medicao.png", "Cadeia de medição implementada em medir()")
c.figura(MIDIA / "diag_fluxograma.png", "Fluxograma do firmware ControladorFP")
c.paragrafo("Trecho principal do código-fonte (ControladorFP.ino):", pp=ppr(antes=120, depois=60, manter_prox=True))
marcar_remocao(P[144])

CODIGO = """// Medição: 667 amostras a cada 500 us (~20 ciclos de 60 Hz)
void medir() {
  long vcc = lerVccMilivolts();            // Vcc real pelo bandgap 1,1 V
  int k = (int)ATRASO_V;  float f = ATRASO_V - k;
  float bufV[TAM_BUFFER_V];  int idx = 0;
  double somaV2 = 0, somaI2 = 0, somaP = 0;
  unsigned long proxima = micros();
  for (int n = 0; n < AMOSTRAS_POR_JANELA + TAM_BUFFER_V; n++) {
    while ((long)(micros() - proxima) < 0) {}
    proxima += PERIODO_AMOSTRA_US;
    int brutoV = analogRead(PINO_TENSAO), brutoI = analogRead(PINO_CORRENTE);
    float v = brutoV - offsetV, i = brutoI - offsetI;
    bufV[idx] = v;
    if (n >= TAM_BUFFER_V) {               // tensão atrasada (interpolação)
      float vk  = bufV[(idx - k) & (TAM_BUFFER_V - 1)];
      float vk1 = bufV[(idx - k - 1) & (TAM_BUFFER_V - 1)];
      somaV2 += v * v;  somaI2 += i * i;  somaP += (vk + f * (vk1 - vk)) * i;
      /* ... soma dos brutos para o offset da próxima janela ... */
    }
    idx = (idx + 1) & (TAM_BUFFER_V - 1);
  }
  float vRatio = V_CAL * ((vcc / 1000.0) / 1024.0);
  float iRatio = I_CAL * ((vcc / 1000.0) / 1024.0);
  Vrms = vRatio * sqrt(somaV2 / validas);   Irms = iRatio * sqrt(somaI2 / validas);
  potAtiva = vRatio * iRatio * somaP / validas;
  potAparente = Vrms * Irms;  fatorPot = potAtiva / potAparente;
}

// Controle (no loop, no máximo uma manobra a cada 3 s)
if (fp > FP_MAX_CAP && capAtual_uF > 0) {          // > 0,98: sobrecompensado
  acionarBanco(capAtual_uF - 1);
} else if (fp < FP_MINIMO && p > 5.0 && vrms > 50.0) {   // < 0,92
  float qc = p * (tan(acos(fp)) - tan(acos(FP_ALVO)));    // alvo 0,95
  float creq_uF = qc / (2.0 * PI * FREQ_REDE * vrms * vrms) * 1e6;
  acionarBanco((int)(capAtual_uF + creq_uF + 0.5));       // guloso 15-8-4-2-1
}"""

cel = Table(T[3]._tbl, d._body).rows[0].cells[0]
for extra in cel.paragraphs[1:]:
    extra._p.getparent().remove(extra._p)
p0 = cel.paragraphs[0]._p
for k, linha in enumerate(CODIGO.split("\n")):
    if k == 0:
        p = p0
        limpar_runs(p)
        if p.find(qn("w:pPr")) is not None:
            p.remove(p.find(qn("w:pPr")))
    else:
        p = el("w:p")
        cel._tc.append(p)
    p.insert(0, ppr(antes=0, depois=0, primeira=0, jc="left", linha=240))
    p.append(run(linha if linha else " ", fonte="Consolas", tam=15))
c = Cursor(T[3]._tbl)
c.paragrafo(f"Código completo: {REPO}/blob/master/firmware/ControladorFP/ControladorFP.ino",
            pp=ppr(antes=60, depois=120, jc="center", primeira=0), tam=18)


# ================================================================ TESTES

c = apos(P[146])
c.texto("Os testes foram definidos a partir dos critérios de aceitação dos requisitos, como mostra a Tabela 6. "
        "Os roteiros completos estão em docs/CALIBRACAO.md e docs/TESTES.md no repositório.")
c.tabela(
    ["ID", "Teste", "Método", "Critério", "Req."],
    [
        ["T01", "Display e barramento I2C", "Sketch TesteLCD", "Texto legível nas 2 linhas", "RF02"],
        ["T02", "Offset e ruído do ACS712", "Sketch DiagnosticoACS712 sem carga", "≈ 512 ± 3 contagens", "RF01"],
        ["T03", "Corrente isolada", "Sketch SomenteCorrente com lâmpada", "I coerente com o alicate", "RF01"],
        ["T04", "Faixa do ADC (A0)", "CalibracaoSensores: mín./máx. de A0", "≈ 280–740, sem corte", "RNF03"],
        ["T05", "Calibração V, I e fase", "Lâmpada + multímetro + alicate", "Erro ≤ 3 %, FP ≥ 0,98", "RF06"],
        ["T06", "Lógica de correção", "Simulação do algoritmo (Python)", "FP final ≥ 0,92 sem oscilar", "RF03"],
        ["T07", "Correção com carga indutiva", "Motor/ventilador + log serial (TESTES.md)", "FP ≥ 0,92 em ≤ 10 s",
         "RF03"],
        ["T08", "Ponte Wi-Fi e app", "App em modo real e simulação", "Valores iguais ao LCD", "RF04/05"],
    ],
    [1.2, 3.6, 4.4, 4.0, 1.6],
    legenda="Plano de testes de verificação e validação",
    tam=17,
)

c = apos(P[148])
c.texto(
    "A verificação foi feita pela equipe em bancada, componente por componente, com sketches dedicados. Os "
    "principais defeitos encontrados e corrigidos foram:",
)
c.itens(
    "**Entrada A1 flutuando:** sem o ACS712 bem conectado, A1 lia valores aleatórios (Figura 13). O mau contato "
    "do jumper foi corrigido e o sketch DiagnosticoACS712 passou a validar o offset antes de cada ensaio.",
    "**LCD sem imagem:** a biblioteca LiquidCrystal_I2C exigia o endereço fixo. Foi trocada pela hd44780, que "
    "detecta o endereço e o mapeamento do PCF8574 automaticamente.",
    "**Acesso a membro privado da EmonLib:** o firmware tentava ler a potência aparente interna da biblioteca e "
    "não compilava. Esse foi mais um motivo para implementar a medição própria.",
    "**ZMPT sem sinal / disjuntor desligado:** leituras de 0 V ajudaram a validar o comportamento do firmware "
    "sem rede (FP forçado a 1 e nenhuma manobra).",
)
c.figura(FOTOS / "recorte_02_a1_flutuando.png", "Monitor serial durante a verificação: entrada A1 flutuando",
         largura_cm=13, fonte="(Fonte: captura de tela do monitor serial da Arduino IDE.)")

c = apos(P[150])
c.texto(
    "A calibração usou uma lâmpada incandescente como carga resistiva (FP real = 1), um multímetro (128,7 V) e "
    "um alicate amperímetro, com o sketch CalibracaoSensores, que aceita ajustes ao vivo pela serial. Foram "
    "três passos:",
)
c.itens(
    "**Passo 1 – faixa do ADC:** o trimpot do ZMPT101B foi girado até A0 variar entre ≈ 280 e 740. Com ganho "
    "maior, o sinal cortava em 783 contagens (saturação do amplificador) e o FP ficava preso em ≈ 0,98.",
    "**Passo 2 – escala:** V_CAL e I_CAL foram ajustados até as leituras igualarem os instrumentos. Após a redução "
    "do ganho, V_CAL foi recalculado: 101,17 × 128,7 / 81,0 = 160,75.",
    "**Passo 3 – fase:** ATRASO_V foi variado até o FP da lâmpada se aproximar de 1. Com a EmonLib, os valores de "
    "FASE_CAL positivos reduziam o FP e os negativos levavam a P/S > 1 (Figura 14). Isso motivou a medição com "
    "atraso fracionário.",
)
c.tabela(
    ["Constante", "Valor final", "Significado"],
    [
        ["V_CAL", "160,75", "Escala do ZMPT101B (V por unidade do ADC normalizada)"],
        ["I_CAL", "11,17", "Escala do ACS712-20A"],
        ["ATRASO_V", "2,94 amostras", "≈ 1,47 ms ≈ 32° de compensação de fase"],
        ["Faixa de A0", "≈ 280–740", "Sem saturação (corte em 783)"],
    ],
    [3.0, 3.2, 8.8],
    legenda="Constantes de calibração obtidas em 11/12/2026",
)
c.figura(MIDIA / "graf_fase_cal.png", "FP calculado em função do FASE_CAL da EmonLib com carga resistiva")
c.figura(MIDIA / "graf_evolucao.png", "Evolução do FP medido na lâmpada ao longo da calibração")
c.figura(FOTOS / "recorte_10_final.png", "Leituras após a calibração: FP entre 0,989 e 0,997 com a lâmpada",
         largura_cm=14, fonte="(Fonte: captura do monitor serial. Nesta captura V_CAL ainda era 101,17 – o valor "
                             "final 160,75 corrige a tensão para 128,7 V.)")

c = apos(P[152])
c.texto(
    "A validação verifica se o sistema atende ao usuário nas condições reais de uso. Foram feitas duas "
    "validações e uma ficou planejada:",
)
c.itens(
    "**Validação da lógica de correção por simulação (T06):** o algoritmo do firmware foi reproduzido em Python "
    "com uma carga de 200 W resistiva e um motor (350 W, 250 VAr) que liga em t = 7 s. O FP cai para 0,814 e, "
    "na manobra seguinte, o controlador liga 22 µF (15 + 4 + 2 + 1), elevando o FP para 0,949, sem novas "
    "manobras (Figura 17).",
    "**Validação da interface remota (T08):** o aplicativo foi avaliado no modo de simulação, que gera dados "
    "sintéticos, conferindo as abas Monitor, Controle e Ajustes e os comandos enviados.",
    "**Ensaio com carga indutiva real (T07) – pendente:** ligar um motor ou ventilador com o banco em 0, "
    "aguardar a correção automática e preencher a tabela de resultados de docs/TESTES.md (FP sem banco, C "
    "ligada, FP com banco, estágios ativos). O ensaio deve ser feito junto com o usuário.",
)
c.figura(MIDIA / "graf_simulacao.png", "Simulação da correção automática com entrada de motor em t = 7 s")

c = apos(P[154])
c.texto("A Tabela 8 resume os resultados em relação aos critérios de aceitação.")
c.tabela(
    ["Requisito", "Critério", "Resultado obtido", "Situação"],
    [
        ["RF01 / RNF03", "V, I ± 3 %; FP ≥ 0,98 (resistiva)", "V = 128,7 V calibrado; FP 0,989–0,997", "Atendido"],
        ["RF02", "LCD e serial atualizados", "≈ 2,5 atualizações/s", "Atendido"],
        ["RF03 / RNF05", "FP ≥ 0,92 sem oscilação", "Simulação: 0,814 → 0,949 com 22 µF", "Parcial (falta T07)"],
        ["RF04 / RF05", "App igual ao LCD", "Validado em modo simulação", "Parcial"],
        ["RF06", "Calibração com instrumentos", "3 passos concluídos", "Atendido"],
        ["RNF01", "Período de 500 µs", "Amostragem por micros()", "Atendido"],
        ["RNF02", "Flash ≤ 60 %, SRAM ≤ 50 %", "39 % e 32 %", "Atendido"],
    ],
    [3.0, 4.2, 5.2, 2.6],
    legenda="Resumo dos resultados frente aos critérios de aceitação",
)
c.texto(
    "A evolução da exatidão do FP com carga resistiva (0,805 → 0,880 → 0,981 → 0,993) mostra o efeito de cada "
    "correção: troca da EmonLib pela medição com atraso fracionário e eliminação da saturação do ZMPT101B.",
    "**Limitação identificada:** o FP calculado como P/S não tem sinal, então o firmware não distingue carga "
    "indutiva de capacitiva. Hoje a regra “FP > 0,98 → retirar 1 µF” evita a sobrecompensação, mas não detecta um "
    "FP baixo causado por excesso de capacitores. A correção proposta é calcular a potência reativa Q com sinal, "
    "multiplicando a corrente pela tensão atrasada de 90° (≈ 8,3 amostras no mesmo buffer circular), e usar o "
    "sinal de Q para decidir entre ligar ou desligar estágios.",
)
marcar_remocao(*[P[i] for i in (155, 156, 157)])


# ================================================================ CONCLUSÃO

# P[162] carrega o sectPr do corpo do relatório: esvaziar em vez de remover
limpar_runs(P[162]._p)
c = apos(P[161])
c.texto(
    "O projeto do CAFP mostrou, na prática, o ciclo completo de um sistema embarcado: requisitos, escolha de "
    "componentes, firmware de tempo real, integração com comunicação sem fio e, principalmente, verificação e "
    "calibração. O maior aprendizado veio dos problemas que não apareciam na teoria nem nos exemplos prontos. O "
    "transformador do ZMPT101B adianta a tensão em cerca de 32°. O amplificador do módulo satura e “achata” a "
    "senoide. E uma biblioteca popular (EmonLib) não conseguia compensar esse erro. Para resolver, a equipe "
    "precisou estudar amostragem de sinais, cálculo de valores eficazes, potência ativa e aparente e o "
    "funcionamento do ADC do ATmega328P (incluindo a medição de Vcc pelo bandgap), até chegar a uma medição "
    "própria com atraso fracionário que levou o erro do FP de 0,195 para menos de 0,01.",
    "Entre as dificuldades estiveram o trabalho seguro com tensão de rede e capacitores, o mau contato em "
    "jumpers e a compatibilidade entre bibliotecas de LCD. Foi necessário conhecimento adicional em eletrônica de "
    "potência (correção de fator de potência e normas da ANEEL), em comunicação serial com adaptação de níveis "
    "lógicos, em servidores HTTP no ESP32 e em desenvolvimento de aplicativos com Flutter e integração contínua no "
    "GitHub Actions. O desenvolvimento por partes, com um sketch de teste para cada componente, e o versionamento "
    "no Git foram decisivos para localizar falhas rapidamente. Como próximos passos, a equipe pretende concluir o "
    "ensaio com carga indutiva, implementar a medição de Q com sinal e migrar a montagem para uma placa de "
    "circuito impresso.",
)

# ================================================================ REFERÊNCIAS

REFS = [
    "AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA (ANEEL). **Procedimentos de Distribuição de Energia Elétrica no "
    "Sistema Elétrico Nacional – PRODIST: Módulo 8 – Qualidade do Fornecimento de Energia Elétrica.** Brasília: "
    "ANEEL, 2021.",
    "AGÊNCIA NACIONAL DE ENERGIA ELÉTRICA (ANEEL). **Resolução Normativa nº 1.000, de 7 de dezembro de 2021.** "
    "Estabelece as Regras de Prestação do Serviço Público de Distribuição de Energia Elétrica. Brasília: ANEEL, "
    "2021.",
    "ALLEGRO MICROSYSTEMS. **ACS712: Fully Integrated, Hall-Effect-Based Linear Current Sensor IC with 2.1 kVRMS "
    "Isolation and a Low-Resistance Current Conductor.** Datasheet. Manchester, NH: Allegro MicroSystems.",
    "ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **ABNT NBR 5410: Instalações elétricas de baixa tensão.** Rio "
    "de Janeiro: ABNT, 2004.",
    "BUENO, Jésus Franco. **Material didático da disciplina de Sistemas Embarcados.** Cuiabá: UFMT, 2026.",
    "CONTROLADOR Automático de Fator de Potência com Arduino Uno e Sensores Analógicos – Documentação Técnica "
    "de Projeto. 2026. Guia técnico (5 p.).",
    "ESPRESSIF SYSTEMS. **ESP32 Series Datasheet.** Shanghai: Espressif Systems.",
    "FLUTTER. **Flutter documentation.** Google. Disponível em: https://docs.flutter.dev. Acesso em: dez. 2026.",
    "INTERNATIONAL ELECTROTECHNICAL COMMISSION. **IEC 61010-1: Safety requirements for electrical equipment for "
    "measurement, control, and laboratory use – Part 1: General requirements.** Geneva: IEC, 2010.",
    "LORDELLO, Igor Martins. **Controlador de fator de potência utilizando Arduino.** 2018. Trabalho de "
    "Conclusão de Curso (Graduação em Engenharia Elétrica) – Centro Universitário Augusto Motta (UNISUAM), Rio "
    "de Janeiro, 2018. Orientador: André Luís da Silva Pinheiro.",
    "MICROCHIP TECHNOLOGY. **ATmega48A/PA/88A/PA/168A/PA/328/P – megaAVR Data Sheet.** Chandler, AZ: Microchip.",
    "OPENENERGYMONITOR. **EmonLib – Electricity monitoring library.** Disponível em: "
    "https://github.com/openenergymonitor/EmonLib. Acesso em: dez. 2026.",
    "PERRY, Bill. **hd44780 – Extensible hd44780 LCD library for Arduino.** Disponível em: "
    "https://github.com/duinoWitchery/hd44780. Acesso em: dez. 2026.",
    f"SANTANA, Reinaldo et al. **Controlador de fator de potência – repositório do projeto.** GitHub, 2026. "
    f"Disponível em: {REPO}. Acesso em: dez. 2026.",
    f"JUSTMAZZO. **Fork com ponte ESP32, aplicativo Flutter e CI.** GitHub, 2026. Disponível em: {FORK}. "
    "Acesso em: dez. 2026.",
    "ZMPT101B. **Micro precision voltage transformer – datasheet.** Qingxian Zeming Langxi Electronic.",
]
c = apos(P[165])
for ref in REFS:
    c.paragrafo(ref, pp=ppr(antes=0, depois=200, primeira=0, jc="left", linha=240))


# ================================================================ LIMPEZA

for par in remover:
    p = par._p if hasattr(par, "_p") else par
    if p.getparent() is not None:
        p.getparent().remove(p)

corpo = d.element.body
for p in list(corpo.iterchildren(qn("w:p"))):
    texto = "".join(t.text or "" for t in p.iter(qn("w:t")))
    if texto.strip():
        continue
    if p.xpath(".//w:br | .//w:sectPr | .//w:drawing | .//w:fldChar | .//w:fldSimple | .//w:bookmarkStart"):
        continue
    ant = p.getprevious()
    if ant is not None and ant.tag == qn("w:tbl"):
        continue
    idx = list(corpo).index(p)
    if idx < list(corpo).index(P[52]._p):
        continue
    corpo.remove(p)

d.save(SAIDA)
print("salvo", SAIDA)
