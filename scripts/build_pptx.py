from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

PAPER = RGBColor(0xF8, 0xF4, 0xEB)
SURFACE = RGBColor(0xFF, 0xFD, 0xF8)
INK = RGBColor(0x19, 0x3A, 0x40)
INK_SOFT = RGBColor(0x25, 0x47, 0x4B)
MUTED = RGBColor(0x68, 0x77, 0x77)
TEAL = RGBColor(0x08, 0x7D, 0x76)
ORANGE = RGBColor(0xB7, 0x68, 0x3C)
LINE = RGBColor(0xD9, 0xDD, 0xD4)
SAGE = RGBColor(0xE7, 0xEE, 0xE3)
BLUE = RGBColor(0xE6, 0xED, 0xF1)
APRICOT = RGBColor(0xF4, 0xE6, 0xD7)
LILAC = RGBColor(0xED, 0xE7, 0xEF)
STEEL = RGBColor(0x6C, 0x8D, 0xA1)
TBL_HDR = RGBColor(0xEF, 0xEA, 0xE0)

SERIF = "Georgia"
SANS = "Arial"


def new_slide(prs, eyebrow: str, title: str, footer_left: str, num: int, total: int = 14):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = PAPER

    eb = slide.shapes.add_textbox(Inches(0.65), Inches(0.40), Inches(12.0), Inches(0.32))
    tf = eb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = eyebrow.upper()
    r.font.name = SANS
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = MUTED

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.72), Inches(12.0), Inches(0.95))
    tf2 = tb.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    r2 = p2.add_run()
    r2.text = title
    r2.font.name = SERIF
    r2.font.size = Pt(28 if num > 1 else 36)
    r2.font.color.rgb = INK

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(6.92), Inches(12.03), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.65), Inches(6.98), Inches(10.8), Inches(0.32))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = footer_left
    fr.font.name = SANS
    fr.font.size = Pt(11)
    fr.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(6.98), Inches(1.08), Inches(0.32))
    ptf = pg.text_frame
    ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pr = pp.add_run()
    pr.text = f"{num} / {total}"
    pr.font.name = SANS
    pr.font.size = Pt(11)
    pr.font.color.rgb = MUTED
    return slide


