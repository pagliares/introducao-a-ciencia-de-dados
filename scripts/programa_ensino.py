"""Gera o programa de ensino da disciplina no modelo da UNIFAL-MG (PDF).

Uso:
    python scripts/programa_ensino.py [saida.pdf] [pasta-dos-logos]

O conteúdo segue o site da disciplina (cronograma, unidades, avaliação) e o
DECISOES.md. Os logos (brasão e marca da UNIFAL-MG) não ficam no repositório
público: o script os procura em estudo-professor/logos/ (pasta ignorada pelo
Git), com os nomes brasao.png e unifal.png. Sem os logos, o cabeçalho sai só
com o texto.

Requer: reportlab e a fonte DejaVu Sans.
"""

import sys
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (KeepTogether, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "programa" / "programa-de-ensino.pdf"
LOGOS = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "estudo-professor" / "logos"

FONTES = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DejaVu", str(FONTES / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(FONTES / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold")

# ---------------------------------------------------------------- conteúdo

SITE = "https://pagliares.github.io/introducao-a-ciencia-de-dados/"

CABECALHO = [
    ("Turma: 1º Período - Introdução à Ciência de Dados (ICSA2000)", None),
    ("Curso: Ciência de Dados (58)", None),
    ("Carga Horária Total: 60h", "Ano / Semestre: 2027 / Primeiro"),
    ("Distribuição da Carga Horária: Teórica - 60h", None),
    ("Ementa: Evolução da área de Ciência de Dados. Noções de atuação do profissional. "
     "Aspectos da formação profissional. Contextos de aplicação de Ciência de dados. "
     "Interação com mercado de Trabalho.", None),
    ("Objetivo Geral: Ao final da disciplina, o discente estará apto a explicar o que é ciência "
     "de dados, como a área surgiu e evoluiu, o que faz o profissional que nela atua e quais "
     "competências ele precisa desenvolver, a reconhecer seus principais contextos de aplicação "
     "e o mercado de trabalho da área no Brasil, e a dar os primeiros passos em Python para "
     "responder perguntas simples com dados, planejando a própria formação ao longo do curso.", None),
    ("Metodologia de Ensino: Aulas expositivas dialogadas no laboratório, com discussão de casos "
     "reais e leitura orientada da bibliografia, intercaladas com laboratórios de Python em "
     "notebooks executados no Google Colab, sem necessidade de instalação. Três exercícios "
     "individuais acompanham o semestre: o perfil de competências do discente, um estudo de caso "
     "em Python com a empresa fictícia DataSciencester e perguntas a uma pequena tabela de dados. "
     "Um seminário, apresentado em grupos de até quatro integrantes, com entrega única, relaciona um contexto "
     "de aplicação da ciência de dados ao mercado de trabalho no Brasil. Todo o material "
     f"(cronograma, slides, notebooks e enunciados) fica disponível no site da disciplina ({SITE}). "
     "Além das aulas, o discente reserva no mínimo 3h20 semanais de estudo em casa.", None),
    ("Competências: Compreender a ciência de dados como área interdisciplinar, que reúne "
     "estatística, computação e conhecimento de domínio; reconhecer o papel do profissional e "
     "seus compromissos éticos com o uso de dados; relacionar a formação no curso às demandas "
     "do mercado de trabalho.", None),
    ("Habilidades: Descrever as etapas do processo de ciência de dados; explicar em linguagem "
     "simples o que fazem alguns algoritmos e modelos; escrever programas curtos em Python com "
     "listas, dicionários, funções, decisões e repetições para responder perguntas sobre dados; "
     "identificar riscos éticos em aplicações reais; pesquisar fontes, organizar e apresentar em "
     "grupo um seminário sobre um contexto de aplicação; comparar o próprio perfil de "
     "competências com as exigências de vagas reais.", None),
    ("Observações: A disciplina é oferecida no 1º período e não supõe experiência prévia com "
     "programação; os laboratórios de Python partem do zero e seguem o curso intensivo de Python "
     "do livro de Grus. Parte da bibliografia (Zumel e Mount, Wickham et al. e Braun) usa a "
     "linguagem R; esses livros são indicados como leitura sobre o processo de ciência de dados, "
     "e a prática da disciplina usa Python, linguagem central do curso. Para o mercado brasileiro, "
     "que a bibliografia não cobre, as aulas usam também relatórios recentes de mercado de "
     "trabalho da área, indicados no site da disciplina.", None),
    ("Responsável: Rodrigo Martins Pagliares", None),
]

