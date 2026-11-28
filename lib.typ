#let accent = rgb("#2A6EA6")

#let chapter(num, title, lbl) = [
  #counter(heading).update(num - 1)
  #heading(level: 1, numbering: "1", supplement: [Chapter], title) #lbl
]
#let unchapter(title, lbl) = [#heading(level: 1, numbering: none, title) #lbl]

#let fig(path, width: 100%, note: none) = {
  block(width: 100%, above: 1em, below: 1em, breakable: false, align(center, {
    image(path, width: width)
    if note != none {
      v(-0.2em)
      text(size: 8pt, style: "italic", fill: luma(110), note)
    }
  }))
}
#let webnote(body) = block(width: 100%, above: 0.8em, below: 0.8em,
  align(center, text(size: 9pt, style: "italic", fill: luma(110))[\[#body\]]))
#let numeq(tag, body) = math.equation(block: true, numbering: _ => tag, number-align: right + horizon, body.body)
#let nonumeq(body) = body
#let eqgrid(..cells) = block(width: 100%, above: 1em, below: 1em, breakable: true, grid(
  columns: (1fr, auto, auto, auto, 1fr),
  column-gutter: (0pt, 0.35em, 0.35em, 0pt),
  row-gutter: 1.15em,
  align: (col, row) => (left, right, center, left, right).at(col) + horizon,
  ..{
    let c = cells.pos()
    let out = ()
    let i = 0
    while i < c.len() {
      out += ([], c.at(i), c.at(i + 1), c.at(i + 2), c.at(i + 3))
      i += 4
    }
    out
  }
))

