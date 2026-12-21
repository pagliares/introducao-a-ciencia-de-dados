// Gera o "Mapa de progresso": um PDF para o estudante imprimir, fixar na parede
// e marcar com um X cada atividade concluída ao longo do semestre.
// Uso: node scripts/mapa-progresso-pdf.js [arquivo-de-saída]
//      (padrão: _site/mapa-de-progresso.pdf; com --html, grava também o HTML ao lado)
// As atividades vêm das tabelas "Estudo da semana" das páginas das aulas, e as
// entregas e provas, da coluna "Entregas" de _cronograma_tabela.md. Assim, o PDF
// acompanha qualquer mudança no planejamento sem edição à mão.
const { chromium } = require('playwright');
const { readFileSync, writeFileSync, mkdirSync } = require('node:fs');
const { dirname, join, resolve } = require('node:path');
const { execFileSync } = require('node:child_process');

const raiz = resolve(__dirname, '..');
const saida = resolve(process.argv.filter((a) => !a.startsWith('--'))[2] ?? join(raiz, '_site', 'mapa-de-progresso.pdf'));
const gravarHtml = process.argv.includes('--html');

// Atividades genéricas que se repetem toda semana não entram na contagem.
const IGNORAR = [/^Anotar as dúvidas/i];

const texto = (md) => md
  .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
  .replace(/\*\*([^*]+)\*\*/g, '$1')
  .replace(/\*([^*]+)\*/g, '$1')
  .replace(/`([^`]+)`/g, '<code>$1</code>')
  .trim();

const celulas = (linha) => linha.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((c) => c.trim());

// 1. As semanas: período, aulas e a página que traz o Estudo da semana.
const estudo = readFileSync(join(raiz, 'estudo.qmd'), 'utf8');
const semanas = estudo.split('\n')
  .filter((l) => /^\|\s*\d+\s*\|/.test(l))
  .map((l) => {
    const [num, periodo, aulas, foco, onde] = celulas(l);
    const pagina = onde.match(/\((aulas\/aula-\d+\/index\.qmd)/)[1];
    const [a0, a1] = aulas.split(/[–-]/).map(Number);
    return {
      num: Number(num), periodo: periodo.replace(/ a /, ' a '), aulas: a1 ? [a0, a1] : [a0],
      trabalho: /\*\*(Trabalho|Revisão):\*\*/.exec(foco)?.[1], pagina, atividades: [], marcos: [],
    };
  });

// 2. As atividades de cada semana.
for (const s of semanas) {
  const md = readFileSync(join(raiz, s.pagina), 'utf8');
  const secao = md.split(/^## Estudo da semana/m)[1].split(/^## /m)[0];
  for (const l of secao.split('\n')) {
    if (!/^\|/.test(l) || /^\|\s*:?-/.test(l) || /^\|\s*Atividade/.test(l) || /\*\*Total\*\*/.test(l)) continue;
    const [atividade, tempo] = celulas(l);
    if (IGNORAR.some((r) => r.test(atividade))) continue;
    s.atividades.push({ texto: texto(atividade), tempo });
  }
}

// 3. Entregas, provas e seminários, ligados à semana da aula.
const crono = readFileSync(join(raiz, '_cronograma_tabela.md'), 'utf8');
for (const l of crono.split('\n')) {
  if (!/^\|\s*\d+\s*\|/.test(l)) continue;
  const c = celulas(l);
  const aula = Number(c[0]); const data = c[1].split('·')[0].trim(); const entrega = texto(c[5]).replace(/<[^>]+>/g, '');
  if (!/^(Entrega|Prova|Seminário)/.test(entrega)) continue;
  const tipo = entrega.startsWith('Prova') ? 'prova' : entrega.startsWith('Seminário') ? 'seminario' : 'entrega';
  const s = semanas.find((x) => aula >= x.aulas[0] && aula <= (x.aulas[1] ?? x.aulas[0]))
    ?? semanas.find((x) => aula === x.aulas[0] - 1) ?? semanas.at(-1);
  s.marcos.push({ tipo, rotulo: entrega.replace(/ \(.*\)$/, ''), data, aula });
}

// Semanas na primeira folha (a constelação ocupa o topo dela).
const CORTE = 7;
const total = semanas.reduce((n, s) => n + s.atividades.length, 0);
const metas = Array.from({ length: 10 }, (_, k) => Math.ceil(((k + 1) * total) / 10));

// --- Ícones (SVG em linha, para não depender de fontes de emoji) -----------------
const ICONES = {
  entrega: '<svg viewBox="0 0 16 16"><path d="M3 15V1.5M3 2h9l-2.2 3L12 8H3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/></svg>',
  prova: '<svg viewBox="0 0 16 16"><path d="M10.5 2.5l3 3L6 13H3v-3z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
  seminario: '<svg viewBox="0 0 16 16"><rect x="5.5" y="1.5" width="5" height="8" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M3 8a5 5 0 0 0 10 0M8 13v2" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
};

const estrela = (cx, cy, r) => {
  const p = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5; const rr = i % 2 ? r * 0.45 : r;
    p.push(`${(cx + rr * Math.cos(a)).toFixed(1)},${(cy + rr * Math.sin(a)).toFixed(1)}`);
  }
  return p.join(' ');
};

// A constelação: dez estrelas subindo da esquerda para a direita, como uma meta.
function constelacao() {
  const L = 1000; const A = 190;
  const pos = metas.map((_, k) => {
    const x = 50 + (k * (L - 100)) / 9;
    const y = 140 - k * 7 - (k % 2 ? 0 : 24);
    return [x, y];
  });
  // Pontinhos de fundo, fixos (semente própria), no estilo da capa.
  let semente = 2027; const rnd = () => ((semente = (semente * 16807) % 2147483647) / 2147483647);
  const PONTOS = ['#8ecae6', '#2ec4b6', '#9fb6d6', '#ffb703', '#ff6b6b'];
  const fundo = Array.from({ length: 70 }, () =>
    `<circle cx="${(rnd() * L).toFixed(0)}" cy="${(rnd() * A).toFixed(0)}" r="${(0.8 + rnd() * 1.6).toFixed(1)}" fill="${PONTOS[Math.floor(rnd() * PONTOS.length)]}" opacity="0.55"/>`).join('');
  const linha = pos.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(0)},${y.toFixed(0)}`).join(' ');
  const estrelas = pos.map(([x, y], k) => {
    const r = 17 + k * 1.1;
    return `<polygon points="${estrela(x, y, r)}" fill="#fff" stroke="#16345f" stroke-width="2" stroke-linejoin="round"/>
      <text x="${x}" y="${y - r - 7}" class="pct">${(k + 1) * 10}%</text>
      <text x="${x}" y="${y + r + 17}" class="meta">${metas[k]} ✕</text>`;
  }).join('');
  return `<svg class="constelacao" viewBox="0 0 ${L} ${A}">${fundo}
    <path d="${linha}" fill="none" stroke="#2ec4b6" stroke-width="1.6" stroke-dasharray="5 5"/>${estrelas}</svg>`;
}

