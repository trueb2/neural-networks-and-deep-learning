function Span(el)
  if el.classes:includes('marginnote') then
    return pandoc.Note(pandoc.Plain(el.content))
  end
  if el.identifier ~= '' and #el.content == 0 then
    return pandoc.RawInline('typst', '#metadata(none)<' .. el.identifier .. '>')
  end
  if el.identifier ~= '' then
    local c = el.content
    table.insert(c, 1, pandoc.RawInline('typst', '#metadata(none)<' .. el.identifier .. '>'))
    return c
  end
end