UNIDADES = [
    {
        "titulo": "UNIDADE I",
        "tema": "-INTRODUÇÃO (AULAS 1 E 2)",
        "conteudo": [
            "Apresentação do programa, do cronograma e do sistema de avaliação; acesso ao Google Colab",
            "O que é ciência de dados: a ascensão dos dados e as primeiras definições da área",
            "Dados no dia a dia",
        ],
        "objetivos": [
            "O discente estará apto a explicar, com suas palavras, o que é ciência de dados",
            "O discente estará apto a reconhecer dados e decisões baseadas em dados no seu cotidiano",
        ],
    },
    {
        "titulo": "UNIDADE II",
        "tema": "-EVOLUÇÃO DA ÁREA DE CIÊNCIA DE DADOS (AULAS 3, 5 E 6)",
        "conteudo": [
            "Big Data e o \u201chype\u201d: o que há de novo e o que é exagero no discurso sobre dados",
            "Datificação do cotidiano e o crescimento da área na última década e meia",
            "Panorama histórico: estatística, computação e negócios; a origem do termo cientista de dados; o diagrama de Venn de Drew Conway",
        ],
        "objetivos": [
            "O discente estará apto a descrever a evolução da ciência de dados a partir da estatística, da computação e dos negócios",
            "O discente estará apto a distinguir avanços reais de exageros no discurso sobre Big Data",
            "O discente estará apto a explicar o conceito de datificação com exemplos",
        ],
    },
    {
        "titulo": "UNIDADE III",
        "tema": "-NOÇÕES DE ATUAÇÃO DO PROFISSIONAL (AULAS 8, 9, 11, 12 E 14)",
        "conteudo": [
            "O perfil do cientista de dados: estatística, programação, conhecimento de domínio e comunicação",
            "O processo de ciência de dados: da pergunta ao produto de dados (coleta, limpeza, exploração, modelo e comunicação)",
            "Pensamento estatístico sem fórmulas: população e amostra, incerteza e modelos",
            "Análise exploratória como atitude: olhar os dados antes de modelar",
            "Algoritmos e modelos em linguagem simples: regressão linear, k-vizinhos mais próximos e k-médias",
        ],
        "objetivos": [
            "O discente estará apto a descrever as competências do cientista de dados e avaliar o próprio perfil",
            "O discente estará apto a descrever as etapas do processo de ciência de dados e o papel do profissional em cada uma",
            "O discente estará apto a explicar noções de população, amostra, incerteza e modelo sem recorrer a fórmulas",
            "O discente estará apto a explicar, por meio de exemplos, o que fazem alguns algoritmos clássicos",
        ],
    },
    {
        "titulo": "UNIDADE IV",
        "tema": "-ASPECTOS DA FORMAÇÃO PROFISSIONAL (AULAS 4, 7, 10, 13, 15 A 18, 21 E 22)",
        "conteudo": [
            "Laboratórios de Python no Google Colab: notebooks, variáveis, módulos, funções e textos",
            "Python: listas, tuplas, dicionários, contagens e conjuntos",
            "Python: decisões, repetições, ordenação, compreensões de lista e aleatoriedade",
            "Estudo de caso DataSciencester: conectores-chave, recomendação de amigos, salários e tópicos de interesse",
            "A experiência de estudantes de ciência de dados: dificuldades, descobertas e trabalho em equipe",
            "Ética e responsabilidade de quem trabalha com dados",
        ],
        "objetivos": [
            "O discente estará apto a escrever programas curtos em Python para organizar e consultar dados em listas e dicionários",
            "O discente estará apto a responder perguntas simples sobre um conjunto de dados com Python",
            "O discente estará apto a planejar a própria formação, reconhecendo o papel da programação, da estatística e do trabalho em equipe",
            "O discente estará apto a identificar responsabilidades éticas no uso de dados",
        ],
    },
    {
        "titulo": "UNIDADE V",
        "tema": "-CONTEXTOS DE APLICAÇÃO DE CIÊNCIA DE DADOS (AULAS 23 A 30)",
        "conteudo": [
            "Filtros de spam e dados de texto",
            "Finanças e dados no tempo",
            "Sistemas de recomendação",
            "Visualização e detecção de fraudes",
            "Redes sociais e jornalismo de dados",
            "Causalidade e saúde: correlação, experimentos e estudos observacionais",
            "Competições de dados: vazamento de dados e avaliação de modelos",
            "Engenharia de dados: quando os dados não cabem num computador",
        ],
        "objetivos": [
            "O discente estará apto a descrever como a ciência de dados é aplicada em diferentes contextos e que dados cada um usa",
            "O discente estará apto a reconhecer cuidados comuns nas aplicações, como vazamento de dados e a diferença entre correlação e causa",
            "O discente estará apto a discutir riscos e benefícios do uso de dados em um contexto de aplicação",
        ],
    },
    {
        "titulo": "UNIDADE VI",
        "tema": "-INTERAÇÃO COM O MERCADO DE TRABALHO E FECHAMENTO (AULAS 31 A 34 E 36)",
        "conteudo": [
            "O mercado de dados no Brasil: cargos, níveis, salários, modelos de trabalho e uso de inteligência artificial",
            "Demanda por profissionais, profissões em alta e leitura de vagas reais",
            "Seminários em grupo: um contexto de aplicação e o mercado para ele no Brasil",
            "Retrospectiva do semestre: o perfil de competências refeito e os próximos passos no curso",
        ],
        "objetivos": [
            "O discente estará apto a descrever os principais cargos da área e o mercado de trabalho no Brasil",
            "O discente estará apto a comparar o próprio perfil de competências com as exigências de vagas reais",
            "O discente estará apto a pesquisar, organizar e apresentar em grupo um seminário sobre um contexto de aplicação",
        ],
    },
]

