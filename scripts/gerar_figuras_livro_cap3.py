"""Gera os dados e as figuras do capítulo 3 do livro.

Uso: python3 scripts/gerar_figuras_livro_cap3.py [pasta-dados-visualizacao]
Precisa de matplotlib.

Com o argumento (a pasta dados/ do repositório pagliares/visualizacao-de-dados),
refaz antes os recortes em livro/dados/:
- obitos-por-idade-2020.csv: SIM, óbitos de residentes no Sul/Sudoeste de Minas.
- municipios-sul-de-minas.csv: IBGE (Censo 2022, PIB 2022, PAM 2024, malha). A
  posição é o centro geométrico do município. Município sem produção de café
  informada em 2024 fica com zero.
O arquivo restaurante-inventado.csv é uma simulação, sem nenhum dado real.
"""
import csv
import json
import math
import random
import sys
from collections import Counter
from statistics import correlation, linear_regression, mean, median, stdev

from gerar_figuras_livro import (APOIO, AZUL, CINZA, GRADE, LARANJA, LIVRO, TEXTO,
                                 eixos, ler, plt, salvar)

VERDE = "#2e8b6f"
DADOS = LIVRO / "dados"


def gravar(nome, linhas):
    with open(DADOS / nome, "w", encoding="utf-8", newline="") as f:
        saida = csv.DictWriter(f, fieldnames=list(linhas[0]), lineterminator="\n")
        saida.writeheader()
        saida.writerows(linhas)


