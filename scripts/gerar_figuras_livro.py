"""Gera as figuras da seção 1.1 do livro, em SVG, a partir de livro/dados/.

1. livro/figuras/cafe-sul-de-minas.svg: produção de café, 2000 a 2024.
2. livro/figuras/despesa-varginha.svg: despesa declarada por Varginha, 2015 a 2024.

Os dois CSV são recortes dos arquivos do site de Visualização de Dados
(pasta dados/ do repositório pagliares/visualizacao-de-dados), que descreve
as fontes: IBGE (SIDRA 1613) e Tesouro Nacional (SICONFI, DCA Anexo I-E).

Uso: python3 scripts/gerar_figuras_livro.py
Precisa de matplotlib.
"""
import csv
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


cafe()
despesa()