BIB_BASICA = [
    "GRUS, Joel. Data science do zero: noções fundamentais com Python. 2. ed. Rio de Janeiro: Alta Books, 2016. E-book. ISBN 9788550816463. Disponível em: https://integrada.minhabiblioteca.com.br/books/9788550816463. Acesso em: 28 nov. 2025.",
    "VANDERPLAS, Jake. Guia do Python para data science: ferramentas essenciais para trabalhar com dados. 1. ed. Rio de Janeiro: Alta Books, 2025. E-book. ISBN 9788550821795. Disponível em: https://app.minhabiblioteca.com.br/books/9788550821795. Acesso em: 28 nov. 2025.",
    "ZUMEL, Nina; MOUNT, John. Practical data science with R. Shelter Island: Manning Publications, 2014.",
]

BIB_COMPLEMENTAR = [
    "BRAUN, John. A first course in statistical programming with R. Cambridge; New York: Cambridge University Press, c2007. ISBN 9780521694247.",
    "O'NEIL, Cathy; SCHUTT, Rachel. Doing data science: straight talk from the frontline. Sebastopol: O'Reilly Media, 2014.",
    "PERKOVIC, Ljubomir. Introdução à computação usando Python: um foco no desenvolvimento de aplicações. Rio de Janeiro: LTC, 2016. E-book. ISBN 9788521630937. Disponível em: https://integrada.minhabiblioteca.com.br/books/9788521630937. Acesso em: 28 nov. 2025.",
    "ROCH, Sébastien. Mathematical methods in data science: bridging theory and applications with Python. Cambridge: Cambridge University Press, 2025. 582 p. (Cambridge Mathematical Textbooks).",
    "WICKHAM, Hadley; ÇETINKAYA-RUNDEL, Mine; GROLEMUND, Garrett. R for data science: import, tidy, transform, visualize, and model data. 2. ed. Sebastopol: O'Reilly Media, 2023.",
]

