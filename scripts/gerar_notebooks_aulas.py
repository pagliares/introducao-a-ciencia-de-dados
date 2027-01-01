"""Gera o notebook de cada laboratório a partir dos slides da aula.

Uso: python3 scripts/gerar_notebooks_aulas.py [11 12 ...]   (sem números: todos)

Cada seção (#) dos slides vira um título. Cada slide (##) com código em Python vira um
subtítulo seguido das células de código. As saídas mostradas nos slides não entram. Os
exercícios do slide "Mão na massa" vão para o fim, com uma célula vazia para cada um.
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LABORATORIOS = [11, 12, 13, 14, 15, 17, 18, 19]
COLAB = "https://colab.research.google.com/github/pagliares/introducao-a-ciencia-de-dados/blob/main"


def celula(tipo, texto, numero):
    c = {"cell_type": tipo, "id": f"c{numero:03d}", "metadata": {}, "source": texto.splitlines(keepends=True)}
    if tipo == "code":
        c.update(execution_count=None, outputs=[])
    return c


def gera(aula):
    pasta = RAIZ / "aulas" / f"aula-{aula}"
    slides = (pasta / "slides.qmd").read_text(encoding="utf-8")
    titulo = re.search(r'^pagetitle: "(.+)"$', slides, re.M).group(1)
    partes = [
        ("markdown", f"# {titulo}\n\n[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
                     f"({COLAB}/aulas/aula-{aula}/notebook.ipynb)\n\n"
                     "Introdução à Ciência de Dados · Prof. Rodrigo Martins Pagliares · ICSA/UNIFAL-MG · 2027/01"),
        ("markdown", "Execute cada célula com **Shift+Enter**, na ordem. Para guardar suas alterações, use "
                     "**Arquivo → Salvar uma cópia no Drive**.\n\nAntes de executar, diga o que espera ver."),
    ]
    # Separa os slides por título, sem confundir com comentários (#) dentro do código.
    em_codigo, atual, blocos = False, None, []
    for linha in slides.split("\n"):
        if linha.startswith("```"):
            em_codigo = not em_codigo
        m = None if em_codigo else re.match(r"(##?) (.+?)(?: \{.*\})?$", linha)
        if m:
            atual = [len(m.group(1)), m.group(2), []]
            blocos.append(atual)
        elif atual:
            atual[2].append(linha)
    secao, usada = None, True
    pratica = None
    for nivel, nome, linhas in blocos:
        corpo = "\n".join(linhas)
        if nivel == 1:
            secao, usada = nome, False
        elif nome == "Mão na massa":
            pratica = corpo
        else:
            codigos = re.findall(r"^```python\n(.*?)^```", corpo, re.S | re.M)
            if not codigos:
                continue
            if not usada:
                partes.append(("markdown", f"## {secao}"))
                usada = True
            partes.append(("markdown", f"### {nome}"))
            partes += [("code", c.rstrip("\n")) for c in codigos]
    itens = re.split(r"^(?=\d+\. )", pratica, flags=re.M)
    partes.append(("markdown", "## Mão na massa\n\n" + re.sub(r"\[!\[.*", "", itens[0]).strip()))
    for item in itens[1:]:
        partes.append(("markdown", item.split("\n\n")[0].strip()))
        partes.append(("code", "# Escreva sua resposta aqui"))
    notebook = {
        "cells": [celula(t, x, i) for i, (t, x) in enumerate(partes, 1)],
        "metadata": {
            "colab": {"provenance": []},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (pasta / "notebook.ipynb").write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"aula {aula}: {sum(t == 'code' for t, _ in partes)} células de código")


for n in [int(a) for a in sys.argv[1:]] or LABORATORIOS:
    gera(n)