def add_card(slide, left, top, width, height, heading, body_lines, fill_rgb=SAGE, border_rgb=LINE, accent_rgb=TEAL):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent_rgb
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.16), Inches(width - 0.44), Inches(height - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(8)
    r0 = p0.add_run()
    r0.text = heading
    r0.font.name = SANS
    r0.font.size = Pt(17)
    r0.font.bold = True
    r0.font.color.rgb = INK

    for line in body_lines:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = line
        r.font.name = SANS
        r.font.size = Pt(14.5)
        r.font.color.rgb = INK_SOFT


def add_stat(slide, left, top, width, value, label, warm=False):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(1.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(6)
    r0 = p0.add_run()
    r0.text = value
    r0.font.name = SANS
    r0.font.size = Pt(38)
    r0.font.bold = True
    r0.font.color.rgb = ORANGE if warm else TEAL

    p1 = tf.add_paragraph()
    r1 = p1.add_run()
    r1.text = label
    r1.font.name = SANS
    r1.font.size = Pt(14)
    r1.font.color.rgb = MUTED


def add_table(slide, left, top, width, height, headers, rows, col_widths=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TBL_HDR
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h
        r.font.name = SANS
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = INK

    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = SURFACE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = SANS
            r.font.size = Pt(13)
            r.font.bold = (j == 0)
            r.font.color.rgb = INK


def add_takeaway(slide, top, text):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(top), Inches(12.0), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = SANS
    r.font.size = Pt(15)
    r.font.color.rgb = INK_SOFT


def build_deck(out_path: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Capa
    s1 = new_slide(
        prs,
        "Instituto Federal de São Paulo (IFSP) · Pesquisa Aplicada em Saúde",
        "Sepse na UTI: o que dados públicos já revelam e como avançar com a Medicina",
        "Orientação: Prof. Ana Paula Abrantes de Castro e Shiguemori · Avaliação: Prof. Elcio Hideiti Shiguemori",
        1,
    )
    lead = s1.shapes.add_textbox(Inches(0.65), Inches(2.25), Inches(11.6), Inches(1.0))
    ltf = lead.text_frame
    ltf.word_wrap = True
    lr = ltf.paragraphs[0].add_run()
    lr.text = "Síntese clínica dos padrões descobertos em 40.336 internações públicas e proposta de validação colaborativa em coorte hospitalar real (ex.: HCOR)."
    lr.font.name = SANS
    lr.font.size = Pt(20)
    lr.font.color.rgb = INK_SOFT

    add_stat(s1, 0.65, 3.85, 3.8, "40.336", "Internações públicas de UTI (Hospitais A e B)")
    add_stat(s1, 4.75, 3.85, 3.8, "1.552.210", "Horas clínicas registradas (34 variáveis + 6 de contexto)")
    add_stat(s1, 8.85, 3.85, 3.8, "4 frentes", "Perfis, exames pedidos, respiração e modelos preditivos", warm=True)

    # Slide 2: Desafio clinico
    s2 = new_slide(prs, "Contexto na Beira do Leito", "Por que detectar a sepse cedo continua difícil nos dados da UTI", "Sepse na UTI · Leitura Clínica", 2)
    add_card(s2, 0.65, 1.85, 5.85, 2.25, "Evolução silenciosa e dados irregulares", [
        "Sinais vitais entram a cada hora pelo monitor, enquanto exames laboratoriais (lactato, gasometria) só aparecem quando a equipe suspeita e solicita."
    ], SAGE, LINE, TEAL)
    add_card(s2, 6.80, 1.85, 5.85, 2.25, "Custo operacional do alarme falso", [
        "Alertas sensíveis demais geram fadiga na equipe de plantão; alertas conservadores demais perdem a janela precoce de antibiótico."
    ], BLUE, LINE, STEEL)
    add_card(s2, 0.65, 4.35, 5.85, 2.25, "Ruído e erro humano nos registros", [
        "Atrasos de digitação, falhas de medição ou divergências na aplicação do escore Sepsis-3/SOFA podem distorcer o rótulo usado para treinar modelos."
    ], APRICOT, LINE, ORANGE)
    add_card(s2, 6.80, 4.35, 5.85, 2.25, "Pergunta central deste estudo", [
        "O que conseguimos descobrir usando apenas bases públicas abertas, e o que depende de validação clínica com dados hospitalares reais?"
    ], LILAC, LINE, RGBColor(0x9C, 0x85, 0xAB))

    # Slide 3: Dataset PhysioNet 2019
    s3 = new_slide(prs, "Base Pública de Referência (PhysioNet / CinC Challenge 2019)", "De onde vieram os dados e quais variáveis entram na análise", "Fonte: PhysioNet Challenge 2019 · Reyna et al., Critical Care Medicine (2020)", 3)
    add_card(s3, 0.65, 1.80, 5.85, 4.10, "Origem e dimensão (Reyna et al., 2020)", [
        "• 40.336 internações adultas em UTI com séries horárias (1.552.210 linhas).",
        "• Hospital A (20.336): Beth Israel Deaconess Medical Center (MIMIC-III, Boston).",
        "• Hospital B (20.000): Emory University Hospital (Atlanta).",
        "• Rótulo SepsisLabel: critério Sepsis-3 (SOFA >= 2 + suspeita de infecção), antecipado em 6h para previsão precoce.",
    ], SURFACE, LINE, TEAL)
    add_card(s3, 6.80, 1.80, 5.85, 4.10, "40 atributos clínicos + 2 de controle", [
        "• 8 sinais vitais (contínuos): FC, SpO2, Temp, PAS, PAM, PAD, Freq. Respiratória e EtCO2.",
        "• 26 exames laboratoriais (esparsos): Lactato, Hemoglobina, Hematócrito, Leucócitos, Plaquetas, Creatinina, Ureia (BUN), Bilirrubinas, pH, PaCO2, SaO2, Potássio, Fosfato, Troponina etc.",
        "• 6 demográficos/tempo: Idade, Sexo, Unidade UTI, Tempo prévio e Hora na UTI (ICULOS).",
    ], SAGE, LINE, TEAL)
    add_takeaway(s3, 6.08, "Comparação futura com o HCOR: esse inventário permite checar quais variáveis existem com regularidade equivalente na UTI brasileira.")

    # Slide 4: Metodologia e Classificacao vs Regressao
    s4 = new_slide(prs, "Metodologia, Ferramentas e Natureza do Problema", "Como o pipeline funciona e onde entram Classificação e Regressão", "Separação estrita por paciente: todas as horas de um paciente ficam juntas", 4)
    add_card(s4, 0.65, 1.80, 5.85, 2.25, "1. Fluxo em duas etapas (70% descoberta · 30% confirmação)", [
        "Primeiro descobrimos perfis clínicos (PCA + K-means), regras de associação e padrões temporais sem vazar pacientes entre treino e teste. Depois treinamos classificadores hora a hora."
    ], BLUE, LINE, STEEL)
    add_card(s4, 0.65, 4.25, 5.85, 2.25, "2. Tecnologias usadas", [
        "Python 3.13, pandas, scikit-learn (PCA, K-means, Árvore, Random Forest), XGBoost e portal web com WebAssembly/Pyodide para rodar CSVs sem servidor."
    ], SURFACE, LINE, TEAL)
    add_card(s4, 6.80, 1.80, 5.85, 4.70, "Classificação hoje · Regressão como próximo passo", [
        "• Hoje é Classificação binária: o modelo estima a probabilidade de o rótulo virar positivo nas próximas 1 a 6h e dispara alerta acima de um limiar.",
        "• O que entra nos modelos finais: valor atual, último exame válido em até 24h e tempo desde a última coleta (208 atributos com indicadores de ausência).",
        "• Onde entra Regressão com a Medicina: prever quantas horas faltam até a sepse ou prever a evolução contínua do escore SOFA e do lactato.",
    ], APRICOT, LINE, ORANGE)

    # Slide 5: Resumindo 16 medidas (PCA)
    s5 = new_slide(prs, "Ponte para os Perfis Clínicos (Portado do Slide Novo)", "Como resumir 16 medidas clínicas sem perder informação", "23.216 internações com acompanhamento após as primeiras 24h", 5)
    add_card(s5, 0.65, 1.85, 5.65, 4.55, "Medidas correlacionadas caminham juntas", [
        "No primeiro dia de UTI, vários exames refletem o mesmo eixo fisiológico. Por exemplo, hemoglobina e hematócrito sobem e descem juntos na maioria dos pacientes.",
        "Em vez de olhar 16 variáveis isoladas, a Análise de Componentes Principais (PCA) combina as medidas que variam juntas em 10 eixos resumidos, preservando 83,6% da variação clínica original.",
    ], SURFACE, LINE, TEAL)

    xy_data = XyChartData()
    s_xy = xy_data.add_series("Pacientes (1º dia)")
    pts = [(8.5, 25.5), (9.2, 27.6), (9.8, 29.5), (10.4, 31.2), (11.0, 33.1), (11.6, 34.8), (12.2, 36.6), (12.8, 38.4), (13.4, 40.2), (14.1, 42.1), (10.1, 30.8), (11.9, 35.4), (12.5, 37.9)]
    for x, y in pts:
        s_xy.add_data_point(x, y)
    chart_s5 = s5.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(6.55), Inches(1.85), Inches(6.10), Inches(4.55), xy_data).chart
    chart_s5.has_title = True
    chart_s5.chart_title.text_frame.text = "Hemoglobina (g/dL) vs Hematócrito (%) no 1º dia"
    chart_s5.has_legend = False

    # Slide 6: Destaque clinico - Perfis e Hemoglobina
    s6 = new_slide(prs, "Destaque Clínico · Agrupamento sem Rótulo (K-means)", "Dois perfis fisiológicos no 1º dia: destaque para hemoglobina e risco", "Medianas da descoberta (cluster_profiles.csv) · Confirmação em 6.965 pacientes", 6)
    add_table(
        s6,
        0.65, 1.85, 6.45, 4.30,
        ["Mediana nas primeiras 24h", "Perfil 1 (n=3.038)", "Perfil 2 (n=3.927)"],
        [
            ["Hemoglobina (g/dL)", "12,3", "9,6"],
            ["Hematócrito (%)", "36,6", "28,8"],
            ["Pressão Arterial Média (mmHg)", "89,0", "75,8"],
            ["Ureia / BUN (mg/dL)", "15,0", "20,0"],
            ["Plaquetas (mil/mm3)", "212,0", "182,5"],
            ["Sepse posterior observada", "3,62% (110)", "6,01% (236)"],
        ],
        [3.15, 1.65, 1.65],
    )
    c6_data = CategoryChartData()
    c6_data.categories = ["Perfil 1 (Hgb 12,3)", "Perfil 2 (Hgb 9,6)"]
    c6_data.add_series("Sepse posterior (%)", (3.62, 6.01))
    c6 = s6.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.35), Inches(1.85), Inches(5.30), Inches(4.30), c6_data).chart
    c6.has_title = True
    c6.chart_title.text_frame.text = "Sepse posterior na confirmação (%)"
    c6.has_legend = False

    # Slide 7: Regras de associacao
    s7 = new_slide(prs, "Achado 2 · Regras de Associação nas Primeiras 24h", "O simples registro combinado de dois exames elevou o risco em 3,1x", "Regras congeladas na descoberta (70%) e avaliadas na confirmação (30%)", 7)
    add_table(
        s7,
        0.65, 1.85, 12.0, 2.50,
        ["Combinação observada nas primeiras 24h", "Natureza do sinal", "Casos com sepse depois", "Razão sobre a média (4,97%)"],
        [
            ["EtCO2 e SaO2 medidos no primeiro dia", "Solicitação de exames", "56 de 364 (15,4%)", "3,10x (concentrado no Hospital B)"],
            ["Potássio tercil inferior + Leucócitos superior", "Alteração laboratorial", "51 de 625 (8,16%)", "1,64x"],
        ],
        [4.5, 2.3, 2.3, 2.9],
    )
    add_card(s7, 0.65, 4.65, 12.0, 1.85, "Leitura clínica", [
        "Quando o médico de plantão pede capnografia e gasometria nas primeiras 24 horas, a própria solicitação já marca um paciente sob maior vigilância clínica antes mesmo da mudança formal do escore de sepse."
    ], BLUE, LINE, STEEL)

    # Slide 8: Padrao respiratorio + Casos vs Controles
    s8 = new_slide(prs, "Achado 3 · Dinâmica Respiratória Pré-Evento", "Taquipneia sustentada apareceu mais nos casos do que nos controles", "Diferença de +10,6 p.p. replicada em 30 reamostragens de pareamento", 8)
    c8_data = CategoryChartData()
    c8_data.categories = ["-12h a -9h", "-9h a -6h", "-6h a -3h", "-3h a 0h"]
    c8_data.add_series("Casos (34,8% acima 19,6)", (19.4, 20.1, 20.6, 21.2))
    c8_data.add_series("Controles pareados (24,2%)", (18.2, 18.3, 18.4, 18.6))
    c8 = s8.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.65), Inches(1.85), Inches(6.20), Inches(4.50), c8_data).chart
    c8.has_title = True
    c8.chart_title.text_frame.text = "Mediana de FR (rpm) em 4 blocos de 3h (517 pares)"
    c8.has_legend = True
    c8.legend.position = XL_LEGEND_POSITION.BOTTOM

    add_stat(s8, 7.15, 1.85, 2.7, "34,8%", "Casos > 19,6 rpm (180/517)", warm=True)
    add_stat(s8, 10.0, 1.85, 2.7, "24,2%", "Controles pareados (125/517)")
    add_card(s8, 7.15, 3.65, 5.50, 2.70, "Quem são Casos e Controles aqui?", [
        "• Caso: paciente que virou positivo após pelo menos 12h de internação.",
        "• Controle pareado: paciente do mesmo hospital que permanecia negativo na exata mesma hora de UTI, garantindo comparação justa de tempo de internação.",
    ], SURFACE, LINE, TEAL)

    # Slide 9: Antecipacao e Alertas
    s9 = new_slide(prs, "Achado 4 · Classificadores Hora a Hora (1 a 6h antes)", "Antecipar transições funciona, mas exige controle de falsos alarmes", "Prevalência natural na confirmação: 4.420 horas positivas em 388.644", 9)
    add_table(
        s9,
        0.65, 1.85, 12.0, 3.40,
        ["Modelo avaliado (388.644 horas)", "Transições sinalizadas (de 787)", "Sensibilidade por hora", "Precisão por alerta", "Horas de alarme falso"],
        [
            ["Árvore de Decisão", "99 (12,6%)", "11,3%", "5,14%", "9.227 horas"],
            ["Random Forest", "119 (15,1%)", "10,4%", "6,64%", "6.436 horas"],
            ["XGBoost", "201 (25,5%)", "18,4%", "6,10%", "12.487 horas"],
        ],
        [3.2, 2.6, 2.1, 2.0, 2.1],
    )
    add_takeaway(s9, 5.55, "Por que a precisão por hora parece baixa? Apenas 1,14% das horas são positivas. Na UTI, importa limitar alertas repetidos por paciente e definir com a Medicina quantos avisos por turno são aceitáveis.")

    # Slide 10: Medicao vs Biologia + Erro Humano
    s10 = new_slide(prs, "Descoberta Crítica para Uso Hospitalar", "O padrão de solicitação pesou mais que os exames — e há risco de ruído humano", "Hospital A vs Hospital B · Teste de transferência entre hospitais", 10)
    add_card(s10, 0.65, 1.90, 5.85, 4.40, "O histórico de medição superou a biologia", [
        "A primeira divisão da Árvore perguntou se o lactato já havia sido medido até aquela hora.",
        "Quando treinamos modelos só com o fato de exames terem sido pedidos (sem os valores numéricos), o desempenho superou o dos valores fisiológicos isolados.",
    ], LILAC, LINE, RGBColor(0x9C, 0x85, 0xAB))
    add_card(s10, 6.80, 1.90, 5.85, 4.40, "Erro humano no escore e nos dados", [
        "• Digitação incorreta, horário atrasado no prontuário e variação clínica no critério Sepsis-3/SOFA introduzem ruído no rótulo.",
        "• Se o modelo aprende a rotina de coleta de um hospital, o desempenho cai ao mudar para outra instituição.",
    ], APRICOT, LINE, ORANGE)

    # Slide 11: Literatura PhysioNet 2019
    s11 = new_slide(prs, "Comparação com a Literatura (Reyna et al., 2020)", "O que outros trabalhos obtiveram nessa mesma base do PhysioNet 2019", "Utility Score oficial recompensa antecipação e penaliza atrasos e falsos alarmes", 11)
    add_table(
        s11,
        0.65, 1.80, 12.0, 2.90,
        ["Equipe / Estudo (PhysioNet 2019)", "Utility Score Geral", "Hospital A", "Hospital B", "Hospital C (inédito)"],
        [
            ["1º Morrill et al. (Oxford) · Assinaturas + Boosting", "0,360", "0,433", "0,434", "-0,123"],
            ["2º Du et al. (Sepsyd) · Gradient Boosting", "0,345", "0,409", "0,396", "-0,042"],
            ["3º Zabihi et al. (Separatrix) · Ensemble", "0,339", "0,422", "0,395", "-0,146"],
        ],
        [4.8, 2.0, 1.6, 1.6, 2.0],
    )
    add_card(s11, 0.65, 4.95, 12.0, 1.70, "Lição da literatura que reforça nosso achado", [
        "Na análise pós-desafio (Reyna et al., Critical Care Medicine, 2020), a correlação entre AUROC e utilidade clínica caiu de ~0,80 nos hospitais conhecidos para 0,054 no Hospital C inédito: modelos vencedores também perderam utilidade ao trocar de hospital sem ajuste local."
    ], BLUE, LINE, STEEL)

    # Slide 12: Parceria com HCOR
    s12 = new_slide(prs, "Próximos Passos", "O que construir em parceria com pesquisadores da Medicina (ex.: HCOR)", "Proposta de pesquisa interdisciplinar IFSP + Medicina", 12)
    add_card(s12, 0.65, 1.85, 5.85, 2.25, "1. Auditoria e comparação de variáveis", [
        "Comparar as 40 variáveis do PhysioNet com o prontuário local (ex.: HCOR), tratando inconsistências humanas de digitação e horários antes de modelar."
    ], SAGE, LINE, TEAL)
    add_card(s12, 6.80, 1.85, 5.85, 2.25, "2. Desfecho clínico auditado", [
        "Substituir a regra automática do desafio por diagnóstico confirmado e hora real de início da antibioticoterapia ou coleta de hemocultura."
    ], BLUE, LINE, STEEL)
    add_card(s12, 0.65, 4.35, 5.85, 2.25, "3. Extensão para Regressão e tempo", [
        "Além de classificar sim/não, modelar regressão de tempo até o evento ou evolução contínua do escore SOFA e do lactato."
    ], APRICOT, LINE, ORANGE)
    add_card(s12, 6.80, 4.35, 5.85, 2.25, "4. Política de alertas tolerável", [
        "Calibrar o limiar junto à equipe da UTI para respeitar um teto realista de notificações por turno, sem fadiga de alarme."
    ], LILAC, LINE, RGBColor(0x9C, 0x85, 0xAB))

    # Slide 13: Sistema Web
    s13 = new_slide(prs, "Ferramenta Aberta para Testes", "Portal web pronto para testar planilhas CSV de qualquer hospital", "Portal web e analisador reproduzível", 13)
    add_card(s13, 0.65, 1.90, 6.20, 4.30, "Como o pesquisador usa", [
        "• Aceita qualquer CSV clínico anonimizado (1 linha por paciente ou série horária).",
        "• Mapeamento simples das colunas de ID, tempo, frequência respiratória e desfecho.",
        "• Executa o mesmo fluxo (Auditoria, PCA/K-means, Regras, Padrão Temporal e Classificadores) e gera gráficos na hora.",
        "• Inclui duas bases públicas prontas em 1 clique (PhysioNet 2019 e UCI Sepsis Survival).",
    ], SURFACE, LINE, TEAL)
    add_card(s13, 7.15, 1.90, 5.50, 4.30, "Sigilo e privacidade (LGPD)", [
        "As planilhas são processadas localmente no navegador via WebAssembly, sem envio ou armazenamento em banco de dados externo.",
        "Acesse em: https://sepse-na-uti.nathanguimaraes.com.br",
    ], SAGE, LINE, TEAL)

    # Slide 14: Conclusao e Equipe
    s14 = new_slide(prs, "Fechamento e Equipe", "Síntese e créditos do projeto", "Obrigado · IFSP", 14)
    add_card(s14, 0.65, 1.85, 6.20, 4.50, "Em resumo", [
        "• Perfis clínicos do 1º dia (Hgb 12,3 vs 9,6 g/dL), regras de exame (3,10x) e taquipneia (+10,6 p.p.) já emergem nos dados públicos.",
        "• Assim como na literatura do PhysioNet 2019, modelos perdem força ao trocar de hospital sem calibração local.",
        "• O próximo passo com a Medicina une auditoria de ruído, desfecho validado e regressão clínica.",
        "Orientação: Prof. Ana Paula Abrantes de Castro e Shiguemori (IFSP) | Avaliação: Prof. Elcio Hideiti Shiguemori",
    ], SURFACE, LINE, TEAL)
    add_card(s14, 7.15, 1.85, 5.50, 4.50, "Integrantes (IFSP · Mineração de Dados)", [
        "• Alice Santos Monteiro de Barros",
        "• Fabio Vivarelli",
        "• João Pedro Veríssimo Gonçalves",
        "• Juan Santos Trigo Nasser",
        "• Nathan Henrique Guimarães de Oliveira",
    ], SAGE, LINE, TEAL)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Saved {out_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck(Path(__file__).resolve().parent.parent / "apresentacao-medicina" / "apresentacao-sepse-medicina.pptx")