function cartao(s) {
  const marcos = s.marcos.map((m) => `<div class="marco ${m.tipo}">${ICONES[m.tipo]}<span>${m.rotulo} · ${m.data}</span></div>`).join('');
  const aulas = s.aulas.length > 1 ? `aulas ${s.aulas[0]} e ${s.aulas[1]}` : `aula ${s.aulas[0]}`;
  const etiqueta = s.trabalho ? `<span class="etiqueta ${s.trabalho === 'Revisão' ? 'revisao' : ''}">${s.trabalho}</span>` : '';
  const linhas = s.atividades.map((a) => `<tr><td class="ativ">${a.texto}</td><td class="tempo">${a.tempo.replace(' ', '&nbsp;')}</td><td class="caixa"><span></span></td></tr>`).join('');
  return `<section class="semana">
    <header><span class="num">Semana ${s.num}</span><span class="per">${s.periodo} · ${aulas}</span>${etiqueta}</header>
    ${marcos}<table>${linhas}</table></section>`;
}

// Data da última atualização: o último commit que mudou o planejamento (Estudo da
// semana, páginas das aulas ou cronograma). Sem histórico do Git, usa a data de hoje.
const atualizado = (() => {
  try {
    const iso = execFileSync('git', ['log', '-1', '--format=%cI', '--', 'estudo.qmd', 'aulas/*/index.qmd', '_cronograma_tabela.md'],
      { cwd: raiz, encoding: 'utf8' }).trim();
    if (iso) return new Date(iso);
  } catch { /* sem Git */ }
  return new Date();
})().toLocaleDateString('pt-BR', { timeZone: 'America/Sao_Paulo' });

