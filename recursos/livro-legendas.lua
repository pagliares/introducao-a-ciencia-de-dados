-- Numera tabelas, quadros, gráficos e figuras do livro, por capítulo, e resolve
-- as menções a eles. No texto, cada um vai num bloco cujo nome começa pelo tipo:
--
--   Como mostra o @quadro-tres-v, ...
--
--   ::: {#quadro-tres-v}
--   As três dificuldades descritas por Laney        <- título (primeira linha)
--
--   | ... |
--
--   Fonte: Laney (2001).                            <- notas e fonte (o que vem depois)
--   :::
--
-- No capítulo 2, sai "Quadro 2.1 – As três dificuldades...", e a menção vira um link
-- "Quadro 2.1". A ordem vem dos arquivos N-M-*.qmd da pasta, porque no site cada
-- seção é uma página separada. Por isso, scripts/livro-pdf.js os copia também.
local TIPOS = { quadro = "Quadro", tabela = "Tabela", grafico = "Gráfico", figura = "Figura" }

local function tipo(id) return TIPOS[id:match("^(%a+)%-") or ""] end

local function numera()
  local secoes = {}
  for _, nome in ipairs(pandoc.system.list_directory(".")) do
    local cap, sec = nome:match("^(%d+)%-(%d+)%-.*%.qmd$")
    if cap then secoes[#secoes + 1] = { nome = nome, cap = tonumber(cap), sec = tonumber(sec) } end
  end
  table.sort(secoes, function(a, b)
    if a.cap ~= b.cap then return a.cap < b.cap end
    return a.sec < b.sec
  end)
  local itens, conta = {}, {}
  for _, s in ipairs(secoes) do
    for linha in io.lines(s.nome) do
      local id = linha:match("^:::+ *{#([%w-]+)")
      if id and tipo(id) then
        if itens[id] then error("Nome repetido no livro: " .. id) end
        local chave = tipo(id) .. s.cap
        conta[chave] = (conta[chave] or 0) + 1
        itens[id] = { texto = tipo(id) .. "\u{a0}" .. s.cap .. "." .. conta[chave],
                      pagina = s.nome:gsub("%.qmd$", ".html") }
      end
    end
  end
  return itens
end

local itens = numera()
local pdf = quarto.doc.is_format("typst")
local pagina = pandoc.path.filename(quarto.doc.input_file or ""):gsub("%.qmd$", ".html")

local function item(id)
  return itens[id] or error("O livro não tem nenhum bloco com o nome " .. id)
end

local function Div(div)
  if not tipo(div.identifier) then return nil end
  local titulo, resto = div.content[1], pandoc.Blocks({})
  if not titulo or titulo.t ~= "Para" then error("Falta o título de " .. div.identifier) end
  local conteudo, notas = pandoc.Blocks({}), pandoc.Blocks({})
  for i = 2, #div.content do
    -- O primeiro bloco depois do título é a tabela ou a imagem. O resto são notas.
    (i == 2 and conteudo or notas):insert(div.content[i])
  end
  local rotulo = pandoc.Inlines({ pandoc.Strong(item(div.identifier).texto), pandoc.Str(" – ") })
  rotulo:extend(titulo.content)
  local blocoTitulo = pandoc.Div(pandoc.Plain(rotulo), pandoc.Attr(div.identifier .. "-titulo", { "livro-titulo" }))
  local blocoNotas = pandoc.Div(notas, pandoc.Attr("", { "livro-fonte" }))
  local tabular = tipo(div.identifier) == "Quadro" or tipo(div.identifier) == "Tabela"
  if pdf then
    -- As funções #livro-titulo e #livro-fonte estão em scripts/livro-pdf.js.
    local abre = function(s) return pandoc.RawBlock("typst", s) end
    resto:extend({ abre("#livro-titulo["), blocoTitulo.content[1], abre("]") })
    if tipo(div.identifier) == "Quadro" then
      resto:insert(abre("#livro-quadro["))
      resto:extend(conteudo)
      resto:insert(abre("]"))
    else
      resto:extend(conteudo)
    end
    resto:insert(abre("#livro-fonte["))
    resto:extend(notas)
    resto:insert(abre("]"))
    if not tabular then div.attributes["typst:breakable"] = "false" end
  else
    resto:insert(blocoTitulo)
    resto:extend(conteudo)
    resto:insert(blocoNotas)
    div.classes:extend({ "livro-item", "livro-" .. div.identifier:match("^%a+") })
    div.attributes.role = "figure"
    div.attributes["aria-labelledby"] = div.identifier .. "-titulo"
  end
  div.content = resto
  return div
end

local function Cite(cite)
  local id = cite.citations[1].id
  if not tipo(id) then return nil end
  local alvo = item(id)
  local endereco = ((pdf or alvo.pagina == pagina) and "" or alvo.pagina) .. "#" .. id
  return pandoc.Link(alvo.texto, endereco)
end

return { { Div = Div }, { Cite = Cite } }