# Pesos definidos pelo professor em 20/12/2026: provas 0,35 cada, exercícios 0,1 e seminário 0,2.
AVALIACAO = [
    ("Prova 1 (Unidades I a IV, aulas 2 a 18)", "06/05/2027", "10.0", "0.35"),
    ("Prova 2 (Unidades IV a VI, aulas 21 a 32)", "01/07/2027", "10.0", "0.35"),
    ("Exercícios individuais (três)", "05/04, 03/05 e 31/05/2027", "10.0", "0.1"),
    ("Seminário em grupo (até quatro integrantes): um contexto de aplicação e o mercado de trabalho no Brasil",
     "24/06 e 28/06/2027", "10.0", "0.2"),
    ("Prova Especial", "05/07/2027", "", ""),
]

NOTA_TABELA = ("(*) Datas de avaliação sujeitas à alteração posterior. O seminário é lançado na aula 23 e "
               "apresentado, em entrega única, nas aulas 33 e 34. Os três exercícios individuais são entregues "
               "nas aulas 11, 19 e 26.")

NOTAS_AVALIACAO = [
    "1) As datas de entrega dos trabalhos e as datas de realização das avaliações e respectivos "
    "conteúdos cobrados poderão ser modificadas em comum acordo com os discentes.",
    "2) O discente que não obtiver nota mínima 6,0 terá direito ao Instrumento de Recuperação de "
    "Aprendizagem, com previsão de ser aplicado em 08/07/2027. A prova abrangerá "
    "todo o conteúdo desenvolvido ao longo do semestre. A nota final corresponderá à maior entre:",
]

APROVACAO = "Programa de ensino em fase de elaboração"

# ----------------------------------------------------------------- estilos

CORPO = ParagraphStyle("corpo", fontName="DejaVu", fontSize=8.6, leading=11.2)
CELULA = ParagraphStyle("celula", parent=CORPO, alignment=TA_JUSTIFY)
ITEM = ParagraphStyle("item", parent=CORPO, spaceAfter=2.5)
TITULO = ParagraphStyle("titulo", parent=CORPO, fontName="DejaVu-Bold", alignment=TA_CENTER,
                        spaceBefore=10, spaceAfter=10)
NOTA = ParagraphStyle("nota", parent=CORPO, alignment=TA_JUSTIFY, spaceAfter=6)
MINI = ParagraphStyle("mini", parent=CORPO, fontSize=5.5, leading=7)

MARGEM_TOPO = 52 * mm


def cabecalho_rodape(c, pagina, total):
    largura, altura = A4
    brasao, unifal = LOGOS / "brasao.png", LOGOS / "unifal.png"
    if brasao.exists():
        c.drawImage(str(brasao), 18 * mm, altura - 41 * mm, 26 * mm, 26 * mm, mask="auto")
    if unifal.exists():
        c.drawImage(str(unifal), largura - 44 * mm, altura - 41 * mm, 26 * mm, 21 * mm, mask="auto")
    meio = largura / 2
    c.setFont("DejaVu-Bold", 7.5)
    c.drawCentredString(meio, altura - 15 * mm, "SERVIÇO PÚBLICO FEDERAL - MINISTÉRIO DA EDUCAÇÃO")
    c.setFont("DejaVu-Bold", 11)
    c.drawCentredString(meio, altura - 20.5 * mm, "UNIVERSIDADE FEDERAL DE ALFENAS")
    c.setFont("DejaVu", 6.5)
    c.drawCentredString(meio, altura - 25 * mm, "Rua Gabriel Monteiro da Silva, 700. Alfenas, MG. CEP 37130-001")
    c.drawCentredString(meio, altura - 28 * mm, "Telefone: (35) 3701-9000")
    c.setFont("DejaVu-Bold", 11)
    c.drawCentredString(meio, altura - 37 * mm, "PROGRAMA DE ENSINO DE DISCIPLINA")
    c.setFont("DejaVu-Bold", 7.5)
    c.drawCentredString(meio, altura - 41.5 * mm, "(Rascunho sem validade oficial)")
    c.setFont("DejaVu", 6.5)
    c.drawRightString(largura - 20 * mm, 12 * mm, f"Página {pagina} de {total}")


