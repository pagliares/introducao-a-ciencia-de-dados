"""Confere a numeração de tabelas, quadros, gráficos e figuras do livro.

Uso: python3 scripts/conferir_legendas_livro.py

Em cada seção N-M-*.qmd, aponta:
- tabela ou imagem fora de um bloco ::: {#quadro-nome} (ou tabela-, grafico-, figura-);
- bloco sem título ou sem "Fonte:";
- bloco que o texto da seção não menciona (@quadro-nome) antes de ele aparecer;
- menção a um bloco que não existe.
Os números saem de recursos/livro-legendas.lua.
"""

import re
import sys
from pathlib import Path

LIVRO = Path(__file__).resolve().parent.parent / "livro"
TIPO = r"(?:quadro|tabela|grafico|figura)-[a-z0-9-]*[a-z0-9]"


def confere(arquivo, nomes, mencoes):
    """Lista de problemas da seção. Preenche nomes (blocos) e mencoes."""
    problemas, citados = [], set()
    codigo, bloco, abertos, anterior = False, None, 0, ""
    for n, linha in enumerate(arquivo.read_text(encoding="utf-8").split("\n"), 1):
        onde = f"{arquivo.name}:{n}"
        segue_tabela, anterior = anterior.startswith("|"), linha
        if linha.startswith("```"):
            codigo = not codigo
        if codigo:
            continue
        abre = re.match(r":::+ *\{#(" + TIPO + r")\}$", linha)
        if abre:
            nome = abre[1]
            if nome in nomes:
                problemas.append(f"{onde}: nome repetido, {nome}")
            if nome not in citados:
                problemas.append(f"{onde}: o texto não menciona @{nome} antes do bloco")
            nomes.add(nome)
            bloco, abertos = {"nome": nome, "linhas": []}, 1
            continue
        for nome in re.findall("@(" + TIPO + ")", linha):
            citados.add(nome)
            mencoes.append((onde, nome))
        if bloco is None:
            if re.match(r"\||!\[|<table|<img", linha) and not segue_tabela:
                problemas.append(f"{onde}: tabela ou imagem sem número e título")
            continue
        if re.match(r":::+ *\S", linha):
            abertos += 1
        elif re.match(r":::+ *$", linha):
            abertos -= 1
        if abertos:
            bloco["linhas"].append(linha)
            continue
        if re.match(r"$|\||!\[|:::", bloco["linhas"][0]) or bloco["linhas"][1].strip():
            problemas.append(f"{onde}: {bloco['nome']} sem título")
        if not any(re.search(r"\bFontes?: ", t) for t in bloco["linhas"]):
            problemas.append(f"{onde}: {bloco['nome']} sem fonte")
        bloco = None
    return problemas


def main():
    problemas, nomes, mencoes = [], set(), []
    for arquivo in sorted(LIVRO.glob("[0-9]*-*.qmd")):
        problemas += confere(arquivo, nomes, mencoes)
    for arquivo in sorted(LIVRO.glob("[a-z]*.qmd")):
        for nome in re.findall("@(" + TIPO + ")", arquivo.read_text(encoding="utf-8")):
            mencoes.append((arquivo.name, nome))
    problemas += [f"{onde}: @{nome} não existe" for onde, nome in mencoes if nome not in nomes]
    print("\n".join(problemas))
    print(f"{len(nomes)} tabelas, quadros, gráficos e figuras; {len(problemas)} problemas")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
