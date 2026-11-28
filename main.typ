// Neural Networks and Deep Learning — Michael Nielsen
// Typst edition converted from the archived online book (CC BY-NC 3.0).

#let book-title = "Neural Networks and Deep Learning"
#import "lib.typ": *

#set document(title: book-title, author: "Michael A. Nielsen")
#set page(
  width: 7in, height: 10in,
  margin: (inside: 0.9in, outside: 0.8in, top: 0.95in, bottom: 0.9in),
)
#set text(font: "New Computer Modern", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 1.05em)
#show math.equation: set text(font: "New Computer Modern Math")
#show raw: set text(font: "DejaVu Sans Mono", size: 7.6pt)
#show raw.where(block: true): it => block(
  width: 100%, fill: luma(246), stroke: (left: 2pt + luma(200)),
  inset: (x: 8pt, y: 6pt), radius: 1pt, breakable: true, it)
#show link: it => if type(it.dest) == str { text(fill: accent, it) } else { it }
#set footnote.entry(separator: line(length: 30%, stroke: 0.5pt), gap: 0.5em)
#show footnote.entry: set text(size: 8.6pt)
#show footnote.entry: set par(leading: 0.5em)
#set list(indent: 0.6em, body-indent: 0.5em)
#set enum(indent: 0.6em)
#show quote.where(block: true): set pad(x: 1.5em)

// ---------- headings ----------
#set heading(numbering: none)
#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  set par(justify: false)
  v(1.2in)
  if it.numbering != none {
    text(size: 11pt, tracking: 0.15em, fill: accent, weight: "bold")[CHAPTER #counter(heading).display("1")]
    v(0.4em)
  }
  block(text(size: 22pt, weight: "bold", it.body))
  v(0.3em)
  line(length: 100%, stroke: 0.6pt + luma(160))
  v(1.6em)
}
#show heading.where(level: 2): it => {
  set par(justify: false)
  v(0.9em, weak: true)
  block(sticky: true, below: 0.8em, text(size: 13.5pt, weight: "bold", it.body))
}
#show heading.where(level: 3): it => {
  set par(justify: false)
  v(0.7em, weak: true)
  block(sticky: true, below: 0.6em, text(size: 11pt, weight: "bold", style: "italic", it.body))
}

// ---------- title page ----------
#set page(numbering: none, header: none)
#page(margin: (x: 1in, y: 1.2in))[
  #v(1.5in)
  #align(center)[
    #text(size: 30pt, weight: "bold")[Neural Networks\ and Deep Learning]
    #v(1.2em)
    #line(length: 40%, stroke: 0.8pt + accent)
    #v(1.2em)
    #text(size: 16pt)[Michael Nielsen]
    #v(1fr)
    #text(size: 10pt, fill: luma(90))[Typeset in Typst from the online edition at\ #link("http://neuralnetworksanddeeplearning.com")[neuralnetworksanddeeplearning.com]]
  ]
]

// ---------- copyright page ----------
#page[
  #v(1fr)
  #set text(size: 9pt)
  #set par(justify: false)
  *Neural Networks and Deep Learning*\
  Michael A. Nielsen\
  Determination Press, 2015

  Original online edition: #link("http://neuralnetworksanddeeplearning.com")[http://neuralnetworksanddeeplearning.com]\
  Source snapshot used for this edition: #link("https://web.archive.org/web/20260808075217/http://neuralnetworksanddeeplearning.com/chap1.html")[Internet Archive, 8 August 2026]

  This work is licensed under a Creative Commons Attribution-NonCommercial 3.0 Unported License
  (#link("https://creativecommons.org/licenses/by-nc/3.0/deed.en_GB")[CC BY-NC 3.0]).
  This means you're free to copy, share, and build on this book, but not to sell it.
  The original author is Michael Nielsen; please cite the book as:
  Michael A. Nielsen, "Neural Networks and Deep Learning", Determination Press, 2015.

  This PDF is an unofficial, non-commercial typeset conversion of the online book. The text, equations,
  and figures are reproduced from the online edition. Many figures in the online book are interactive
  JavaScript widgets; in this edition they appear as static snapshots of their initial state (marked
  as such), and the three short videos are shown as a sequence of still frames. Where the text asks
  you to interact with a figure, please visit the online version. Margin notes from the online edition
  appear as footnotes. Code from the book is available at
  #link("https://github.com/mnielsen/neural-networks-and-deep-learning")[github.com/mnielsen/neural-networks-and-deep-learning].
  #v(0.5in)
]

// ---------- contents ----------
#show outline.entry.where(level: 1): it => {
  v(0.9em, weak: true)
  strong(it)
}
#page[
  #outline(title: [Contents], depth: 2, indent: 1.4em)
]
#pagebreak(to: "odd", weak: true)

// ---------- body ----------
#set page(
  numbering: "1",
  header: context {
    let p = here().page()
    let lp = counter(page).get().first()
    // no header on chapter opening pages
    let starts = query(heading.where(level: 1)).filter(h => h.location().page() == p)
    if starts.len() > 0 { return }
    let prev = query(heading.where(level: 1).before(here()))
    let cur = if prev.len() > 0 { prev.last() } else { none }
    set text(size: 8.5pt, fill: luma(90))
    if calc.even(lp) {
      [#counter(page).display() #h(1fr) #emph(book-title)]
    } else {
      let t = if cur == none { [] } else if cur.numbering != none [Chapter #counter(heading).at(cur.location()).first(): #cur.body] else { cur.body }
      [#emph(t) #h(1fr) #counter(page).display()]
    }
    v(-0.3em)
    line(length: 100%, stroke: 0.4pt + luma(180))
  },
  footer: context {
    let p = here().page()
    let starts = query(heading.where(level: 1)).filter(h => h.location().page() == p)
    if starts.len() > 0 { align(center, text(size: 8.5pt, counter(page).display())) }
  },
)
#counter(page).update(1)

#include "chapters/about.typ"
#include "chapters/exercises_and_problems.typ"
#include "chapters/chap1.typ"
#include "chapters/chap2.typ"
#include "chapters/chap3.typ"
#include "chapters/chap4.typ"
#include "chapters/chap5.typ"
#include "chapters/chap6.typ"
#include "chapters/sai.typ"
#include "chapters/acknowledgements.typ"
#include "chapters/faq.typ"
