# Neural Networks and Deep Learning (Typst edition)

An unofficial Typst typesetting of Michael Nielsen's
[*Neural Networks and Deep Learning*](http://neuralnetworksanddeeplearning.com).

This repository contains a printable Typst edition of the online book,
converted from an archived snapshot of the site. It is a non-commercial
adaptation and is not endorsed by the author.

**[Download the PDF](https://github.com/trueb2/neural-networks-and-deep-learning/raw/main/neural-networks-and-deep-learning.pdf)** (272 pages, 7.8 MB)

- Original book: <http://neuralnetworksanddeeplearning.com>
- Archive snapshot used for this edition:
  <https://web.archive.org/web/20260808075217/http://neuralnetworksanddeeplearning.com/chap1.html>

![A page from Chapter 2, showing the four backpropagation equations](docs/chap2-backprop-equations-065.png)

The compiled PDF is 272 pages, with a clickable table of contents. All
116 numbered equations keep their original numbers, including (BP1)
through (BP4).

## Building

Install [Typst](https://github.com/typst/typst) (0.13 or later). Then,
from the repository root:

```sh
typst compile main.typ
```

That writes `main.pdf`. To use the book's filename instead, run
`./build.sh`, which is equivalent to:

```sh
typst compile main.typ neural-networks-and-deep-learning.pdf
```

The body typeface is New Computer Modern, which Typst bundles. Code
listings use DejaVu Sans Mono, which is available in most typst
installations and on most desktop systems.

## Figures and videos

Many figures in the online book are interactive JavaScript widgets. In
this PDF they appear as static snapshots of their initial state, with a
caption noting that. The three short videos in Chapter 4 are each shown
as a row of three still frames (start, middle, and end). Where the text
asks you to interact with a figure, use the [online
edition](http://neuralnetworksanddeeplearning.com).

## Regenerating chapter sources (optional)

The Typst chapter files in `chapters/` are already generated. You do
**not** need the steps below to compile the PDF; `typst compile main.typ`
is enough.

To rebuild `chapters/*.typ` from archived HTML, place cleaned page
sources in `clean/` (for example `clean/chap1.html`) and run:

```sh
python3 scripts/convert.py
```

That script expects Python 3 with BeautifulSoup4, lxml, and Pillow, plus
[Pandoc](https://pandoc.org/). It also uses the widget snapshots under
`widgets/` and `widgets_trim/`, and the video frame composites
`widgets/video_*.png`. The helper scripts `scripts/capture_widgets.py`,
`scripts/capture_3d.py`, and `scripts/capture_ids.py` can recapture
widget snapshots from the Wayback Machine if you need to regenerate
those images.

## License

The book content is Copyright © Michael Nielsen, and is licensed under
the [Creative Commons Attribution-NonCommercial 3.0 Unported
License](https://creativecommons.org/licenses/by-nc/3.0/) (CC BY-NC 3.0).
This typeset edition is unofficial and is not endorsed by the author. You
may share and adapt it for non-commercial purposes only, with
attribution. See [LICENSE](LICENSE) for details.

Please cite the original work as: Michael A. Nielsen, "Neural Networks
and Deep Learning", Determination Press, 2015.
