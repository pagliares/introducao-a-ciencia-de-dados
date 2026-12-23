"""Gera os dados e as figuras do capítulo 5 do livro.

Uso: python3 scripts/gerar_figuras_livro_cap5.py [pasta-dados-visualizacao]
Precisa de matplotlib e de curl (só para refazer os recortes).

Com o argumento (a pasta dados/ do repositório pagliares/visualizacao-de-dados),
refaz antes os recortes em livro/dados/:
- exportacao-cafe-mg-mensal.csv: MDIC, API do Comex Stat, posição 0901, Minas
  Gerais, de janeiro de 2000 a dezembro de 2025.
- mortalidade-por-idade-2020.csv: óbitos do SIM 2020 e população do Censo 2022
  (IBGE, SIDRA 9514), por município do Sul/Sudoeste de Minas, em duas faixas.
- divisas-sul-de-minas.csv: pares de municípios que fazem divisa (IBGE, malha).
- despesa-total-municipios.csv: soma das despesas por função (SICONFI) por
  município e ano.
"""
import json
import math
import random
import subprocess
import sys
from collections import Counter, defaultdict
from statistics import mean, stdev

from gerar_figuras_livro import APOIO, AZUL, CINZA, GRADE, LARANJA, TEXTO, eixos, plt, salvar
from gerar_figuras_livro_cap3 import DADOS, abrir, gravar, municipios