def abrir(caminho):
    with open(caminho, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------- Recortes ----------
def centro(geometria):
    """Centro geométrico do maior polígono do município."""
    partes = geometria["coordinates"]
    if geometria["type"] == "Polygon":
        partes = [partes]
    anel = max((p[0] for p in partes), key=len)
    area = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(anel, anel[1:]):
        c = x0 * y1 - x1 * y0
        area, cx, cy = area + c, cx + (x0 + x1) * c, cy + (y0 + y1) * c
    return round(cx / (3 * area), 3), round(cy / (3 * area), 3)


def recortar(origem):
    idades = Counter(int(l["idade_anos"]) for l in abrir(f"{origem}/obitos_sul_de_minas_2020.csv"))
    gravar("obitos-por-idade-2020.csv", [{"idade": i, "obitos": idades[i]} for i in range(max(idades) + 1)])
    cafe = {l["cod_ibge"]: l for l in abrir(f"{origem}/cafe_sul_de_minas_2000_2024.csv") if l["ano"] == "2024"}
    with open(f"{origem}/malha_sul_de_minas.geojson", encoding="utf-8") as f:
        centros = {m["properties"]["codarea"]: centro(m["geometry"]) for m in json.load(f)["features"]}
    linhas = []
    for l in abrir(f"{origem}/indicadores_sul_de_minas.csv"):
        c, (lon, lat) = cafe[l["cod_ibge"]], centros[l["cod_ibge"]]
        linhas.append({"municipio": l["municipio"], "populacao": l["populacao_2022"], "area_km2": l["area_km2"],
                       "pib_per_capita_reais": l["pib_per_capita_2022_reais"],
                       "cafe_area_ha": int(float(c["area_colhida_ha"] or 0)),
                       "cafe_producao_t": int(float(c["quantidade_t"] or 0)), "longitude": lon, "latitude": lat})
    gravar("municipios-sul-de-minas.csv", linhas)


def municipios():
    linhas = abrir(DADOS / "municipios-sul-de-minas.csv")
    for l in linhas:
        for campo in l:
            if campo != "municipio":
                l[campo] = float(l[campo])
        l["parte_cafe"] = l["cafe_area_ha"] / l["area_km2"]  # ha/km² é o mesmo que %
    return linhas


# ---------- 3.1 ----------
COMPETENCIAS = ["Matemática", "Estatística", "Programação", "Conhecimento\ndo assunto", "Comunicação", "Visualização"]
EQUIPE = {"Ana": [4, 5, 2, 1, 3, 3], "Bruno": [3, 2, 5, 1, 2, 2], "Célia": [1, 2, 1, 5, 4, 2]}


def perfis():
    fig, paineis = plt.subplots(1, 4, figsize=(8.6, 3.2), sharey=True)
    equipe = [max(notas) for notas in zip(*EQUIPE.values())]
    for ax, (nome, notas) in zip(paineis, [*EQUIPE.items(), ("Os três juntos", equipe)]):
        ax.barh(COMPETENCIAS, notas, color=LARANJA if nome.startswith("Os") else AZUL, height=0.62)
        ax.set_title(nome, loc="left", fontsize=12, fontweight="bold")
        ax.set(xlim=(0, 5), xticks=range(0, 6))
        ax.grid(axis="x", color=GRADE)
        ax.tick_params(length=0)
        ax.tick_params(axis="y", labelcolor=TEXTO, labelsize=10.5)
    paineis[0].invert_yaxis()
    fig.tight_layout()
    salvar(fig, "perfis-equipe")


# ---------- 3.2 ----------
def idades():
    return [int(l["idade"]) for l in ler("obitos-por-idade-2020.csv") for _ in range(int(l["obitos"]))]


def amostras():
    todas = idades()
    real = mean(todas)
    sorteio = random.Random(7)
    print(f"óbitos: {len(todas)}; média {real:.2f}; mediana {median(todas)}; desvio {stdev(todas):.1f}; "
          f"menos de 60: {sum(i < 60 for i in todas)}")
    fig, paineis = plt.subplots(3, 1, figsize=(8.4, 5.2), sharex=True, sharey=True)
    for ax, n in zip(paineis, (25, 100, 400)):
        medias = [mean(sorteio.sample(todas, n)) for _ in range(1000)]
        ordem = sorted(medias)
        print(f"n={n}: 95% entre {ordem[25]:.1f} e {ordem[974]:.1f}")
        ax.hist(medias, bins=[56 + 0.5 * k for k in range(53)], color=AZUL, alpha=0.85)
        ax.axvline(real, color=LARANJA, linewidth=2)
        ax.set_title(f"Amostras de {n} registros", loc="left", fontsize=11.5, fontweight="bold")
        ax.set_yticks([])
        ax.tick_params(length=0)
    paineis[0].text(real + 0.4, 190, "média de todos: 68,7", color=LARANJA, fontweight="bold", fontsize=11, va="top")
    paineis[-1].set_xlabel("Média da idade em cada amostra, em anos")
    fig.tight_layout()
    salvar(fig, "medias-de-amostras")


# ---------- 3.3 ----------
def distribuicoes():
    todas, lista = idades(), municipios()
    pop = [l["populacao"] / 1000 for l in lista]
    print(f"população: média {mean(pop):.1f} mil, mediana {median(pop):.1f} mil, "
          f"abaixo da média: {sum(p < mean(pop) for p in pop)}")
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.6, 3.6))
    a.hist(todas, bins=range(0, 116, 5), color=AZUL, edgecolor="white", linewidth=0.8)
    a.set_title("Idade ao morrer, 2020", loc="left", fontsize=12.5, fontweight="bold")
    a.set(xlabel="Anos", ylabel="Óbitos", xticks=range(0, 101, 20))
    b.hist(pop, bins=range(0, 171, 5), color=AZUL, edgecolor="white", linewidth=0.8)
    b.set_title("População dos municípios, 2022", loc="left", fontsize=12.5, fontweight="bold")
    b.set(xlabel="Mil habitantes", ylabel="Municípios", xticks=range(0, 161, 40))
    for ax, v in ((a, todas), (b, pop)):
        ax.axvline(mean(v), color=LARANJA, linewidth=2)
        ax.axvline(median(v), color=TEXTO, linewidth=1.6, dashes=(4, 2))
        ax.grid(axis="y", color=GRADE)
        ax.tick_params(length=0)
    b.text(24, 33, "média (linha cheia): 17,8 mil", color=LARANJA, fontweight="bold", fontsize=10)
    b.text(24, 29.5, "mediana (tracejada): 10,4 mil", fontweight="bold", fontsize=10)
    fig.tight_layout()
    salvar(fig, "duas-distribuicoes")


