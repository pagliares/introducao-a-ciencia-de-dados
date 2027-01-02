# Introdução à Ciência de Dados

Repositório da disciplina Introdução à Ciência de Dados do Bacharelado em Ciência de Dados do Instituto de Ciências Sociais Aplicadas (ICSA) da UNIFAL-MG, campus Varginha (2027/01).

**Professor:** Rodrigo Martins Pagliares (ICSA/UNIFAL-MG)

**Site da disciplina:** <https://pagliares.github.io/introducao-a-ciencia-de-dados/>

Todo o material (livro, cronograma, slides, notebooks, exercícios e projeto final) fica neste repositório e é publicado como site pelo GitHub Pages a cada push na branch `main`.

## Estrutura

```
_quarto.yml               configuração do site (Quarto), com o menu lateral do livro
index.qmd                 página inicial
cronograma.qmd            cronograma do semestre
_cronograma_tabela.md     tabela do cronograma (incluída em cronograma.qmd)
estudo.qmd                regra e plano do estudo em casa (3h20 por semana)
avaliacao.qmd             critérios de avaliação
ambiente.qmd              como usar o Colab ou o ambiente local
referencias.qmd           bibliografia
professor.html            redireciona o endereço antigo da página "Professor" ao site pessoal
livro/
  index.qmd               apresentação, sumário e registro de mudanças
  prefacio.qmd            prefácio, em tom pessoal
  como-usar-este-livro.qmd  convenções, como executar os códigos, site e repositório
  C-S-nome.qmd            um arquivo por seção (capítulo C, seção S)
  _modelo-secao.qmd       modelo para escrever uma seção
aulas/
  aula-NN/
    index.qmd             página da aula: conteúdo, materiais, entregas, estudo da semana
    slides.qmd            slides em Quarto (reveal.js)
    notebook.ipynb        notebook dos laboratórios de Python, quando houver
exercicios/               enunciados dos exercícios
projeto/                  enunciado do projeto final (seminário em grupo)
recursos/                 estilos do site e dos slides, capa e fundos
scripts/                  geração das capas, dos fundos e dos slides em PDF
DECISOES.md               registro das decisões de planejamento da disciplina
MAPA_FONTES.md            ementa × bibliografia (apoio ao professor; não entra no site)
requirements.txt          dependências Python para uso local
.github/workflows/        publicação automática do site
```

## Para alunos

