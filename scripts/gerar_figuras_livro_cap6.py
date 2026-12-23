"""Gera a figura do capítulo 6 do livro (duas fontes de salário para o mesmo cargo).

Uso: python3 scripts/gerar_figuras_livro_cap6.py
Os valores estão nas fontes da seção 6.1 (Portal Salário, com dados do Novo
CAGED, consultado em dezembro de 2026; Guia Salarial 2026 da Robert Half).
"""
from gerar_figuras_livro import AZUL, LARANJA, TEXTO, eixos, salvar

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


if __name__ == "__main__":
    salarios()