class CanvasNumerado(rl_canvas.Canvas):
    """Canvas que conhece o total de páginas para escrever "Página x de y"."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._paginas = []

    def showPage(self):
        self._paginas.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._paginas)
        for estado in self._paginas:
            self.__dict__.update(estado)
            cabecalho_rodape(self, self._pageNumber, total)
            super().showPage()
        super().save()


# --------------------------------------------------------------- montagem

def tabela_cabecalho(largura):
    linhas, estilos = [], []
    for i, (esq, dir_) in enumerate(CABECALHO):
        if dir_ is None:
            linhas.append([Paragraph(esq, CELULA), ""])
            estilos.append(("SPAN", (0, i), (1, i)))
        else:
            linhas.append([Paragraph(esq, CELULA), Paragraph(dir_, CELULA)])
    t = Table(linhas, colWidths=[largura * 0.55, largura * 0.45])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.6, "black"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        *estilos,
    ]))
    return t


def tabela_avaliacao(largura):
    dados = [["", "Data", "Valor", "Peso"]] + [list(l) for l in AVALIACAO]
    dados = [[Paragraph(c, CORPO) if j == 0 else c for j, c in enumerate(l)] for l in dados]
    t = Table(dados, colWidths=[largura * 0.50, largura * 0.26, largura * 0.12, largura * 0.12])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.6, "black"),
        ("FONT", (0, 0), (-1, -1), "DejaVu", 8.6),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t


def montar():
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(SAIDA), pagesize=A4, topMargin=MARGEM_TOPO, bottomMargin=20 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
        title="Programa de Ensino · Introdução à Ciência de Dados · 2027/01",
        author="Rodrigo Martins Pagliares",
    )
    w = doc.width
    h = [tabela_cabecalho(w), Paragraph("CONTEÚDO PROGRAMÁTICO", TITULO)]

    for u in UNIDADES:
        bloco_unidade = [Paragraph(u["titulo"], TITULO), Paragraph(u["tema"], ITEM)]
        h.append(KeepTogether(bloco_unidade + [Paragraph("-" + x, ITEM) for x in u["conteudo"][:1]]))
        h += [Paragraph("-" + x, ITEM) for x in u["conteudo"][1:]]
        h.append(Spacer(1, 6))
        objetivos = [Paragraph("OBJETIVOS ESPECÍFICOS:", ITEM)]
        objetivos += [Paragraph("-" + x, ITEM) for x in u["objetivos"]]
        h.append(KeepTogether(objetivos[:2]))
        h += objetivos[2:]

    h.append(KeepTogether([Paragraph("BIBLIOGRAFIA BÁSICA", TITULO)]
                          + [Paragraph(x, ITEM) for x in BIB_BASICA]))
    h.append(KeepTogether([Paragraph("BIBLIOGRAFIA COMPLEMENTAR", TITULO)]
                          + [Paragraph(x, ITEM) for x in BIB_COMPLEMENTAR[:1]]))
    h += [Paragraph(x, ITEM) for x in BIB_COMPLEMENTAR[1:]]

    h.append(KeepTogether([
        Paragraph("SISTEMA DE AVALIAÇÃO", TITULO),
        tabela_avaliacao(w),
        Spacer(1, 2),
        Paragraph(NOTA_TABELA, MINI),
        Spacer(1, 8),
    ]))
    h += [Paragraph(x, NOTA) for x in NOTAS_AVALIACAO]
    h += [Paragraph("a) a nota obtida no semestre; ou", CORPO),
          Paragraph("b) a média simples entre a nota do semestre e a nota da recuperação.", CORPO),
          Spacer(1, 14),
          Paragraph(APROVACAO, ParagraphStyle("aprov", parent=CORPO, alignment=TA_CENTER))]

    doc.build(h, canvasmaker=CanvasNumerado)
    print(f"PDF gerado: {SAIDA}")


if __name__ == "__main__":
    montar()
