"""Confere as citações do livro: cada citação autor-data tem de ter a sua referência, e vice-versa.

Uso: python3 scripts/conferir_citacoes_livro.py

Em cada seção, compara as citações do texto, como "Grus (2016, cap. 2)" e
"(O'Neil; Schutt, 2014)", com a lista "Obras citadas" das Fontes. Confere também
a ordem alfabética da lista. Não avalia se a atribuição está certa: isso só se
vê abrindo a obra.
"""

import re
import sys
import unicodedata
from pathlib import Path

LIVRO = Path(__file__).resolve().parent.parent / "livro"
ANO = r"\[?((?:1[89]|20)\d\d[a-z]?)\]?"


def sem_acento(texto):
    texto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c)).upper()


def nomes(texto):
    """As palavras com inicial maiúscula de um autor citado, sem acento."""
    texto = re.sub(r"\*et al\.\*", "", texto)
    return [sem_acento(p) for p in re.findall(r"[A-ZÀ-Ý][\w'’&+-]*", texto)]


def citacoes(corpo):
    """Trios (autor, ano, parênteses) de um texto sem código nem links."""
    achadas = []
    for m in re.finditer(r"\(([^()]*)\)", corpo):
        dentro = m[1]
        if not re.search(ANO, dentro):
            continue
        # Autor (2016, cap. 2)
        if re.fullmatch(ANO + r"(, (cap|caps|prefácio|introdução|parte|p|" + ANO + r")\b.*)?", dentro) or \
                re.fullmatch(ANO + r"(, " + ANO + r")*", dentro):
            antes = re.split(r"[.:;!?](?!\*)\s|\n", corpo[max(0, m.start() - 90):m.start()])[-1]
            autor = re.search(r"((?:[A-ZÀ-Ý][\w'’&+-]*(?:,? (?:e|de|do|da) |, | )?)+(?:\*et al\.\*)?)\s*$", antes)
            if autor:
                nome = re.sub(r"^(Para|Segundo|Em|De) ", "", autor[1].strip())
                achadas += [(nome, ano, dentro) for ano in re.findall(ANO, dentro)]
            continue
        # (Autor; Autor, 2016, cap. 2)
        for parte in re.split(r"(?<=\d); (?=[A-ZÀ-Ý])", dentro):
            m2 = re.match(r"([A-ZÀ-Ý].*?), (" + ANO + r".*)$", parte)
            if m2:
                achadas += [(m2[1], ano, parte) for ano in re.findall(ANO, m2[2])]
    return achadas


def main():
    problemas = total = 0
    for arquivo in sorted(LIVRO.glob("[1-9]-*.qmd")):
        corpo, _, fontes = arquivo.read_text(encoding="utf-8").partition("\n## Fontes\n")
        corpo = re.sub(r"```.*?```", "", corpo, flags=re.S)
        corpo = re.sub(r"\]\([^)]*\)", "]", corpo)
        if "Obras citadas:" not in fontes:
            print(f"{arquivo.name}: sem a lista \"Obras citadas\"")
            problemas += 1
            continue
        lista = re.split(r"\n\n(?!- )", fontes.split("Obras citadas:\n\n")[1])[0]
        refs = [r[2:] for r in lista.split("\n") if r.startswith("- ")]
        limpas = [re.sub(r"Acesso em: [^.]*\.? ?\d{4}\.|<[^>]*>", "", r) for r in refs]
        usadas = set()
        for autor, ano, dentro in citacoes(corpo):
            total += 1
            partes = nomes(autor)
            achou = [i for i, r in enumerate(limpas)
                     if re.search(rf"\b{ano}\b", r) and all(p in sem_acento(r) for p in partes[-1:])
                     and sem_acento(r).startswith(partes[0]) or
                     re.search(rf"\b{ano}\b", r) and sem_acento(r).startswith(partes[-1])]
            if not achou:
                print(f"{arquivo.name}: citação sem referência: {autor}, {ano}")
                problemas += 1
            usadas.update(achou)
            caps = re.search(r"caps?\. ([\d, e]+)", dentro)
            for cap in re.findall(r"\d+", caps[1]) if caps else []:
                if not any(re.search(rf"\bCaps?\. [\d, e]*\b{cap}\b", limpas[i]) for i in achou):
                    print(f"{arquivo.name}: o cap. {cap} de {autor} não está na referência")
                    problemas += 1
        for i, r in enumerate(refs):
            if i not in usadas:
                print(f"{arquivo.name}: referência sem citação: {r[:70]}")
                problemas += 1
        ordem = [sem_acento(re.sub(r"[*\[\]\"]", "", r)) for r in refs]
        for a, b in zip(ordem, ordem[1:]):
            if a > b and a.split(".")[0] != b.split(".")[0]:
                print(f"{arquivo.name}: fora da ordem alfabética: {b[:50]}")
                problemas += 1
    print(f"{total} citações conferidas, {problemas} problema(s)")
    return problemas > 0


if __name__ == "__main__":
    sys.exit(main())