def polinomio(xs, ys, grau):
    """Mínimos quadrados por eliminação de Gauss, com x reduzido para [-1, 1]."""
    lo, hi = min(xs), max(xs)
    u = lambda x: 2 * (x - lo) / (hi - lo) - 1
    n = grau + 1
    m = [[sum(u(x) ** (i + j) for x in xs) for j in range(n)] + [sum(y * u(x) ** i for x, y in zip(xs, ys))]
         for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [a - f * b for a, b in zip(m[r], m[i])]
    coef = [m[i][n] / m[i][i] for i in range(n)]
    return lambda x: sum(c * u(x) ** i for i, c in enumerate(coef))


def sobreajuste():
    """Oito municípios sorteados para ajustar; os outros, da mesma faixa de área, para testar."""
    lista = [(l["cafe_area_ha"] / 1000, l["cafe_producao_t"] / 1000) for l in municipios() if l["cafe_area_ha"] > 0]
    treino = sorted(random.Random(4).sample(lista, 8))
    lo, hi = treino[0][0], treino[-1][0]
    teste = [p for p in lista if p not in treino and lo <= p[0] <= hi]
    fig, paineis = plt.subplots(1, 2, figsize=(8.6, 4), sharey=True)
    for ax, grau, nome in zip(paineis, (1, 7), ("Modelo simples: uma reta", "Modelo que passa por todos")):
        f = polinomio(*zip(*treino), grau)
        erro = lambda pontos: mean(abs(f(x) - y) for x, y in pontos)
        print(f"grau {grau}: erro no ajuste {erro(treino):.2f}, nos {len(teste)} outros {erro(teste):.2f} mil t; treino {treino}")
        xs = [lo + (hi - lo) * k / 400 for k in range(401)]
        ax.plot(*zip(*teste), "o", color=CINZA, markersize=5, label="outros municípios")
        ax.plot(xs, [f(x) for x in xs], color=LARANJA, linewidth=2)
        ax.plot(*zip(*treino), "o", color=AZUL, markersize=8, markeredgecolor="white", label="usados no ajuste")
        ax.set_title(nome, loc="left", fontsize=12.5, fontweight="bold")
        ax.set(xlabel="Área colhida, mil hectares", ylim=(-6, 34))
        ax.grid(axis="y", color=GRADE)
        ax.tick_params(length=0)
    paineis[0].set_ylabel("Produção, mil toneladas")
    paineis[0].legend(frameon=False, loc="upper left", fontsize=10.5)
    fig.tight_layout()
    salvar(fig, "sobreajuste-cafe")


# ---------- 3.4 ----------
def processo():
    fig, ax = plt.subplots(figsize=(8.6, 3.5))
    etapas = [("1. Pergunta", 0, 1), ("2. Coleta", 1, 1), ("3. Limpeza", 2, 1), ("4. Exploração", 3, 1),
              ("5. Modelo", 3, 0), ("6. Decisão", 2, 0), ("7. Uso", 1, 0)]
    for nome, x, y in etapas:
        ax.text(x * 2.3, y * 1.5, nome, ha="center", va="center", fontsize=12.5, fontweight="bold", color="white",
                bbox=dict(boxstyle="round,pad=0.55", facecolor=AZUL, edgecolor="none"))
    seta = lambda a, b, cor=APOIO, curva=0, estilo="-": ax.annotate(
        "", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=cor, linewidth=1.8, linestyle=estilo,
                                            connectionstyle=f"arc3,rad={curva}", shrinkA=0, shrinkB=0))
    for x in range(3):
        seta((x * 2.3 + 0.86, 1.5), (x * 2.3 + 1.42, 1.5))
    seta((6.9, 1.2), (6.9, 0.3))
    for x in (3, 2):
        seta((x * 2.3 - 0.86, 0), (x * 2.3 - 1.42, 0))
    seta((1.6, 0.05), (0, 1.17), LARANJA, -0.35)
    ax.text(0.05, 0.15, "o uso gera dados\ne perguntas novas", color=LARANJA, fontsize=11, ha="center", va="top")
    seta((6.5, 1.83), (2.4, 1.83), LARANJA, 0.28, "--")
    ax.text(4.5, 2.62, "quase sempre é preciso voltar", color=LARANJA, fontsize=11, ha="center")
    ax.set(xlim=(-1.1, 8.1), ylim=(-0.75, 2.95))
    ax.axis("off")
    salvar(fig, "processo-ciclo")


DIAS = ["seg", "ter", "qua", "qui", "sex"]


