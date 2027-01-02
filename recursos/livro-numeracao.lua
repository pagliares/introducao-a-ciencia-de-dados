-- Numera os subtítulos das seções do livro: na seção 1.1, o primeiro vira 1.1.1.
-- O número da seção vem do título dela, no site (título da página) e no PDF
-- (título de nível 2 criado por scripts/livro-pdf.js). O nível seguinte fica sem
-- número, assim como as partes que se repetem no fim de toda seção.
local SEM_NUMERO = { ["Exercícios de fixação"] = true, Pratique = true, Respostas = true, Resumo = true, Fontes = true }

local function numero(inlines)
  return inlines and pandoc.utils.stringify(inlines):match("^(%d+%.%d+) ")
end

function Pandoc(doc)
  local secao, nivel, n = numero(doc.meta.title), 1, 0
  -- Só os títulos no corpo do texto: os que ficam dentro de caixas não contam.
  for _, b in ipairs(doc.blocks) do
    if b.t == "Header" then
      local novo = numero(b.content)
      if novo then
        secao, nivel, n = novo, b.level, 0
      elseif secao and b.level <= nivel then
        secao = nil
      elseif secao and b.level == nivel + 1 and not SEM_NUMERO[pandoc.utils.stringify(b.content)] then
        n = n + 1
        b.content:insert(1, pandoc.Str(secao .. "." .. n))
        b.content:insert(2, pandoc.Space())
      end
    end
  end
  return doc
end
