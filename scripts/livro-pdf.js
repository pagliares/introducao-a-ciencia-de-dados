// Gera o PDF do livro da disciplina a partir das seções em livro/.
//
// Uso: node scripts/livro-pdf.js [saida.pdf]
//
// A ordem dos capítulos e das seções vem do sidebar "livro" do _quarto.yml.
// O script junta as seções numa cópia temporária, fora do projeto, e usa o
// Typst que vem com o Quarto. Só precisa de Node e de Quarto.
// Para usar outro executável do Quarto: QUARTO=/caminho/quarto node scripts/livro-pdf.js

const fs = require("fs");
const os = require("os");
const path = require("path");
const { execFileSync } = require("child_process");

const raiz = path.resolve(__dirname, "..");
const saida = path.resolve(process.argv[2] || "livro.pdf");
const quarto = process.env.QUARTO || "quarto";
const ler = (f) => fs.readFileSync(path.join(raiz, f), "utf8");

// ---------- Dados do site ----------
const config = ler("_quarto.yml");
const campo = (texto, re, nome) => {
  const m = texto.match(re);
  if (!m) throw new Error(`Não encontrei ${nome}.`);
  return m[1];
};
const site = campo(config, /site-url: "([^"]+)"/, "site-url no _quarto.yml");
const titulo = campo(ler("livro/index.qmd"), /^title: "([^"]+)"/m, "o título do livro");
const subtitulo = "Com Python e dados do Sul de Minas Gerais"; // só na capa

const menu = config.slice(config.indexOf("- id: livro"), config.indexOf("page-footer:"));
const abertura = []; // páginas antes do capítulo 1: prefácio e "Como usar este livro"
const capitulos = [];
const apendices = []; // páginas depois do último capítulo: arquivos apendice-*.qmd
for (const linha of menu.split("\n")) {
  const cap = linha.match(/- section: "([^"]+)"/);
  const sec = linha.match(/- livro\/(\S+\.qmd)/);
  if (cap) capitulos.push({ titulo: cap[1], secoes: [] });
  else if (sec && sec[1].startsWith("apendice-")) apendices.push(sec[1]);
  else if (sec) (capitulos.length ? capitulos[capitulos.length - 1].secoes : abertura).push(sec[1]);
}
if (!capitulos.length) throw new Error("O sidebar do livro não tem capítulos.");

// Data da última mudança no livro
let data = "";
try {
  data = execFileSync("git", ["log", "-1", "--format=%cs", "--", "livro"], { cwd: raiz, encoding: "utf8" }).trim();
} catch { /* sem Git: usa a data de hoje */ }
if (!data) data = new Date().toISOString().slice(0, 10);
data = data.split("-").reverse().join("/");

// ---------- Texto ----------
const SELOS = { breve: ["#eff1f5", "#565d69"], construcao: ["#fff3d6", "#7a5200"], publicado: ["#dcf5ec", "#0b5c49"] };
const selo = (_, texto, tipo) => {
  const [fundo, letra] = SELOS[tipo];
  return "`#box(fill: rgb(\"" + fundo + "\"), inset: (x: 6pt), outset: (y: 3pt), radius: 6pt)[#text(size: 0.8em, weight: \"bold\", fill: rgb(\"" + letra + "\"))[" + texto + "]]`{=typst}";
};

const CAIXA = '#block(width: 100%, inset: 10pt, above: 1.2em, below: 1.2em, fill: rgb("#f3f6fa"), stroke: (left: 3pt + rgb("#4fd1c5")))[';

