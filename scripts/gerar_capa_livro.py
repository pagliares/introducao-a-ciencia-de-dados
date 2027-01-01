"""Gera o fundo da capa do livro em PDF, em recursos/capa/livro-capa.jpg.

A foto é de um pé de café em São Sebastião da Grama (SP), do Projeto Café
Gato-Mourisco, publicada no Unsplash com a licença do site (uso livre):
https://unsplash.com/photos/a-tree-with-red-berries-wg_9DiU1mSk

O script recorta a foto no formato A4 e escurece o topo, onde fica o título, e a
parte de baixo, onde fica o nome do autor. Os textos são escritos pelo
scripts/livro-pdf.js.

Uso: python3 scripts/gerar_capa_livro.py foto.jpg
A foto original sai do botão "Download" da página acima.
Precisa de numpy e Pillow.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SAIDA = Path(__file__).resolve().parent.parent / "recursos" / "capa" / "livro-capa.jpg"
LARGURA, ALTURA = 1654, 2339  # A4 a 200 pontos por polegada
FUNDO = np.array([0x12, 0x26, 0x1A], float)  # verde-escuro
PARTE_FOTO = 0.76  # a foto ocupa a parte de baixo da página
CENTRO = 0.55  # centro do recorte, na largura da foto


def transicao(y, inicio, fim):
    """Vai de 0 a 1, suavemente, entre as alturas inicio e fim da página."""
    t = np.clip((y - inicio) / (fim - inicio), 0, 1)
    return t * t * (3 - 2 * t)


foto = Image.open(sys.argv[1]).convert("RGB")
altura_foto = round(ALTURA * PARTE_FOTO)
escala = max(altura_foto / foto.height, LARGURA / foto.width)
foto = foto.resize((round(foto.width * escala), round(foto.height * escala)), Image.LANCZOS)
x = min(max(round(foto.width * CENTRO - LARGURA / 2), 0), foto.width - LARGURA)
foto = foto.crop((x, foto.height - altura_foto, x + LARGURA, foto.height))

pagina = np.ones((ALTURA, LARGURA, 3)) * FUNDO
pagina[ALTURA - altura_foto:] = np.asarray(foto, float)
y = np.arange(ALTURA) / ALTURA
visivel = transicao(y, 0.24, 0.46) * (1 - 0.96 * transicao(y, 0.70, 0.91))
visivel = visivel[:, None, None]
pagina = pagina * visivel + FUNDO * (1 - visivel)
Image.fromarray(pagina.round().astype("uint8")).save(SAIDA, quality=88, optimize=True)