def restaurante():
    """Simula 16 semanas de um restaurante universitário inventado."""
    sorteio = random.Random(12)
    base = {"seg": 420, "ter": 455, "qua": 460, "qui": 430, "sex": 300}
    linhas = []
    for semana in range(1, 17):
        for d in DIAS:
            prova = semana in (7, 8, 14, 15)
            n = round(base[d] * (1.15 if prova else 1) + sorteio.gauss(0, 18))
            linhas.append({"semana": semana, "dia": d, "semana_de_prova": "sim" if prova else "nao", "refeicoes": n})
    linhas[23]["refeicoes"] = 0          # feriado: quinta da semana 5
    linhas[46]["refeicoes"] *= 10        # erro de digitação: terça da semana 10
    gravar("restaurante-inventado.csv", linhas)
    print("com defeitos:", linhas[23], linhas[46], "média", round(mean(l["refeicoes"] for l in linhas[:60]), 1))

    fig, ax = eixos("Refeições servidas por dia, depois da limpeza", "16 semanas de um restaurante inventado")
    limpas = [dict(l, x=i) for i, l in enumerate(linhas) if i != 23]
    limpas[45]["refeicoes"] //= 10
    ax.plot([l["x"] for l in limpas], [l["refeicoes"] for l in limpas], color=CINZA, linewidth=1.2)
    for sexta, cor, nome in ((False, AZUL, "segunda a quinta"), (True, LARANJA, "sexta")):
        p = [l for l in limpas if (l["dia"] == "sex") == sexta]
        ax.plot([l["x"] for l in p], [l["refeicoes"] for l in p], "o", color=cor, markersize=6,
                markeredgecolor="white", markeredgewidth=0.8, label=nome)
    for a, b in ((30, 40), (65, 75)):
        ax.axvspan(a - 0.5, b - 0.5, color="#fff3d6", zorder=0)
        ax.text((a + b) / 2 - 0.5, 592, "provas", ha="center", fontsize=10.5, color=APOIO)
    ax.set(ylim=(200, 625), xticks=[5 * s + 2 for s in range(0, 16, 3)])
    ax.set_xticklabels([f"semana {s + 1}" for s in range(0, 16, 3)])
    ax.legend(frameon=False, ncol=2, loc="lower left", fontsize=11)
    salvar(fig, "restaurante")

    treino, teste = [l for l in limpas if l["semana"] <= 12], [l for l in limpas if l["semana"] > 12]
    geral = mean(l["refeicoes"] for l in treino)
    normais = {d: mean(l["refeicoes"] for l in treino if l["dia"] == d and l["semana_de_prova"] == "nao") for d in DIAS}
    por_dia = {d: mean(l["refeicoes"] for l in treino if l["dia"] == d) for d in DIAS}
    fator = mean(l["refeicoes"] / normais[l["dia"]] for l in treino if l["semana_de_prova"] == "sim")
    modelos = {"média geral": lambda l: geral, "média do dia": lambda l: por_dia[l["dia"]],
               "dia e prova": lambda l: normais[l["dia"]] * (fator if l["semana_de_prova"] == "sim" else 1)}
    print("geral", round(geral), {d: round(v) for d, v in por_dia.items()}, {d: round(v) for d, v in normais.items()}, "fator", round(fator, 3))
    for nome, f in modelos.items():
        print(nome, "erro médio nas semanas 13 a 16:", round(mean(abs(f(l) - l["refeicoes"]) for l in teste), 1))
    print("semana 13:", [l["refeicoes"] for l in teste[:5]])


# ---------- 3.5 ----------
def reta():
    lista = [l for l in municipios() if l["cafe_area_ha"] > 0]
    x, y = [l["cafe_area_ha"] for l in lista], [l["cafe_producao_t"] for l in lista]
    a, b = linear_regression(x, y)
    print(f"reta: {len(lista)} municípios, inclinação {a:.3f}, intercepto {b:.1f}, r {correlation(x, y):.3f}")
    fig, ax = eixos("Área de café e produção em 120 municípios, 2024", "Produção, mil toneladas")
    ax.plot([v / 1000 for v in x], [v / 1000 for v in y], "o", color=AZUL, alpha=0.65, markersize=6, markeredgewidth=0)
    ax.plot([0, 19.5], [b / 1000, (a * 19500 + b) / 1000], color=LARANJA, linewidth=2.2)
    for nome, dx, ha in (("Ibiraci", -9, "right"), ("Três Pontas", 9, "left")):
        l = next(l for l in lista if l["municipio"] == nome)
        p = (l["cafe_area_ha"] / 1000, l["cafe_producao_t"] / 1000)
        ax.annotate(nome, p, xytext=(dx, -4), textcoords="offset points", ha=ha, fontweight="bold")
        print(nome, l["cafe_area_ha"], l["cafe_producao_t"], "previsto", round(a * l["cafe_area_ha"] + b))
    ax.set(xlabel="Área colhida, mil hectares", ylim=(0, 34), xlim=(-0.3, 20.5))
    salvar(fig, "reta-cafe")


def distancia(a, b):
    """Distância aproximada em km; na latitude da região, 1 grau de longitude tem cerca de 103 km."""
    return math.hypot((a["longitude"] - b["longitude"]) * 103, (a["latitude"] - b["latitude"]) * 111)