// Desce os títulos dois níveis: capítulo é #, seção é ##, o ## da seção vira ###.
// Transforma links relativos em links do site. Não mexe em blocos de código.
function prepara(texto) {
  let cerca = null;
  const divs = []; // blocos ::: abertos; true quando é um callout
  return texto.split("\n").map((linha) => {
    const c = linha.match(/^\s*(`{3,}|~{3,})/);
    if (c) {
      if (!cerca) cerca = c[1];
      else if (c[1][0] === cerca[0] && c[1].length >= cerca.length) cerca = null;
      return linha;
    }
    if (cerca) return linha;
    // Callouts viram uma caixa simples: os do Quarto baixam ícones da internet.
    const abre = linha.match(/^:{3,}\s*(\S.*)$/);
    if (abre) {
      divs.push(abre[1].includes(".callout-"));
      if (divs[divs.length - 1]) return "\n```{=typst}\n" + CAIXA + "\n```\n";
    } else if (/^:{3,}\s*$/.test(linha) && divs.pop()) {
      return "\n```{=typst}\n]\n```\n";
    }
    if (divs.includes(true) && /^#+ /.test(linha)) return linha.replace(/^#+ (.*)$/, "**$1**\n");
    // A linha com a situação da seção vai num bloco próprio, sem recuo.
    if (/^\[[^\]]+\]\{\.selo /.test(linha)) linha = `::: {.situacao}\n${linha}\n:::`;
    return linha
      .replace(/^(#{2,5}) /, "#$1 ")
      // No PDF, tudo é um documento só, e o identificador se repetiria em cada seção.
      .replace(/^(#+ .*) \{#exercicios\}$/, "$1")
      // Links para uma resposta do apêndice levam à página do próprio PDF.
      .replace(/\]\(apendice-[\w-]+\.qmd(#[\w-]+)\)/g, "]($1)")
      .replace(/\[([^\]]+)\]\{\.selo \.selo-(\w+)\}/g, selo)
      .replace(/(^|[^!])(\[[^\]]*\])\((?!https?:|mailto:|#respostas-)([^)\s]+)\)/g, (_, antes, rotulo, alvo) =>
        `${antes}${rotulo}(${new URL(alvo.replace(/\.qmd(?=#|$)/, ".html"), site + "livro/")})`);
  }).join("\n");
}

// Separa o título e o texto de um arquivo de livro/.
function pagina(arquivo) {
  const partes = ler(path.join("livro", arquivo)).match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!partes) throw new Error(`Cabeçalho ausente em livro/${arquivo}`);
  return { titulo: campo(partes[1], /^title: "([^"]+)"/m, `o título de ${arquivo}`), texto: prepara(partes[2]) };
}

// O parágrafo de abertura do capítulo fica no início da sua primeira seção, num
// bloco .abertura-capitulo. No PDF, ele vem antes do título dessa seção.
function separaAbertura(texto, arquivo) {
  const m = texto.match(/^::: \{\.abertura-capitulo\}\n([\s\S]*?)\n:::\n/m);
  if (!m) throw new Error(`Falta o parágrafo de abertura do capítulo em livro/${arquivo}`);
  return { abertura: m[1], resto: texto.replace(m[0], "") };
}

let corpo = "";
for (const arquivo of abertura) {
  const { titulo, texto } = pagina(arquivo);
  corpo += `\n# ${titulo}\n${texto}\n`;
}

// A nota sobre o uso de IA fica em livro/index.qmd e vem, no PDF, antes do capítulo 1.
const nota = campo(ler("livro/index.qmd"), /^(## Uso de inteligência artificial\n[\s\S]*?)(?=^## )/m, "a nota sobre o uso de IA");
corpo += `\n${prepara(nota).replace(/^### /m, "# ")}\n`;
for (const cap of capitulos) {
  corpo += `\n# ${cap.titulo}\n`;
  cap.secoes.forEach((arquivo, i) => {
    let { titulo, texto } = pagina(arquivo);
    if (i === 0) {
      const { abertura, resto } = separaAbertura(texto, arquivo);
      corpo += `\n${abertura}\n`;
      texto = resto;
    }
    corpo += `\n## ${titulo}\n${texto}\n`;
  });
}

for (const arquivo of apendices) {
  const { titulo, texto } = pagina(arquivo);
  corpo += `\n# ${titulo}\n${texto}\n`;
}

// ---------- Capa, sumário e estilo (Typst) ----------
const txt = (s) => JSON.stringify(s); // texto literal em Typst
const cabecalho = `
#set document(title: ${txt(titulo)}, author: "Rodrigo Martins Pagliares")
#show heading: set text(hyphenate: false)
#show heading: set par(justify: false)
#show link: set text(fill: rgb("#1f5fa8"))
#show heading.where(level: 1): it => { pagebreak(weak: true); block(above: 0pt, below: 1.6em, text(size: 1.5em, it.body)) }
#show heading.where(level: 2): it => block(above: 2.2em, below: 1em, sticky: true, text(size: 1.15em, it.body))
#show heading.where(level: 3): it => block(above: 1.5em, below: 0.9em, sticky: true, it.body)
// Título em cima e fonte embaixo de tabelas, quadros, gráficos e figuras (recursos/livro-legendas.lua).
// O quadro tem bordas em todas as células. A tabela de números, só linhas horizontais.
#let livro-titulo(it) = block(above: 1.4em, below: 0.7em, sticky: true, width: 100%, align(center, text(size: 0.92em, hyphenate: false, it)))
#let livro-fonte(it) = block(above: 0.7em, below: 1.5em, width: 100%, { set par(justify: false); text(size: 0.85em, it) })
#let livro-quadro(it) = { set table(stroke: 0.5pt + rgb("#9aa5b5")); it }
`;
const capa = `
#page(margin: 2.5cm, header: none, footer: none, background: image("livro-capa.jpg", width: 100%, height: 100%))[
  #set text(fill: white)
  #set par(justify: false, leading: 0.35em, spacing: 16pt)
  #text(size: 46pt, weight: "bold", hyphenate: false, ${txt(titulo.replace(" à ", " à\n"))})
  #v(7pt)
  #text(size: 21pt, hyphenate: false, ${txt(subtitulo)})
  #v(9pt)
  #line(length: 4cm, stroke: 3pt + rgb("#e0533d"))
  #v(1fr)
  #text(size: 20pt)[Rodrigo Martins Pagliares]
]
#page(header: none, footer: none)[
  #text(size: 1.7em, weight: "bold")[Sumário]
  #v(0.8em)
  #show outline.entry.where(level: 1): it => { v(0.7em, weak: true); strong(it) }
  #outline(title: none, depth: 2, indent: 1.2em)
  #v(1.5em)
  Este livro reúne, em português e de forma organizada, os principais conteúdos da bibliografia da disciplina: oito obras, cinco delas em inglês. Ele foi pensado para quem acaba de entrar na universidade, com um percurso que facilita os primeiros passos na área e diminui a barreira da língua.

  O texto é atualizado constantemente. Esta versão é de ${data}. A mais recente está em #link(${txt(site + "livro/")}).

  Foto da capa: #link("https://unsplash.com/photos/a-tree-with-red-berries-wg_9DiU1mSk")[Projeto Café Gato-Mourisco], no Unsplash.
]
// Recuo na primeira linha dos parágrafos, inclusive o primeiro depois de um título.
// Fica depois da capa e do sumário, que não têm recuo, e não vale para listas,
// tabelas, figuras, citações e blocos (caixas e assinatura).
#set par(first-line-indent: (amount: 1.25em, all: true))
#let sem-recuo(it) = { set par(first-line-indent: 0pt); it }
#show heading: sem-recuo
#show list: sem-recuo
#show enum: sem-recuo
#show table: sem-recuo
#show figure: sem-recuo
#show quote: sem-recuo
// Trechos em destaque (> no texto): recuados, com um traço à esquerda, como no site.
#show quote.where(block: true): it => block(width: 100%, above: 1.4em, below: 1.4em, inset: (left: 1.2em, right: 1.2em, y: 0.3em), stroke: (left: 2.5pt + rgb("#ced3dc")), it.body)
#show block: sem-recuo
`;

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "livro-pdf-"));
try {
  fs.cpSync(path.join(raiz, "livro"), tmp, { recursive: true, filter: (f) => !f.endsWith(".qmd") || /^\d/.test(path.basename(f)) });
  // Os filtros que numeram os subtítulos (1.1.1) e as tabelas e figuras são os mesmos do site. O das
  // figuras lê as seções, copiadas acima, para saber a ordem. O _metadata.yml é só do site.
  fs.rmSync(path.join(tmp, "_metadata.yml"), { force: true });
  for (const filtro of ["livro-numeracao.lua", "livro-legendas.lua"]) fs.copyFileSync(path.join(raiz, "recursos", filtro), path.join(tmp, filtro));
  fs.copyFileSync(path.join(raiz, "recursos/capa/livro-capa.jpg"), path.join(tmp, "livro-capa.jpg"));
  fs.writeFileSync(path.join(tmp, "cabecalho.typ"), cabecalho);
  fs.writeFileSync(path.join(tmp, "capa.typ"), capa);
  fs.writeFileSync(path.join(tmp, "livro.qmd"), `---
lang: pt-BR
engine: markdown
filters:
  - livro-numeracao.lua
  - livro-legendas.lua
format:
  typst:
    papersize: a4
    margin: {x: 2.5cm, y: 2.5cm}
    fontsize: 11pt
    mainfont: "Libertinus Serif"
    shift-heading-level-by: 0
    include-in-header: cabecalho.typ
    include-before-body: capa.typ
---
${corpo}`);
  execFileSync(quarto, ["render", "livro.qmd"], { cwd: tmp, stdio: ["ignore", "inherit", "inherit"] });
  fs.mkdirSync(path.dirname(saida), { recursive: true });
  fs.copyFileSync(path.join(tmp, "livro.pdf"), saida);
} finally {
  fs.rmSync(tmp, { recursive: true, force: true });
}
console.log(`${path.relative(process.cwd(), saida)}: ${capitulos.length} capítulos, ${capitulos.reduce((n, c) => n + c.secoes.length, 0)} seções`);
