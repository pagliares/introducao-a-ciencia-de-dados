"""Gera as figuras dos capítulos 1 e 2 do livro, em SVG, em livro/figuras/.

Os demais capítulos têm script próprio (gerar_figuras_livro_cap3.py e assim por
diante), com as mesmas cores e funções.

Seção 1.1
1. cafe-sul-de-minas.svg: produção de café, 2000 a 2024.
2. despesa-varginha.svg: despesa declarada por Varginha, 2015 a 2024.
Seção 2.1
3. amostra-grande.svg: simulação de uma pesquisa grande e torta e de 200
   pesquisas pequenas e sorteadas, numa cidade inventada.
4. mundos-musicais.svg: o ciclo de retroalimentação, com a mesma simulação do
   código da seção, em quatro mundos.
Seção 2.2
5. venn-conway.svg: o diagrama de Drew Conway, redesenhado em português.
6. emprego-carmo.svg: admissões e desligamentos em Carmo da Cachoeira, por mês.

Os CSV de livro/dados/ são recortes dos arquivos do site de Visualização de
Dados (pasta dados/ do repositório pagliares/visualizacao-de-dados), que
descreve as fontes: IBGE (SIDRA 1613), Tesouro Nacional (SICONFI, DCA Anexo
I-E) e Ministério do Trabalho e Emprego (Novo CAGED).

Uso: python3 scripts/gerar_figuras_livro.py
Precisa de matplotlib.
"""
import csv
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LIVRO = Path(__file__).resolve().parent.parent / "livro"
AZUL, LARANJA, CINZA = "#1f5fa8", "#d9601a", "#b5bac1"
TEXTO, APOIO, GRADE = "#333333", "#5f6670", "#e3e6ea"

plt.rcParams.update({
    "font.size": 12, "text.color": TEXTO, "axes.edgecolor": CINZA,
    "xtick.color": APOIO, "ytick.color": APOIO, "axes.labelcolor": APOIO,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.axisbelow": True, "svg.hashsalt": "livro-1-1",
})


def ler(nome):
    with open(LIVRO / "dados" / nome, encoding="utf-8") as f:
        return [{k: float(v) for k, v in linha.items()} for linha in csv.DictReader(f)]


def eixos(titulo, unidade):
    fig, ax = plt.subplots(figsize=(8.4, 4.1))
    ax.set_title(titulo, loc="left", fontsize=13.5, fontweight="bold", pad=26)
    ax.text(0, 1.035, unidade, transform=ax.transAxes, color=APOIO, fontsize=11)
    ax.grid(axis="y", color=GRADE, linewidth=1)
    ax.tick_params(length=0)
    return fig, ax


def salvar(fig, nome):
    destino = LIVRO / "figuras" / f"{nome}.svg"
    fig.savefig(destino, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    print(destino)


def cafe():
    linhas = ler("cafe-sul-de-minas.csv")
    anos = [int(l["ano"]) for l in linhas]
    valores = dict(zip(anos, (l["producao_t"] / 1000 for l in linhas)))
    fig, ax = eixos("Produção de café no Sul de Minas, 2000 a 2024", "Mil toneladas")
    ax.plot(anos, list(valores.values()), color=AZUL, linewidth=2, marker="o",
            markersize=6, markeredgecolor="white", markeredgewidth=1)
    for ano, dx, dy, ha in [(2020, 0, 12, "center"), (2021, -9, -6, "right"), (2022, 0, -20, "center")]:
        ax.plot(ano, valores[ano], "o", color=LARANJA, markersize=9,
                markeredgecolor="white", markeredgewidth=1.5)
        ax.annotate(f"{ano}: {valores[ano]:.0f}", (ano, valores[ano]), xytext=(dx, dy),
                    textcoords="offset points", ha=ha, fontweight="bold")
    ax.set_ylim(0, 1050)
    ax.set_yticks(range(0, 751, 250))
    ax.set_xticks(range(2000, 2025, 4))
    salvar(fig, "cafe-sul-de-minas")


def despesa():
    linhas = ler("despesa-varginha.csv")
    anos = [int(l["ano"]) for l in linhas]
    valores = [l["despesa_empenhada_reais"] / 1e9 for l in linhas]
    fig, ax = eixos("Despesa anual declarada pela prefeitura de Varginha", "Bilhões de reais")
    cores = [LARANJA if v > 2 else AZUL for v in valores]
    ax.bar(anos, valores, width=0.55, color=cores)
    for ano, v in zip(anos, valores):
        ax.text(ano, v + 0.15, f"{v:.1f}".replace(".", ","), ha="center", fontsize=11)
    ax.set_ylim(0, 9.4)
    ax.set_yticks(range(0, 9, 2))
    ax.set_xticks(anos)
    salvar(fig, "despesa-varginha")


def amostra():
    """Cidade inventada: 100 mil adultos, 60 mil usam o aplicativo.

    Entre os usuários, 80% estão satisfeitos com o transporte; entre os
    demais, 40%. Na cidade inteira, são 64%.
    """
    sorteio = random.Random(21)
    cidade = [1] * 48000 + [0] * 12000 + [1] * 16000 + [0] * 24000
    usuarios = cidade[:60000]
    real = sum(cidade) / len(cidade) * 100
    pequenas = [sum(sorteio.sample(cidade, 500)) / 5 for _ in range(200)]
    print(f"cidade: {real:.0f}%; usuários: {sum(usuarios) / 600:.0f}%; "
          f"pequenas: de {min(pequenas):.1f}% a {max(pequenas):.1f}%")

    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    ax.set_title("Satisfeitos com o transporte, segundo cada pesquisa", loc="left",
                 fontsize=13.5, fontweight="bold", pad=30)
    ax.axvline(real, color=APOIO, linewidth=1.5, dashes=(4, 3))
    ax.text(real, 2.62, f"valor verdadeiro: {real:.0f}%", ha="center", color=APOIO, fontsize=11)
    ax.plot(pequenas, [0.8 + sorteio.random() * 0.9 for _ in pequenas], "o", color=AZUL,
            alpha=0.45, markersize=6, markeredgewidth=0)
    ax.plot(80, 0.15, "o", color=LARANJA, markersize=12)
    ax.text(78.8, 0.15, "80%", ha="right", va="center", fontweight="bold")
    ax.set_yticks([1.25, 0.15], ["200 pesquisas sorteadas,\n500 pessoas cada",
                                 "1 pesquisa no aplicativo,\n60 mil pessoas"])
    ax.tick_params(axis="y", labelsize=11.5, labelcolor=TEXTO)
    ax.set(xlim=(50, 90), ylim=(-0.3, 2.5), xticks=range(50, 91, 10))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="x", color=GRADE, linewidth=1)
    ax.tick_params(length=0)
    salvar(fig, "amostra-grande")


