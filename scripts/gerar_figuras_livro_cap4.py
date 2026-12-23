"""Gera as figuras do capítulo 4 do livro.

Uso: python3 scripts/gerar_figuras_livro_cap4.py
Precisa de matplotlib. A rede de caronas é inventada e é a mesma do código da
seção 4.5; as porcentagens de lembrança são de Roediger e Karpicke (2006).
"""
import random

from gerar_figuras_livro import APOIO, AZUL, CINZA, LARANJA, TEXTO, eixos, plt, salvar


def fatias():
    nomes = ["Alfenas", "Itajubá", "Lavras", "Passos", "Varginha"]
    fig, ax = plt.subplots(figsize=(8.4, 2.5))
    for i, nome in enumerate(nomes):
        dentro = 1 <= i <= 2
        ax.add_patch(plt.Rectangle((i, 0), 1, 0.8, facecolor="#dbe8f7" if dentro else "white", edgecolor=AZUL, linewidth=1.8))
        ax.text(i + 0.5, 0.4, nome, ha="center", va="center", fontsize=13, fontweight="bold")
        ax.text(i + 0.5, 1.0, str(i), ha="center", fontsize=13, color=AZUL)
        ax.text(i + 0.5, -0.32, str(i - 5), ha="center", fontsize=13, color=APOIO)
    ax.text(-0.12, 1.0, "posição", ha="right", color=AZUL, fontsize=11)
    ax.text(-0.12, -0.32, "do fim para o começo", ha="right", color=APOIO, fontsize=11)
    ax.text(2, -0.75, "cidades[1:3] pega as posições 1 e 2", ha="center", color=LARANJA, fontweight="bold", fontsize=12)
    ax.set(xlim=(-1.9, 5.1), ylim=(-0.9, 1.25))
    ax.axis("off")
    salvar(fig, "posicoes-da-lista")


PARES = [("Ana", "Bia"), ("Ana", "Caio"), ("Ana", "Davi"), ("Bia", "Caio"), ("Caio", "Davi"), ("Davi", "Elisa"),
         ("Elisa", "Fábio"), ("Fábio", "Gabi"), ("Fábio", "Hugo"), ("Fábio", "Iara"), ("Gabi", "Hugo"),
         ("Hugo", "Iara"), ("Iara", "João")]
LUGAR = {"Ana": (0.9, 1.9), "Bia": (0, 1), "Caio": (0.9, 0), "Davi": (1.9, 0.95), "Elisa": (3.3, 0.95), "Fábio": (4.7, 0.95),
         "Gabi": (5.4, 2), "Hugo": (6.5, 1.2), "Iara": (5.6, 0), "João": (7.4, 0)}


def rede():
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    for a, b in PARES:
        ax.plot(*zip(LUGAR[a], LUGAR[b]), color=CINZA, linewidth=2, zorder=1)
    for nome, (x, y) in LUGAR.items():
        n = sum(nome in p for p in PARES)
        ax.plot(x, y, "o", markersize=22 + 6 * n, color=LARANJA if nome == "Elisa" else AZUL, markeredgecolor="white", markeredgewidth=2)
        ax.text(x, y, nome, ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
    ax.set(xlim=(-0.6, 8), ylim=(-0.55, 2.55))
    ax.axis("off")
    salvar(fig, "rede-de-caronas")


def moedas():
    fig, ax = eixos("Proporção de caras em cinco sequências de lançamentos", "Porcentagem acumulada")
    for semente in range(1, 6):
        r, caras, linha = random.Random(semente), 0, []
        for i in range(1, 2001):
            caras += r.random() < 0.5
            linha.append(100 * caras / i)
        ax.plot(range(1, 2001), linha, color=AZUL, alpha=0.6, linewidth=1.4)
        print(semente, "após 10:", linha[9], "após 2000:", round(linha[-1], 1))
    ax.axhline(50, color=LARANJA, linewidth=1.6)
    ax.set_xscale("log")
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1.000"])
    ax.minorticks_off()
    ax.set(xlabel="Número de lançamentos", ylim=(0, 100), yticks=range(0, 101, 25), xlim=(1, 2000))
    salvar(fig, "moedas")


def lembranca():
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    ax.set_title("Quanto do texto os estudantes lembraram", loc="left", fontsize=13.5, fontweight="bold", pad=12)
    for nome, valores, cor in (("só releram", (81, 40), CINZA), ("tentaram lembrar", (75, 61), LARANJA)):
        ax.plot((0, 1), valores, color=cor, linewidth=3, marker="o", markersize=9)
        ax.text(-0.04, valores[0], f"{valores[0]}%", ha="right", va="center", fontweight="bold")
        ax.text(1.04, valores[1], f"{valores[1]}%  {nome}", ha="left", va="center", fontweight="bold",
                color=LARANJA if cor == LARANJA else APOIO)
    ax.set(xlim=(-0.25, 1.65), ylim=(25, 92), yticks=[])
    ax.set_xticks([0, 1], ["5 minutos depois", "1 semana depois"])
    ax.tick_params(length=0, labelcolor=TEXTO, labelsize=12)
    salvar(fig, "reler-ou-lembrar")


if __name__ == "__main__":
    fatias()
    rede()
    moedas()
    lembranca()