# ---------- Recortes ----------
def baixar(url, corpo=None):
    extra = ["-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(corpo)] if corpo else []
    return json.loads(subprocess.run(["curl", "-sSfg", url, *extra], capture_output=True, text=True, check=True).stdout)


def recortar(origem):
    corpo = {"flow": "export", "monthDetail": True, "period": {"from": "2000-01", "to": "2025-12"},
             "filters": [{"filter": "heading", "values": ["0901"]}, {"filter": "state", "values": [33]}],
             "details": ["heading"], "metrics": ["metricFOB", "metricKG"]}
    lista = baixar("https://api-comexstat.mdic.gov.br/general?language=pt", corpo)["data"]["list"]
    gravar("exportacao-cafe-mg-mensal.csv", sorted(
        ({"ano": int(l["year"]), "mes": int(l["monthNumber"]), "peso_kg": int(l["metricKG"]),
          "valor_dolares": int(l["metricFOB"])} for l in lista), key=lambda l: (l["ano"], l["mes"])))

    faixas = [93070, 93084, *range(93085, 93099), 49108, 49109, 60040, 60041, 6653]
    url = ("https://servicodados.ibge.gov.br/api/v3/agregados/9514/periodos/2022/variaveis/93?localidades=N6[N8[3110]]"
           f"&classificacao=2[6794]|286[113635]|287[{','.join(map(str, faixas))}]")
    pop = defaultdict(lambda: [0, 0])
    for r in baixar(url)[0]["resultados"]:
        nome = next(iter(r["classificacoes"][2]["categoria"].values()))
        inicio = int(nome.split()[0])
        for s in r["series"]:
            v = s["serie"]["2022"]
            pop[s["localidade"]["id"]][inicio >= 60] += int(v) if v.isdigit() else 0
    mortes, nomes = defaultdict(lambda: [0, 0]), {}
    for l in abrir(f"{origem}/obitos_sul_de_minas_2020.csv"):
        mortes[l["cod_ibge_residencia"]][int(l["idade_anos"]) >= 60] += 1
        nomes[l["cod_ibge_residencia"]] = l["municipio_residencia"]
    gravar("mortalidade-por-idade-2020.csv", [
        {"municipio": nomes[c], "pop_menos_60": pop[c][0], "pop_60_mais": pop[c][1],
         "obitos_menos_60": mortes[c][0], "obitos_60_mais": mortes[c][1]} for c in sorted(nomes)])

    gravar("divisas-sul-de-minas.csv", [{"municipio_a": l["municipio_a"], "municipio_b": l["municipio_b"]}
                                        for l in abrir(f"{origem}/vizinhanca_sul_de_minas.csv")])
    linhas = abrir(f"{origem}/despesas_funcao_sul_de_minas_2015_2024.csv")
    campo = next(c for c in linhas[0] if "despesa" in c)
    total = defaultdict(float)
    for l in linhas:
        total[l["municipio"], int(l["ano"])] += float(l[campo] or 0)
    gravar("despesa-total-municipios.csv", [{"municipio": m, "ano": a, "despesa_reais": round(v, 2)}
                                            for (m, a), v in sorted(total.items())])


# ---------- 5.2 ----------
def precos():
    linhas = abrir(DADOS / "exportacao-cafe-mg-mensal.csv")
    return [(int(l["ano"]) + (int(l["mes"]) - 1) / 12, int(l["valor_dolares"]) / int(l["peso_kg"]) * 60) for l in linhas]


def cafe_no_tempo():
    serie = precos()
    x, p = [t for t, _ in serie], [v for _, v in serie]
    muda = [100 * (b / a - 1) for a, b in zip(p, p[1:])]
    fig, (a, b) = plt.subplots(2, 1, figsize=(8.4, 5.4), sharex=True, height_ratios=[1.5, 1])
    a.plot(x, p, color=AZUL, linewidth=2)
    a.set_title("Preço médio da saca exportada por Minas Gerais, dólares", loc="left", fontsize=12.5, fontweight="bold")
    a.set(ylim=(0, 500), yticks=range(0, 501, 100))
    b.bar(x[1:], muda, width=0.07, color=[AZUL if m >= 0 else LARANJA for m in muda])
    b.set_title("Mudança em relação ao mês anterior, %", loc="left", fontsize=12.5, fontweight="bold")
    b.set(ylim=(-12, 20), yticks=(-10, 0, 10, 20), xticks=range(2000, 2027, 5))
    for ax in (a, b):
        ax.grid(axis="y", color=GRADE)
        ax.tick_params(length=0)
    fig.tight_layout()
    salvar(fig, "preco-cafe")
    for ano in (2017, 2024, 2025):
        i = [k for k, t in enumerate(x) if int(t) == ano]
        m = [muda[k - 1] for k in i]
        print(ano, f"média das mudanças {mean(m):.1f}%, desvio {stdev(m):.1f}")
    print("jan/2025", round(p[-12]), "dez/2025", round(p[-1]), "menor", min(serie, key=lambda s: s[1]))
    previsoes = {"mês anterior": lambda i: p[i - 1], "média dos 3 anteriores": lambda i: mean(p[i - 3:i]),
                 "média dos 12 anteriores": lambda i: mean(p[i - 12:i]), "mesmo mês do ano anterior": lambda i: p[i - 12],
                 "VAZAMENTO: média com o mês seguinte": lambda i: mean(p[i - 1:i + 2])}
    for nome, f in previsoes.items():
        print(nome, f"{mean(100 * abs(f(i) / p[i] - 1) for i in range(12, len(p) - 1)):.1f}%")


# ---------- 5.4 ----------
def eixo_cortado():
    linhas = {int(l["ano"]): float(l["producao_t"]) / 1000 for l in abrir(DADOS / "cafe-sul-de-minas.csv")}
    anos = [2022, 2023, 2024]
    v = [linhas[a] for a in anos]
    print("café", v)
    fig, paineis = plt.subplots(1, 2, figsize=(8.4, 3.3))
    for ax, base, nome in zip(paineis, (500, 0), ("Eixo a partir de 500", "Eixo a partir de zero")):
        ax.bar([str(a) for a in anos], v, color=LARANJA if base else AZUL, width=0.55)
        ax.set_title(nome, loc="left", fontsize=12.5, fontweight="bold")
        ax.set_ylim(base, 740 if base else 800)
        ax.grid(axis="y", color=GRADE)
        ax.tick_params(length=0)
    paineis[0].set_ylabel("Mil toneladas")
    fig.tight_layout()
    salvar(fig, "eixo-cortado")


def saltos():
    total = {(l["municipio"], int(l["ano"])): float(l["despesa_reais"]) for l in abrir(DADOS / "despesa-total-municipios.csv")}
    razoes = [(v / total[m, a - 1], m, a) for (m, a), v in total.items() if total.get((m, a - 1), 0) > 0]
    print("pares", len(razoes), "maiores", [(round(r, 2), m, a) for r, m, a in sorted(razoes, reverse=True)[:12]])
    for k in (1.3, 1.5, 2, 3, 10):
        print(f"razão acima de {k}: {sum(r > k for r, _, _ in razoes)}")
    fig, ax = eixos("Despesa do ano dividida pela do ano anterior", "Cada ponto é um município num ano, de 2016 a 2024")
    r = random.Random(3)
    ax.plot([a + r.uniform(-0.28, 0.28) for _, _, a in razoes], [q for q, _, _ in razoes], "o", color=AZUL, alpha=0.3, markersize=4, markeredgewidth=0)
    q = next(q for q, m, a in razoes if m == "Varginha" and a == 2022)
    ax.plot(2022, q, "o", color=LARANJA, markersize=9)
    ax.annotate(f"Varginha, 2022: {q:.0f} vezes", (2022, q), xytext=(-10, -4), textcoords="offset points", ha="right", color=LARANJA, fontweight="bold")
    ax.set(xticks=range(2016, 2025), ylim=(0, 15.5), yticks=(0, 1, 5, 10, 15))
    salvar(fig, "saltos-despesa")


# ---------- 5.5 ----------
def rede():
    pares = [(l["municipio_a"], l["municipio_b"]) for l in abrir(DADOS / "divisas-sul-de-minas.csv")]
    viz = defaultdict(list)
    for a, b in pares:
        viz[a].append(b)
        viz[b].append(a)
    passa = Counter()                      # intermediação (algoritmo de Brandes)
    for s in viz:
        ordem, pais, n, dist, fila = [], defaultdict(list), Counter({s: 1}), {s: 0}, [s]
        for v in fila:
            ordem.append(v)
            for w in viz[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    fila.append(w)
                if dist[w] == dist[v] + 1:
                    n[w] += n[v]
                    pais[w].append(v)
        d = Counter()
        for w in reversed(ordem):
            for v in pais[w]:
                d[v] += n[v] / n[w] * (1 + d[w])
            if w != s:
                passa[w] += d[w] / 2
    grau = {m: len(v) for m, v in viz.items()}
    print(len(viz), "nós", len(pares), "arestas; grau médio", round(mean(grau.values()), 1))
    print("grau:", sorted(grau.items(), key=lambda i: -i[1])[:6])
    print("caminhos:", [(m, round(v)) for m, v in passa.most_common(6)], "Varginha", grau["Varginha"], round(passa["Varginha"]),
          [m for m, _ in passa.most_common()].index("Varginha") + 1)
    lugar = {l["municipio"]: (l["longitude"], l["latitude"]) for l in municipios()}
    fig, ax = plt.subplots(figsize=(7.8, 5.6))
    for a, b in pares:
        ax.plot(*zip(lugar[a], lugar[b]), color=CINZA, linewidth=0.9, zorder=1)
    topo = [m for m, _ in passa.most_common(3)]
    for m, (x, y) in lugar.items():
        ax.plot(x, y, "o", markersize=4 + 13 * passa[m] / passa[topo[0]], color=LARANJA if m in topo else AZUL, markeredgecolor="white")
    for m, dx, dy, ha in [(topo[0], 12, 10, "left"), (topo[1], 12, 10, "left"), (topo[2], 12, 10, "left")]:
        ax.annotate(m, lugar[m], xytext=(dx, dy), textcoords="offset points", ha=ha, fontweight="bold", color=LARANJA, fontsize=11,
                    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", pad=1))
    ax.set_aspect(111 / 103)
    ax.axis("off")
    ax.set_title("Quem faz divisa com quem no Sul de Minas", loc="left", fontsize=13, fontweight="bold")
    salvar(fig, "rede-de-divisas")


# ---------- 5.6 ----------
def mortalidade():
    linhas = {l["municipio"]: [int(l[c]) for c in ("pop_menos_60", "pop_60_mais", "obitos_menos_60", "obitos_60_mais")]
              for l in abrir(DADOS / "mortalidade-por-idade-2020.csv")}
    soma = [sum(c) for c in zip(*linhas.values())]
    peso = soma[1] / (soma[0] + soma[1])
    print("região", soma, f"60 ou mais: {100 * peso:.1f}%")
    for m in ("Extrema", "Caxambu", "Três Corações", "Ouro Fino"):
        a, b, c, d = linhas[m]
        j, i = 1000 * c / a, 1000 * d / b
        print(f"{m}: pop {a + b}, óbitos {c + d}, geral {1000 * (c + d) / (a + b):.1f}, menos de 60 {j:.1f}, 60+ {i:.1f}, "
              f"parte 60+ {100 * b / (a + b):.1f}%, padronizada {j * (1 - peso) + i * peso:.1f}")
    a, b = "Três Corações", "Ouro Fino"
    fig, paineis = plt.subplots(1, 3, figsize=(8.4, 3.3))
    taxa = lambda m, k: 1000 * (linhas[m][2] + linhas[m][3]) / (linhas[m][0] + linhas[m][1]) if k == 0 else 1000 * linhas[m][k + 1] / linhas[m][k - 1]
    for k, (ax, nome) in enumerate(zip(paineis, ("Todas as idades", "Menos de 60 anos", "60 anos ou mais"))):
        v = [taxa(a, k), taxa(b, k)]
        ax.bar([a, b], v, color=[AZUL, CINZA], width=0.6)
        for i, x in enumerate(v):
            ax.text(i, x * 1.02, f"{x:.1f}".replace(".", ","), ha="center", va="bottom", fontweight="bold")
        ax.set_title(nome, loc="left", fontsize=12, fontweight="bold")
        ax.set(ylim=(0, max(v) * 1.2), yticks=[])
        ax.tick_params(length=0, labelcolor=TEXTO, labelsize=10.5)
    fig.tight_layout()
    salvar(fig, "simpson-idades")


# ---------- 5.7 ----------
def placar():
    """200 'modelos' que chutam sim ou não, avaliados em 100 casos públicos e em 100 guardados."""
    r = random.Random(2)
    pub = [r.randint(0, 1) for _ in range(100)]
    pri = [r.randint(0, 1) for _ in range(100)]
    notas = [(sum(r.randint(0, 1) == y for y in pub), sum(r.randint(0, 1) == y for y in pri)) for _ in range(200)]
    melhor = max(notas)
    print("melhor no público:", melhor, "média", mean(n for n, _ in notas), "acima de 60 no público:", sum(n >= 60 for n, _ in notas))
    fig, ax = eixos("200 modelos que só chutam", "Acertos em 100 casos guardados até o fim")
    ax.plot([a + r.uniform(-.3, .3) for a, _ in notas], [b + r.uniform(-.3, .3) for _, b in notas], "o", color=AZUL, alpha=0.5, markeredgewidth=0)
    ax.plot(*melhor, "o", color=LARANJA, markersize=11)
    ax.annotate(f"o campeão: {melhor[0]} no placar,\n{melhor[1]} no teste final", melhor, xytext=(0, 46), textcoords="offset points",
                ha="center", color=LARANJA, fontweight="bold")
    ax.set(xlabel="Acertos em 100 casos do placar público", xlim=(34, 67), ylim=(32, 68), yticks=range(40, 61, 10))
    salvar(fig, "placar-chutes")


# ---------- 5.8 ----------
def mapreduce():
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    colunas = [(0, "1. Dividir", ["café bom café", "bom dia", "café dia dia"]),
               (2.5, "2. Cada máquina conta", ["café 2 · bom 1", "bom 1 · dia 1", "café 1 · dia 2"]),
               (5.0, "3. Juntar por palavra", ["café: 2, 1", "bom: 1, 1", "dia: 1, 2"]),
               (7.4, "4. Somar", ["café 3", "bom 2", "dia 3"])]
    for i, (x, nome, caixas) in enumerate(colunas):
        ax.text(x, 3.05, nome, ha="center", fontweight="bold", fontsize=11.5)
        for j, t in enumerate(caixas):
            ax.text(x, 2.3 - j, t, ha="center", va="center", fontsize=11, color="white" if i in (1, 3) else TEXTO,
                    bbox=dict(boxstyle="round,pad=0.5", facecolor=AZUL if i == 1 else LARANJA if i == 3 else "#eef2f7", edgecolor="none"))
    for j in range(3):
        for x0, x1, js in ((0.85, 1.6, [j]), (3.4, 4.3, range(3)), (5.7, 6.85, [j])):
            for k in js:
                if len(js) == 3 and (j, k) in ((0, 2), (1, 0), (2, 1)):
                    continue
                ax.annotate("", xy=(x1, 2.3 - k), xytext=(x0, 2.3 - j), arrowprops=dict(arrowstyle="-|>", color=APOIO, linewidth=1.3))
    ax.set(xlim=(-1, 8.2), ylim=(-0.2, 3.35))
    ax.axis("off")
    salvar(fig, "contar-em-equipe")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        recortar(sys.argv[1])
    cafe_no_tempo()
    eixo_cortado()
    saltos()
    rede()
    mortalidade()
    placar()
    mapreduce()