def vizinhos():
    lista = municipios()
    for l in lista:
        l["cafeeiro"] = l["parte_cafe"] >= 10
        l["ordem"] = sorted((o for o in lista if o is not l), key=lambda o: distancia(l, o))
    voto = lambda l, k: sum(o["cafeeiro"] for o in l["ordem"][:k]) > k / 2
    print("cafeeiros:", sum(l["cafeeiro"] for l in lista))
    for k in (1, 3, 5, 15, 45, 75, 145):
        print(f"k={k}: acertos {sum(voto(l, k) == l['cafeeiro'] for l in lista)} de {len(lista)}")
    alvo = next(l for l in lista if l["municipio"] == "Varginha")
    print("Varginha", round(alvo["parte_cafe"], 1),
          [(o["municipio"], round(distancia(alvo, o)), round(o["parte_cafe"], 1)) for o in alvo["ordem"][:5]])
    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    for sim, cor, nome in ((False, CINZA, "menos de 10% da área com café"), (True, AZUL, "10% ou mais")):
        p = [l for l in lista if l["cafeeiro"] == sim and l is not alvo]
        ax.plot([l["longitude"] for l in p], [l["latitude"] for l in p], "o", color=cor, markersize=8,
                markeredgecolor="white", label=nome)
    for o in alvo["ordem"][:3]:
        ax.plot([alvo["longitude"], o["longitude"]], [alvo["latitude"], o["latitude"]], color=LARANJA, linewidth=2, zorder=1)
    ax.plot(alvo["longitude"], alvo["latitude"], "o", color=LARANJA, markersize=13, markeredgecolor="white")
    ax.annotate("Varginha: e aqui?", (alvo["longitude"], alvo["latitude"]), xytext=(75, 62), textcoords="offset points",
                color=LARANJA, fontweight="bold", arrowprops=dict(arrowstyle="-", color=LARANJA))
    ax.set_aspect(111 / 103)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines[["bottom"]].set_visible(False)
    ax.set_title("Cada ponto é o centro de um município do Sul de Minas", loc="left", fontsize=13, fontweight="bold")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, -0.09), ncol=2, fontsize=11)
    salvar(fig, "vizinhos-cafe")


def k_medias(pontos, k, semente):
    centros = random.Random(semente).sample(pontos, k)
    while True:
        grupo = [min(range(k), key=lambda j: math.dist(p, centros[j])) for p in pontos]
        novos = [tuple(mean(c) for c in zip(*[p for p, g in zip(pontos, grupo) if g == j])) for j in range(k)]
        if novos == centros:
            return grupo, sum(math.dist(p, centros[g]) ** 2 for p, g in zip(pontos, grupo))
        centros = novos


def grupos():
    lista = municipios()
    x, y = [l["parte_cafe"] for l in lista], [l["pib_per_capita_reais"] / 1000 for l in lista]
    padrao = lambda v: [(i - mean(v)) / stdev(v) for i in v]
    pontos = list(zip(padrao(x), padrao(y)))
    grupo, _ = min((k_medias(pontos, 4, s) for s in range(60)), key=lambda r: r[1])
    cores = [AZUL, LARANJA, VERDE, CINZA]
    fig, ax = eixos("Quatro grupos encontrados pelo k-médias", "PIB por habitante em 2022, mil reais")
    por_tamanho = sorted(range(4), key=lambda j: -grupo.count(j))
    for j, cor in zip(por_tamanho, [CINZA, AZUL, VERDE, LARANJA]):
        dentro = [i for i, g in enumerate(grupo) if g == j]
        print(len(dentro), "café", round(mean(x[i] for i in dentro), 1), "PIB", round(mean(y[i] for i in dentro), 1),
              [lista[i]["municipio"] for i in sorted(dentro, key=lambda i: -lista[i]["populacao"])[:7]])
        ax.plot([x[i] for i in dentro], [min(y[i], 128) for i in dentro], "o", color=cor, markersize=7, markeredgecolor="white")
    ax.annotate("Extrema: 327 mil\n(fora da escala)", (0, 128), xytext=(12, -8), textcoords="offset points",
                color=LARANJA, fontweight="bold", va="center")
    ax.set(xlabel="Parte do território com café colhido em 2024, %", ylim=(0, 137), yticks=range(0, 121, 40))
    salvar(fig, "grupos-municipios")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        recortar(sys.argv[1])
    perfis()
    amostras()
    distribuicoes()
    sobreajuste()
    processo()
    restaurante()
    reta()
    vizinhos()
    grupos()