Use o site. Cada notebook tem um botão **Abrir no Colab**, que roda o código no navegador sem instalar nada. Para trabalhar localmente, veja a página [Ambiente](https://pagliares.github.io/introducao-a-ciencia-de-dados/ambiente.html) do site.

## Para o professor

### Escrever uma seção do livro

O livro tem capítulos (um por unidade da disciplina) e seções numeradas (1.1, 1.2...). Cada seção é um arquivo.

1. Abra o arquivo da seção em `livro/` e use `_modelo-secao.qmd` como ponto de partida. Mantenha o número no título (`"4.1 ..."`). Os subtítulos `##` recebem o número (4.1.1, 4.1.2...) na publicação, então não o escreva; os `###` ficam sem número.
2. Escreva texto e exemplos próprios. Os livros da bibliografia são citados em **Fontes**; não traduza nem parafraseie trechos longos deles.
3. Troque o selo no alto da seção e no sumário (`livro/index.qmd`):

   ```markdown
   [Em breve]{.selo .selo-breve}
   [Em construção]{.selo .selo-construcao}
   [Publicada]{.selo .selo-publicado}
   ```

4. Quadros, tabelas, gráficos e figuras vão num bloco com título, fonte e uma menção no texto, como no modelo. O número sai na publicação. Confira com `python3 scripts/conferir_legendas_livro.py`, e as citações com `python3 scripts/conferir_citacoes_livro.py`.
5. Anote a publicação no **Registro de mudanças** de `livro/index.qmd`.
6. No **Estudo da semana** correspondente, troque a leitura em inglês pela seção, mantendo o total de 3h20.

As respostas dos **Exercícios** ficam em `livro/apendice-a-respostas.qmd`, uma parte por seção, com o identificador `{#respostas-4-1}`. A seção traz o link para elas.

Os notebooks do livro ficam em `livro/notebooks/`, um por capítulo (`capitulo-1.ipynb`). São gerados a partir dos códigos das seções: ao mudar um código no livro, execute `python3 scripts/gerar_notebooks_livro.py` e inclua os notebooks no commit.

Os notebooks dos laboratórios (`aulas/aula-11/notebook.ipynb` e outros) são gerados a partir dos slides: ao mudar um código, execute `python3 scripts/gerar_notebooks_aulas.py 11`.

Para criar uma seção nova, inclua o arquivo também no `sidebar` do `_quarto.yml`. O site mostra o código das seções sem executá-lo.

### Livro em PDF

Na publicação, o GitHub Actions gera `livro/livro.pdf` com `scripts/livro-pdf.js`, que junta o prefácio, "Como usar este livro" e as seções na ordem do `sidebar` do `_quarto.yml` e usa o Typst que vem com o Quarto. Não é preciso instalar mais nada. A data do último commit em `livro/` aparece na página do sumário. A foto da capa é `recursos/capa/livro-capa.jpg`, gerada por `scripts/gerar_capa_livro.py`. Para gerar localmente: `node scripts/livro-pdf.js livro.pdf`. Gráficos interativos não funcionam no PDF: inclua também uma imagem.

### Estudo da semana

A página de uma aula de cada semana de estudo (de segunda a domingo; em geral, a última aula da semana) termina com a seção `## Estudo da semana`: uma tabela com as atividades e o tempo de cada uma, somando 3h20. Nas semanas de trabalho avaliado, a tabela traz as tarefas do trabalho; nas de prova, a revisão. Ao mudar um exercício ou uma etapa do projeto, ajuste também o Estudo da semana correspondente e a tabela de [estudo.qmd](estudo.qmd). A regra está em [DECISOES.md](DECISOES.md).

### Pré-visualizar o site

Instale o [Quarto](https://quarto.org/docs/get-started/) e rode:

```bash
quarto preview
```

Para ver só os slides de uma aula: `quarto preview aulas/aula-03/slides.qmd`.

### Criar os slides de uma aula

Crie `aulas/aula-NN/slides.qmd` com este cabeçalho. O campo `author` põe o nome do professor e o instituto no slide de título:

```yaml
---
title: "Título da aula"
subtitle: "Introdução à Ciência de Dados · Aula NN"
author:
  - name: "Prof. Rodrigo Martins Pagliares"
    affiliation: "Instituto de Ciências Sociais Aplicadas (ICSA) · UNIFAL-MG"
format:
  revealjs:
    slide-number: true
    history: false
    footer: "[← Página da aula](index.html) · [Slides em PDF](slides.pdf) · [Site da disciplina](../../index.html)"
    css: ../../recursos/slides.css
---
```

### Slides em PDF

Na publicação, o GitHub Actions gera um `slides.pdf` ao lado de cada `slides.html`, com o script `scripts/slides-pdf.js` (modo de impressão do reveal.js num Chromium). Slides longos, que no navegador têm barra de rolagem, são reduzidos para caber inteiros em uma página. O estudante baixa o PDF pelo link na página da aula ou no rodapé dos slides. Ao criar uma aula nova, inclua na página da aula:

```markdown
- [Slides](slides.qmd) · [baixar em PDF](slides.pdf){download="intro-cd-aula-NN-slides.pdf"}
```

Para gerar os PDFs localmente, depois de `quarto render`: `npm install playwright && npx playwright install chromium && node scripts/slides-pdf.js`.

### Mapa de progresso

Na publicação, o GitHub Actions também gera `mapa-de-progresso.pdf` na raiz do site, com o script `scripts/mapa-progresso-pdf.js`. O PDF tem duas folhas A4 em paisagem: uma constelação de dez estrelas (10% a 100%) e uma caixa para cada atividade do Estudo da semana. As atividades vêm das tabelas "Estudo da semana" das páginas das aulas (a página de cada semana está em `estudo.qmd`), e as entregas, provas e seminários, da coluna Entregas de `_cronograma_tabela.md`. A linha "Anotar as dúvidas" não entra. Ao mudar uma atividade, basta editar a página da aula. Para gerar localmente: `node scripts/mapa-progresso-pdf.js mapa.pdf` (com `--html`, grava também o HTML).

### Adicionar um notebook a uma aula

1. Salve o notebook como `aulas/aula-NN/notebook.ipynb`.
2. Na primeira célula, inclua o botão do Colab:

   ```markdown
   [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/pagliares/introducao-a-ciencia-de-dados/blob/main/aulas/aula-NN/notebook.ipynb)
   ```

3. Na página `aulas/aula-NN/index.qmd`, adicione o link em **Materiais**.

O site mostra os notebooks como estão salvos, sem executá-los. Salve-os com ou sem as saídas, como preferir.

### Material de estudo pessoal

A pasta `estudo-professor/` está no `.gitignore` e fora da renderização do site. Use-a para material que não deve ser publicado, como slides adaptados de terceiros sem licença de uso.

### Publicação (configuração única)

Em **Settings → Pages**, escolha **Source: GitHub Actions**. Depois disso, cada push na `main` publica o site.

## Licença

O código está sob a licença MIT (ver [LICENSE](LICENSE)).