const html = `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Mapa de progresso</title>
<style>
@page { size: A4 landscape; margin: 9mm 10mm 8mm; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Inter, "Helvetica Neue", Arial, sans-serif; color: #1c2b40; font-size: 8.2pt; line-height: 1.22; }
.topo { display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2.5px solid #0a1830; padding-bottom: 2mm; }
.topo h1 { margin: 0; font-size: 19pt; color: #0a1830; letter-spacing: -0.01em; }
.topo h1 small { display: block; font-size: 8.5pt; font-weight: 500; color: #4a5566; letter-spacing: 0; margin-top: 1mm; }
.topo .nome { font-size: 9pt; color: #4a5566; }
.topo .nome span { display: inline-block; width: 75mm; border-bottom: 1px solid #4a5566; margin-left: 2mm; }
.faixa { display: grid; grid-template-columns: 1fr 64mm; gap: 6mm; align-items: center; margin: 1mm 0 2mm; }
.constelacao { width: 100%; height: auto; display: block; }
.constelacao .pct { font: 700 15px Inter, sans-serif; fill: #0a1830; text-anchor: middle; }
.constelacao .meta { font: 500 12px Inter, sans-serif; fill: #1f9e92; text-anchor: middle; }
.como { font-size: 8pt; color: #1c2b40; border-left: 3px solid #2ec4b6; padding: 1mm 0 1mm 3mm; }
.como p { margin: 0 0 1.4mm; }
.como .assin { color: #4a5566; font-style: italic; margin: 0; }
.legenda { display: flex; gap: 4mm; flex-wrap: wrap; margin-top: 1.5mm; }
.legenda .marco { margin: 0; }
.grade { column-count: 4; column-gap: 4mm; }
.p2 { break-before: page; }
.topo2 { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2.5px solid #0a1830; padding-bottom: 1.5mm; margin-bottom: 3mm; }
.topo2 b { font-size: 12pt; color: #0a1830; }
.topo2 span { color: #4a5566; }
.semana { break-inside: avoid; border: 1px solid #c9d6ea; border-radius: 2.2mm; padding: 1.6mm 2mm 1.2mm; margin-bottom: 2.6mm; }
.semana header { display: flex; align-items: baseline; gap: 1.6mm; border-bottom: 1px solid #e1e8f3; padding-bottom: 0.8mm; margin-bottom: 0.6mm; }
.semana .num { font-weight: 700; font-size: 10pt; color: #0a1830; }
.semana .per { color: #4a5566; font-size: 7.6pt; flex: 1; }
.etiqueta { font-size: 7pt; font-weight: 600; color: #fff; background: #1f9e92; border-radius: 1mm; padding: 0.2mm 1.2mm; }
.etiqueta.revisao { background: #16345f; }
.marco { display: flex; align-items: center; gap: 1mm; font-weight: 600; font-size: 8pt; margin: 0.6mm 0; color: #c0392b; }
.marco svg { width: 3.2mm; height: 3.2mm; flex: none; }
.marco.prova { color: #16345f; } .marco.seminario { color: #b07a00; }
table { width: 100%; border-collapse: collapse; }
td { vertical-align: top; padding: 0.9mm 0; border-bottom: 0.5px dotted #c9d6ea; }
tr:last-child td { border-bottom: 0; }
td.tempo { color: #4a5566; white-space: nowrap; padding-left: 1.2mm; text-align: right; font-size: 7.4pt; }
td.caixa { width: 6mm; padding-left: 1.4mm; }
td.caixa span { display: block; width: 4.2mm; height: 4.2mm; border: 1.2px solid #16345f; border-radius: 0.6mm; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 7.6pt; }
.rodape { position: fixed; bottom: 0; left: 0; right: 0; font-size: 6.4pt; color: #8a8f98; display: flex; justify-content: space-between; }
</style></head><body>
<div class="topo"><h1>Meu mapa de progresso<small>Introdução à Ciência de Dados · 2027/01 · ICSA/UNIFAL-MG, campus Varginha · ${total} atividades em 18 semanas · atualizado em ${atualizado}</small></h1>
<div class="nome">Nome:<span></span></div></div>
<div class="faixa">${constelacao()}
<div class="como">
<p>Imprima as duas folhas e fixe-as lado a lado perto de onde você estuda. A cada atividade concluída, marque um <b>X</b> na caixa.</p>
<p>Quando o total de X chegar ao número embaixo de uma estrela, pinte essa estrela. São ${total} atividades: cada estrela vale 10% do caminho.</p>
<p class="assin">Bons estudos! · Prof. Rodrigo Martins Pagliares</p>
<div class="legenda"><div class="marco entrega">${ICONES.entrega}<span>entrega</span></div><div class="marco prova">${ICONES.prova}<span>prova</span></div><div class="marco seminario">${ICONES.seminario}<span>seminário</span></div></div>
</div></div>
<div class="grade">${semanas.slice(0, CORTE).map(cartao).join('')}</div>
<div class="topo2 p2"><b>Meu mapa de progresso · continuação</b><span>Semanas ${semanas[CORTE].num} a ${semanas.at(-1).num} · atualizado em ${atualizado} · Nome:<span style="display:inline-block;width:60mm;border-bottom:1px solid #4a5566"></span></span></div>
<div class="grade">${semanas.slice(CORTE).map(cartao).join('')}</div>
<div class="rodape"><span>Atividades do Estudo da semana de cada aula · atualizado em ${atualizado}</span><span>pagliares.github.io/introducao-a-ciencia-de-dados</span></div>
</body></html>`;

(async () => {
  mkdirSync(dirname(saida), { recursive: true });
  if (gravarHtml) writeFileSync(saida.replace(/\.pdf$/, '.html'), html);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: saida, preferCSSPageSize: true, printBackground: true });
  await browser.close();
  console.log(`${saida}: ${total} atividades em ${semanas.length} semanas`);
})();
