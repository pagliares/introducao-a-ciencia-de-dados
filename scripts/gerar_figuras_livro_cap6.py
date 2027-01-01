"""Gera as figuras do capítulo 6 do livro.

Seção 6.1: duas-fontes-de-salario.svg, duas fontes de salário para o mesmo cargo.
Seção 6.2: curriculos-com-estagio.svg, convites para entrevista em cada cem currículos.

Uso: python3 scripts/gerar_figuras_livro_cap6.py
Os valores estão nas fontes da seção 6.1 (Portal Salário, com dados do Novo
CAGED, consultado em dezembro de 2026; Guia Salarial 2026 da Robert Half) e da seção
6.2 (Nunley e outros, 2016, tabela 2: 16,1% e 18,4% de convites).
"""
import matplotlib.pyplot as plt

from gerar_figuras_livro import APOIO, AZUL, GRADE, LARANJA, TEXTO, eixos, salvar

FONTES = [("Contratados e demitidos\ncom carteira (CAGED)", (5386, 9323, 13830), AZUL),
          ("Guia de uma empresa\nde recrutamento", (14700, 19100, 24600), LARANJA)]


def salarios():
    fig, ax = eixos("Quanto ganha um cientista de dados?", "Salário mensal em mil reais: 25%, 50% e 75%")
    fig.set_size_inches(8.4, 2.9)
    for y, (nome, valores, cor) in zip((1, 0), FONTES):
        mil = [v / 1000 for v in valores]
        ax.plot((mil[0], mil[2]), (y, y), color=cor, linewidth=9, alpha=0.3, solid_capstyle="round")
        ax.plot(mil, [y] * 3, "o", color=cor, markersize=9)
        for v in mil:
            ax.text(v, y + 0.17, f"{v:.1f}".replace(".", ","), ha="center", color=cor, fontweight="bold")
    ax.set(yticks=(1, 0), xlim=(0, 27), ylim=(-0.4, 1.5))
    ax.set_yticklabels([nome for nome, _, _ in FONTES], color=TEXTO)
    ax.grid(axis="y", visible=False)
    salvar(fig, "duas-fontes-de-salario")


def curriculos():
    fig, quadros = plt.subplots(1, 2, figsize=(8.4, 4.4))
    for ax, nome, convites, cor in zip(quadros, ("Sem estágio", "Com estágio"), (16, 18), (AZUL, LARANJA)):
        for i in range(100):
            ax.plot(i % 10, -(i // 10), "o", markersize=12, color=cor if i < convites else GRADE)
        ax.set_title(f"{nome}: {convites} convites", loc="left", fontsize=13.5, fontweight="bold", color=cor)
        ax.text(0, -0.04, "em cada cem currículos", transform=ax.transAxes, color=APOIO, fontsize=11)
        ax.set(xlim=(-0.6, 9.6), ylim=(-9.6, 0.6), xticks=(), yticks=(), aspect="equal")
        ax.spines["bottom"].set_visible(False)
    salvar(fig, "curriculos-com-estagio")


if __name__ == "__main__":
    salarios()
    curriculos()
