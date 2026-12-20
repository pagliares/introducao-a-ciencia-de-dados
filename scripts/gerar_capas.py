"""Gera as imagens de fundo da capa dos slides e do site (SVG, 1920x1080).

As imagens são feitas só com código, sem material de terceiros.
Uso:  python3 scripts/gerar_capas.py
Saída: recursos/capa/capa-a-constelacao.svg (opção escolhida em dez/2026).
As opções B (ondas) e C (mosaico) ficam no código, caso se queira trocar:
    python3 scripts/gerar_capas.py --todas

O lado esquerdo fica limpo para o título; o lado direito guarda o
desenho e, no futuro, a foto do professor.
"""
import math
import random
from pathlib import Path

W, H = 1920, 1080
SAIDA = Path(__file__).resolve().parent.parent / "recursos" / "capa"


def svg(conteudo, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice">\n'
            f'<defs>{defs}</defs>\n{conteudo}\n</svg>\n')


def desvanecer(cor, inicio=0.30, fim=0.62, id_="fade"):
    """Gradiente que cobre o desenho do lado esquerdo, onde fica o texto."""
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{cor}" stop-opacity="1"/>'
            f'<stop offset="{inicio}" stop-color="{cor}" stop-opacity="0.92"/>'
            f'<stop offset="{fim}" stop-color="{cor}" stop-opacity="0"/>'
            f'</linearGradient>')

def plano_cartesiano(rnd):
    """Lado esquerdo da capa: grade e eixos de gráfico bem suaves, com uma
    dispersão rala de pontos pequenos que fica mais densa para a direita,
    onde começa a constelação. Fica por cima do esmaecimento, sem tirar a
    leitura do título."""
    x0, y0, x1, y1, passo = 120, 110, 1240, 960, 85
    grade = []
    for x in range(x0, x1 + 1, passo):
        grade.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}"/>')
    for y in range(y1, y0 - 1, -passo):
        grade.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/>')
    marcas = [f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y1 + 12}"/>' for x in range(x0, x1 + 1, passo)]
    marcas += [f'<line x1="{x0 - 12}" y1="{y}" x2="{x0}" y2="{y}"/>' for y in range(y1, y0 - 1, -passo)]
    pontos = []
    for _ in range(90):
        x = x0 + (x1 - x0) * rnd.random() ** 0.6      # mais pontos à direita
        y = rnd.uniform(y0 + 20, y1 - 20)
        op = 0.10 + 0.30 * (x - x0) / (x1 - x0)
        cor = rnd.choice(["#2ec4b6", "#8ecae6", "#cfe3ff"])
        pontos.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([1.6, 2.2, 3])}" '
                      f'fill="{cor}" fill-opacity="{op:.2f}"/>')
    some = ('<linearGradient id="some" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#fff" stop-opacity="1"/>'
            '<stop offset="0.5" stop-color="#fff" stop-opacity="0.7"/>'
            '<stop offset="0.68" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="m-plano"><rect width="{W}" height="{H}" fill="url(#some)"/></mask>')
    return (f'<defs>{some}</defs><g mask="url(#m-plano)">'
            f'<g stroke="#9fc5ff" stroke-opacity="0.08" stroke-width="1">{"".join(grade)}</g>'
            f'<g stroke="#9fc5ff" stroke-opacity="0.28" stroke-width="2" fill="none">'
            f'<polyline points="{x0},{y0} {x0},{y1} {x1},{y1}"/></g>'
            f'<g stroke="#9fc5ff" stroke-opacity="0.28" stroke-width="2">{"".join(marcas)}</g>'
            f'<g>{"".join(pontos)}</g></g>')


