"""Gera os notebooks do livro, um por capítulo, a partir dos códigos das seções.

Uso: python3 scripts/gerar_notebooks_livro.py

Cada livro/notebooks/capitulo-N.ipynb traz, na ordem, os blocos ```python das
seções do capítulo, com os subtítulos e a frase que apresenta cada código.
Ficam de fora os códigos dos exercícios de fixação e das respostas. Execute de novo sempre
que mudar um código no livro.
"""

import json
import re
from pathlib import Path
from urllib.parse import urljoin

RAIZ = Path(__file__).resolve().parent.parent
SITE = "https://pagliares.github.io/introducao-a-ciencia-de-dados/livro/"
COLAB = ("https://colab.research.google.com/github/pagliares/introducao-a-ciencia-de-dados"
         "/blob/main/livro/notebooks/capitulo-{}.ipynb")
SEM_NUMERO = {"Exercícios de fixação", "Pratique", "Respostas", "Resumo", "Fontes"}  # como em recursos/livro-numeracao.lua
SO_LEITURA = ("vendas.groupby",)  # exemplo da seção 4.6 que não é para executar


def texto(conteudo):
    return {"cell_type": "markdown", "metadata": {}, "source": conteudo.splitlines(True)}


def codigo(conteudo):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": conteudo.splitlines(True)}


def links_do_site(frase):
    def troca(m):
        return "](" + urljoin(SITE, re.sub(r"\.qmd(?=#|$)", ".html", m[1])) + ")"
    return re.sub(r"\]\((?!https?:)([^)\s]+)\)", troca, frase)


def celulas_da_secao(arquivo):
    """As células de uma seção, ou uma lista vazia se ela não tiver código."""
    fonte = arquivo.read_text(encoding="utf-8")
    titulo = re.search(r'^title: "(.+)"$', fonte, re.M)[1]
    secao = titulo.split(" ")[0]
    linhas = fonte.split("---\n", 2)[2].split("\n")
    celulas, titulos, apresentacao, n, i = [], [], "", 0, 0
    while i < len(linhas):
        linha = linhas[i]
        if linha.startswith("```"):
            fim = linhas.index("```", i + 1)
            bloco = "\n".join(linhas[i + 1:fim])
            if linha == "```python" and not bloco.startswith(SO_LEITURA):
                partes = titulos + ([apresentacao] if apresentacao.endswith(":") else [])
                if partes:
                    celulas.append(texto("\n\n".join(partes)))
                celulas.append(codigo(bloco))
                titulos = []
            apresentacao, i = "", fim
        elif linha.startswith("## "):
            nome = linha[3:]
            if nome in SEM_NUMERO:
                break  # os exercícios e as respostas ficam só no livro
            n += 1
            titulos, apresentacao = [f"### {secao}.{n} {nome}"], ""
        elif linha.startswith("### "):
            titulos = [t for t in titulos if t.startswith("### ")] + ["#" + linha]
            apresentacao = ""
        elif linha.strip():
            apresentacao = links_do_site(linha)
        i += 1
    if not celulas:
        return []
    pagina = SITE + arquivo.with_suffix(".html").name
    inicio = texto(f"## {titulo}\n\nA explicação está na [seção {secao} do livro]({pagina}).")
    exercicios = [texto("### Exercícios de fixação\n\nUse a célula abaixo para os exercícios que pedem código."),
                codigo("# Escreva aqui o seu código")]
    return [inicio, *celulas, *exercicios]


def main():
    menu = (RAIZ / "_quarto.yml").read_text(encoding="utf-8")
    destino = RAIZ / "livro" / "notebooks"
    destino.mkdir(exist_ok=True)
    for numero, nome in re.findall(r'- section: "Capítulo (\d+) · (.+)"', menu):
        celulas = [
            texto(f"# Capítulo {numero} · {nome}\n\n"
                  "[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
                  f"({COLAB.format(numero)})\n\n"
                  "Códigos do livro *Introdução à Ciência de Dados* · "
                  "Prof. Rodrigo Martins Pagliares · ICSA/UNIFAL-MG"),
            texto("Execute cada célula com **Shift+Enter**, na ordem. Na primeira vez, a execução demora "
                  "alguns segundos, porque o Colab precisa se conectar a um computador remoto. Se aparecer "
                  "o aviso “este notebook não é de autoria do Google”, clique em **Executar assim mesmo**. "
                  "Para guardar suas alterações, "
                  "use **Arquivo → Salvar uma cópia no Drive**."),
        ]
        for secao in re.findall(rf"- livro/({numero}-\d+-\S+\.qmd)", menu):
            celulas += celulas_da_secao(RAIZ / "livro" / secao)
        notebook = {
            "cells": celulas,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}, "colab": {"provenance": []}},
            "nbformat": 4, "nbformat_minor": 5,
        }
        for i, celula in enumerate(celulas):
            celula["id"] = f"celula-{i + 1}"
        arquivo = destino / f"capitulo-{numero}.ipynb"
        arquivo.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(arquivo.relative_to(RAIZ), sum(c["cell_type"] == "code" for c in celulas), "códigos")


if __name__ == "__main__":
    main()