def ouvir(semente, pessoas=1000):
    """A simulação da seção 2.1. Se mudar aqui, mude lá também."""
    random.seed(semente)
    ouvidas = [1, 1, 1, 1, 1]
    for _ in range(pessoas):
        escolhida = random.choices(range(5), weights=ouvidas)[0]
        ouvidas[escolhida] += 1
    return ouvidas


def musicas():
    fig, paineis = plt.subplots(1, 4, figsize=(8.4, 3), sharey=True)
    for mundo, ax in enumerate(paineis, start=1):
        ouvidas = ouvir(mundo)
        print("mundo", mundo, ouvidas)
        maior = max(ouvidas)
        ax.bar(list("ABCDE"), ouvidas, width=0.65, color=[LARANJA if v == maior else AZUL for v in ouvidas])
        ax.set_title(f"Mundo {mundo}", loc="left", fontsize=12, fontweight="bold")
        ax.grid(axis="y", color=GRADE, linewidth=1)
        ax.set_yticks(range(0, 601, 200))
        ax.tick_params(length=0)
        ax.tick_params(axis="x", labelcolor=TEXTO)
    paineis[0].set_ylabel("Vezes que a música tocou", fontsize=11)
    fig.tight_layout()
    salvar(fig, "mundos-musicais")


def venn():
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    circulos = [((-1, 0.62), "#4f8fd0"), ((1, 0.62), "#e58a4e"), ((0, -1.05), "#58ab8b")]
    for centro, cor in circulos:
        ax.add_patch(plt.Circle(centro, 1.75, facecolor=cor, alpha=0.32, edgecolor="none"))
        ax.add_patch(plt.Circle(centro, 1.75, facecolor="none", edgecolor=cor, linewidth=1.5))
    textos = [(-1.75, 1.15, "Habilidades\nde programação", 12.5, "bold"),
              (1.75, 1.15, "Matemática\ne estatística", 12.5, "bold"),
              (0, -2.0, "Conhecimento\ndo assunto", 12.5, "bold"),
              (0, 1.35, "Aprendizado\nde máquina", 10, "normal"),
              (-1.2, -0.55, "Zona\nde perigo", 11, "normal"),
              (1.2, -0.55, "Pesquisa\ntradicional", 11, "normal"),
              (0, 0.08, "Ciência\nde dados", 13, "bold")]
    for x, y, texto, tamanho, peso in textos:
        ax.text(x, y, texto, ha="center", va="center", fontsize=tamanho, fontweight=peso, linespacing=1.25)
    ax.set(xlim=(-2.9, 2.9), ylim=(-2.95, 2.5), aspect="equal")
    ax.axis("off")
    salvar(fig, "venn-conway")


def emprego():
    linhas = ler("emprego-carmo-da-cachoeira.csv")
    meses = range(1, 13)
    media = {campo: [sum(l[campo] for l in linhas if l["mes"] == m) / 5 for m in meses]
             for campo in ("admissoes", "desligamentos")}
    print({c: [round(v) for v in vs] for c, vs in media.items()})
    fig, ax = eixos("Contratar em maio, demitir em agosto", "Vínculos com carteira por mês, média de 2021 a 2025")
    for campo, cor, nome, mes, dy in [("admissoes", AZUL, "Admissões", 5.5, 16),
                                     ("desligamentos", LARANJA, "Desligamentos", 8.6, 14)]:
        ax.plot(meses, media[campo], color=cor, linewidth=2.4, marker="o", markersize=6,
                markeredgecolor="white", markeredgewidth=1)
        ax.annotate(nome, (mes, max(media[campo])), xytext=(0, dy), textcoords="offset points",
                    ha="center" if campo == "admissoes" else "left", fontweight="bold", color=cor)
    ax.set_ylim(0, 340)
    ax.set_yticks(range(0, 301, 100))
    ax.set_xticks(list(meses), ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"])
    salvar(fig, "emprego-carmo")


if __name__ == "__main__":  # os scripts dos outros capítulos importam as funções daqui
    cafe()
    despesa()
    amostra()
    musicas()
    venn()
    emprego()