# A. Constelação: dispersão em grupos ligada como rede, sobre azul-noite.
def capa_constelacao():
    rnd = random.Random(7)
    grupos = [((1380, 330), 170, "#2ec4b6"), ((1650, 640), 190, "#ffb703"),
              ((1180, 760), 160, "#ff6b6b"), ((1700, 220), 120, "#8ecae6")]
    pontos = []
    for (cx, cy), s, cor in grupos:
        for _ in range(70):  # 70 pontos por grupo
            x, y = rnd.gauss(cx, s), rnd.gauss(cy, s * 0.8)
            if -40 < x < W + 40 and -40 < y < H + 40:
                pontos.append((x, y, cor))
    for _ in range(120):  # pontos soltos, pequenos
        pontos.append((rnd.uniform(700, W), rnd.uniform(0, H), "#cfe3ff"))
    linhas = []
    for i, (x, y, c) in enumerate(pontos):
        viz = sorted(((math.hypot(x - a, y - b), j) for j, (a, b, _) in enumerate(pontos) if j != i))[:2]
        for d, j in viz:
            if d < 140:
                a, b, _ = pontos[j]
                linhas.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{a:.0f}" y2="{b:.0f}"/>')
    circs = []
    for x, y, c in pontos:
        r = rnd.choice([2.5, 3.5, 5, 7, 9]) if c != "#cfe3ff" else 1.8
        op = 0.85 if c != "#cfe3ff" else 0.5
        circs.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{c}" fill-opacity="{op}"/>')
    defs = ('<radialGradient id="bg" cx="0.75" cy="0.45" r="0.9">'
            '<stop offset="0" stop-color="#16345f"/><stop offset="1" stop-color="#0a1830"/></radialGradient>'
            + desvanecer("#0a1830", 0.36, 0.66))
    corpo = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
             f'<g stroke="#9fc5ff" stroke-opacity="0.16" stroke-width="1.2">{"".join(linhas)}</g>'
             f'<g>{"".join(circs)}</g>'
             f'<rect width="{W}" height="{H}" fill="url(#fade)"/>'
             + plano_cartesiano(rnd))
    return svg(corpo, defs)


# B. Ondas: gráfico de cumes (ridgeline) em tons de azul, fundo claro.
def capa_ondas():
    rnd = random.Random(3)
    n = 14
    camadas = []
    paleta = ["#e3eef8", "#d2e4f4", "#bfd8ef", "#a9cae9", "#91bbe2", "#78aada",
              "#5f99d1", "#4887c5", "#3676b8", "#2766a8"]
    for k in range(n):
        base = 300 + k * 52
        picos = [(rnd.uniform(900, 1850), rnd.uniform(40, 120), rnd.uniform(25, 90)) for _ in range(3)]
        pts = []
        for x in range(-20, W + 21, 12):
            y = base
            for mu, sd, alt in picos:
                y -= alt * math.exp(-((x - mu) ** 2) / (2 * sd ** 2))
            y -= 6 * math.sin(x / 47 + k)
            pts.append(f"{x},{y:.1f}")
        cor = paleta[min(k * len(paleta) // n, len(paleta) - 1)]
        d = "M" + " L".join(pts) + f" L{W+20},{H} L-20,{H} Z"
        camadas.append(f'<path d="{d}" fill="{cor}" fill-opacity="0.92" stroke="#ffffff" stroke-width="2"/>')
    defs = ('<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eaf2fb"/></linearGradient>'
            + desvanecer("#f6f9fd", 0.40, 0.68))
    corpo = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
             f'{"".join(camadas)}'
             f'<rect width="{W}" height="{H}" fill="url(#fade)"/>')
    return svg(corpo, defs)


# C. Mosaico: mapa de calor em quadrados com escala tipo viridis, fundo grafite.
VIRIDIS = ["#440154", "#482878", "#3e4989", "#31688e", "#26828e",
           "#1f9e89", "#35b779", "#6ece58", "#b5de2b", "#fde725"]


def capa_mosaico():
    rnd = random.Random(11)
    lado, gap = 46, 6
    quad = []
    for i in range(0, W // (lado + gap) + 2):
        for j in range(0, H // (lado + gap) + 2):
            x, y = i * (lado + gap), j * (lado + gap)
            v = (math.sin(x / 260) * math.cos(y / 210) + math.sin((x + y) / 380)) / 2
            v = (v + 1) / 2 + rnd.uniform(-0.12, 0.12)
            v = min(max(v, 0), 0.999)
            if rnd.random() < 0.12:
                continue  # dados faltantes
            cor = VIRIDIS[int(v * len(VIRIDIS))]
            quad.append(f'<rect x="{x}" y="{y}" width="{lado}" height="{lado}" rx="6" fill="{cor}"/>')
    defs = desvanecer("#121417", 0.44, 0.72)
    corpo = (f'<rect width="{W}" height="{H}" fill="#121417"/>'
             f'<g fill-opacity="0.9">{"".join(quad)}</g>'
             f'<rect width="{W}" height="{H}" fill="url(#fade)"/>')
    return svg(corpo, defs)


if __name__ == "__main__":
    import sys
    SAIDA.mkdir(parents=True, exist_ok=True)
    opcoes = [("capa-a-constelacao", capa_constelacao)]
    if "--todas" in sys.argv:
        opcoes += [("capa-b-ondas", capa_ondas), ("capa-c-mosaico", capa_mosaico)]
    for nome, f in opcoes:
        caminho = SAIDA / f"{nome}.svg"
        caminho.write_text(f(), encoding="utf-8")
        print(caminho, f"{caminho.stat().st_size / 1024:.0f} KB")
