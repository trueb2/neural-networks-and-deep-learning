#!/usr/bin/env python3
"""Convert archived NNDL HTML pages into Typst chapter files."""
import re, os, sys, json, subprocess, html, urllib.parse
from bs4 import BeautifulSoup, NavigableString, Comment
from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PAGES = [  # (file, label, title, chapter number or None)
    ('about', 'about', 'What this book is about', None),
    ('exercises_and_problems', 'exercises_and_problems', 'On the exercises and problems', None),
    ('chap1', 'chap1', 'Using neural nets to recognize handwritten digits', 1),
    ('chap2', 'chap2', 'How the backpropagation algorithm works', 2),
    ('chap3', 'chap3', 'Improving the way neural networks learn', 3),
    ('chap4', 'chap4', 'A visual proof that neural nets can compute any function', 4),
    ('chap5', 'chap5', 'Why are deep neural networks hard to train?', 5),
    ('chap6', 'chap6', 'Deep learning', 6),
    ('sai', 'sai', 'Appendix: Is there a #emph[simple] algorithm for intelligence?', None),
    ('acknowledgements', 'acknowledgements', 'Acknowledgements', None),
    ('faq', 'faq', 'Frequently Asked Questions', None),
]
PAGE_FILES = {p[0] + '.html': p[1] for p in PAGES}
PAGE_FILES['index.html'] = 'titlepage'

INLINE = []   # tex strings for inline math
CELLS = []    # tex strings for display cells
EQS = []      # display equation structures
FIGS = []     # typst code for figures

def san(s):
    s = urllib.parse.unquote(s)
    return re.sub(r'[^A-Za-z0-9_-]', '_', s)

def fix_href(href, cur):
    if not href:
        return href
    if href.startswith(('http://', 'https://', 'mailto:', 'ftp://')):
        return href
    m = re.match(r'^([A-Za-z0-9_]+\.html)?(?:#(.*))?$', href)
    if not m:
        return 'http://neuralnetworksanddeeplearning.com/' + href
    page, frag = m.group(1), m.group(2)
    lab = PAGE_FILES.get(page) if page else cur
    if page and lab is None:
        return 'http://neuralnetworksanddeeplearning.com/' + href
    if frag:
        return '#' + san(lab + '-' + frag)
    return '#' + lab

# ---------------- TeX helpers ----------------
def clean_tex(t):
    t = t.replace('\\lt', '<').replace('\\gt', '>')
    t = re.sub(r'\\nonumber', '', t)
    t = re.sub(r'\{\\rm\s+([^{}]*)\}', r'\\mathrm{\1}', t)
    t = re.sub(r'\\rm\s+([A-Za-z]+)', r'\\mathrm{\1}', t)
    t = t.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '\\&')
    t = re.sub(r'\\mbox\s*\{', r'\\text{', t)
    return t.strip()

def split_top(s, sep):
    """split s at top-level occurrences of sep ('\\\\' or '&')."""
    out, depth, env, i, cur = [], 0, 0, 0, ''
    while i < len(s):
        if s.startswith('\\begin{', i):
            env += 1
        elif s.startswith('\\end{', i):
            env -= 1
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            if sep == '\\\\' and s[i+1] == '\\' and depth == 0 and env == 0:
                out.append(cur); cur = ''; i += 2; continue
            if s[i+1] in '&{}\\%$#_':
                cur += s[i:i+2]; i += 2; continue
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        if sep == '&' and c == '&' and depth == 0 and env == 0:
            out.append(cur); cur = ''; i += 1; continue
        cur += c; i += 1
    out.append(cur)
    return out

def lr_balanced(s):
    return len(re.findall(r'\\left\b', s)) == len(re.findall(r'\\right\b', s))

def add_cell(tex):
    CELLS.append(clean_tex(tex))
    return len(CELLS) - 1

def make_eq(body, cur):
    rows = [r for r in split_top(body, '\\\\')]
    parsed = []
    for r in rows:
        tags = re.findall(r'\\tag\{([^}]*)\}', r)
        r2 = re.sub(r'\\tag\{[^}]*\}', '', r)
        if not r2.strip() and not tags:
            continue
        parsed.append((r2, tags[0] if tags else None))
    if not parsed:
        return None
    cells_ok = all(lr_balanced(c) for r, _ in parsed for c in split_top(r, '&'))
    if len(parsed) == 1 and '&' not in re.sub(r'\\&', '', parsed[0][0]):
        r, tag = parsed[0]
        return {'kind': 'single', 'cell': add_cell(r), 'tag': tag, 'cur': cur}
    if cells_ok:
        out = []
        for r, tag in parsed:
            cs = split_top(r, '&')
            while len(cs) < 3: cs.append('')
            if len(cs) > 3: cs = cs[:2] + ['&'.join(cs[2:])]
            out.append(([add_cell(c) if c.strip() else None for c in cs], tag))
        return {'kind': 'grid', 'rows': out, 'cur': cur}
    # fallback: one equation with typst alignment
    joined = ' \\\\ '.join(r for r, _ in parsed)
    tags = [t for _, t in parsed if t]
    return {'kind': 'aligned', 'cell': add_cell('\\begin{aligned}' + joined.replace('&', '&') + '\\end{aligned}'),
            'tag': tags[0] if tags else None, 'cur': cur}

# ---------------- figures ----------------
def css_width_of(path):
    im = Image.open(path)
    return im.size[0]

def trim(path, outpath, scale):
    im = Image.open(path).convert('RGB')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg).convert('L').point(lambda p: 255 if p > 12 else 0)
    bbox = diff.getbbox()
    if bbox:
        pad = int(8 * scale)
        bbox = (max(0, bbox[0]-pad), max(0, bbox[1]-pad), min(im.size[0], bbox[2]+pad), min(im.size[1], bbox[3]+pad))
        im = im.crop(bbox)
    im.save(outpath)
    return im.size[0] / scale

PT_PER_PX = 0.66
MAXW = 340  # pt cap for figures (~90% of text width)

def fig_code(path, css_px, note=None, k=1.0):
    w = css_px * PT_PER_PX * k
    width = '90%' if w >= MAXW else f'{w:.0f}pt'
    cap = f', note: [{note}]' if note else ''
    FIGS.append(f'#fig("{path}", width: {width}{cap})')
    return 'FIGPH%04dX' % (len(FIGS) - 1)

def note_code(text):
    FIGS.append(f'#webnote[{text}]')
    return 'FIGPH%04dX' % (len(FIGS) - 1)

os.makedirs('widgets_trim', exist_ok=True)

def widget(cur, wid):
    src = f'widgets/{cur}_{wid}.png'
    if os.path.exists(src):
        out = f'widgets_trim/{cur}_{wid}.png'
        css = trim(src, out, 2)
        return fig_code(out, css, 'Static snapshot of an interactive figure in the online version.', k=0.88)
    return note_code('Interactive figure in the online version.')

# ---------------- main per-page conversion ----------------
def convert_page(fname, cur, title, num):
    raw = open(f'clean/{fname}.html', encoding='utf-8').read()
    raw = re.sub(r'<script\b.*?</script>', '', raw, flags=re.S | re.I)
    raw = re.sub(r'<style\b.*?</style>', '', raw, flags=re.S | re.I)
    raw = re.sub(r'<!--.*?-->', '', raw, flags=re.S)
    # cut site chrome: everything up to the end of the sidebar, and the footer
    i = raw.rfind('class="sidebar"')
    j = raw.find('</div>', i) + len('</div>')
    k = raw.find('<div class="footer">')
    raw = '<html><body><div class="section">' + raw[j:k] + '</div></body></html>'
    raw = re.sub(r'((?:name|href|id)=")([^"]*)"', lambda m: m.group(1) + m.group(2).replace('$', '').replace('\\', '') + '"', raw)
    # equation references with hidden margin equations
    raw = re.sub(r'<span id="margin_\d+_reveal" class="equation_link">(.*?)</span>'
                 r'<span id="margin_\d+" class="marginequation"[^>]*><a href="([^"]*)"[^>]*>.*?</a></span>',
                 lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', raw, flags=re.S)
    # protect <pre>
    pres = []
    def keep_pre(m):
        pres.append(m.group(0)); return f'PREPH{len(pres)-1:04d}X'
    raw = re.sub(r'<pre\b.*?</pre>', keep_pre, raw, flags=re.S)
    # display equations
    def disp(m):
        anchor, body = m.group(1), m.group(3)
        eq = make_eq(body, cur)
        if eq is None:
            return ''
        eq['anchor'] = anchor
        EQS.append(eq)
        return f' EQPH{len(EQS)-1:04d}X '
    raw = re.sub(r'(?:<a class="displaced_anchor" name="([^"]+)"></a>)?\s*\\begin\{(eqnarray\*?)\}(.*?)\\end\{eqnarray\*?\}',
                 disp, raw, flags=re.S)
    # inline math
    def inl(m):
        INLINE.append(clean_tex(m.group(1)))
        return f'MATHPH{len(INLINE)-1:05d}X'
    raw = re.sub(r'\$([^$]+?)\$', inl, raw, flags=re.S)
    if '$' in raw:
        print('WARNING stray $ in', fname, file=sys.stderr)
    raw = re.sub(r'PREPH(\d{4})X', lambda m: pres[int(m.group(1))], raw)

    soup = BeautifulSoup(raw, 'lxml')
    sec = soup.find('div', class_='section')
    for sel in ['#toc', 'form', 'input', 'script', 'style', 'link']:
        for t in sec.select(sel):
            t.decompose()
    for t in sec.find_all('p', class_='sidebar'):
        t.decompose()
    # code blocks
    for d in sec.find_all('div', class_='highlight'):
        pre = d.find('pre')
        code = pre.get_text() if pre else d.get_text()
        code = code.rstrip('\n') + '\n'
        first = code.lstrip().split('\n')[0]
        lang = 'sh' if re.match(r'^(git |cd |python |pip |\$ |wget |ipython)', first) else 'python'
        new = soup.new_tag('pre'); c = soup.new_tag('code'); c['class'] = [lang]; c.string = code
        new.append(c); d.replace_with(new)
    # videos
    for v in sec.find_all('video'):
        src = None
        for s in v.find_all('source'):
            if s.get('src', '').endswith('.mp4'): src = s['src']
        base = os.path.splitext(os.path.basename(src))[0] if src else None
        holder = v.parent
        p = f'widgets/video_{base}.png' if base else None
        if p and os.path.exists(p):
            ph = fig_code(p, Image.open(p).size[0] * 0.75, 'Frames from a video in the online version (start, middle, end).')
        else:
            ph = note_code('Video in the online version.')
        holder.replace_with(NavigableString(' ' + ph + ' '))
    for d in sec.find_all('div', class_='videoOverlay'):
        d.decompose()
    # softmax widget table
    for tb in sec.find_all('table'):
        if tb.find(id='slider1'):
            tb.replace_with(NavigableString(' ' + widget(cur, 'softmax') + ' '))
    # canvases / js divs
    for c in sec.find_all('canvas'):
        wid = c.get('id')
        if not wid:
            c.decompose(); continue
        sib = c.find_next_sibling('span')
        if sib is not None and sib.get('id'):
            sib.decompose()
        c.replace_with(NavigableString(' ' + widget(cur, wid) + ' '))
    for d in sec.find_all('div'):
        if d.get('id') and not d.get_text(strip=True) and not d.find('img'):
            anchors = [a.get('name') for a in d.find_all('a') if a.get('name')]
            ph = widget(cur, d['id'])
            for a in anchors:
                sp = soup.new_tag('span'); sp['id'] = san(cur + '-' + a); d.insert_before(sp)
            d.replace_with(NavigableString(' ' + ph + ' '))
    # images
    for im in sec.find_all('img'):
        src = im.get('src', '')
        if 'paypal' in src or 'arrow' in src or 'play.png' in src or not src:
            im.decompose(); continue
        if not os.path.exists(src):
            print('MISSING image', src, file=sys.stderr)
            im.replace_with(NavigableString(' ' + note_code(f'Image {html.escape(src)} unavailable.') + ' '))
            continue
        w = im.get('width')
        px = None
        if w:
            mm = re.match(r'(\d+)', str(w))
            if mm: px = int(mm.group(1))
        if px is None:
            px = css_width_of(src)
            # very large photos: assume displayed at most ~600px
        ph = fig_code(src, px)
        im.replace_with(NavigableString(' ' + ph + ' '))
    for c in sec.find_all('center'):
        c.unwrap()
    # headings
    for h in sec.find_all(['h3', 'h4']):
        a = h.find('a', attrs={'name': True})
        if a is not None:
            h['id'] = san(cur + '-' + a['name']); a.decompose()
        for a in h.find_all('a'):
            a.unwrap()
        h.name = 'h2' if h.name == 'h3' else 'h3'
    # anchors and links
    for a in sec.find_all('a'):
        name = a.get('name') or (a.get('id') if not a.get('href') else None)
        if a.get('href') is not None:
            href = a['href']
            if href == '':
                a.unwrap(); continue
            a.attrs = {'href': fix_href(href, cur)}
            if name:
                sp = soup.new_tag('span'); sp['id'] = san(cur + '-' + name); a.insert_before(sp)
        elif name and re.match(r'eqtn', name):
            a.decompose()
        elif name:
            sp = soup.new_tag('span'); sp['id'] = san(cur + '-' + name); sp['class'] = ['anchor']
            a.insert_before(sp); a.unwrap()
        else:
            a.unwrap()
    # margin notes -> footnotes
    for s in sec.find_all('span', class_='marginnote'):
        prev = s.previous_sibling
        if isinstance(prev, NavigableString) and prev.rstrip().endswith('*'):
            t = str(prev).rstrip()
            prev.replace_with(NavigableString(t[:-1]))
        # strip leading * in note
        for d in s.descendants:
            if isinstance(d, NavigableString) and d.strip():
                if d.lstrip().startswith('*'):
                    d.replace_with(NavigableString(d.lstrip()[1:]))
                break
    for t in sec.find_all(['tt']):
        t.name = 'code'
    # remove remaining ids on non-span elements to avoid pandoc labels
    for t in sec.find_all(True):
        if t.name not in ('span', 'h2', 'h3') and t.get('id'):
            del t['id']
    body = sec.decode_contents()
    with open(f'tmp/{cur}.html', 'w') as f:
        f.write('<html><body>' + body + '</body></html>')

def main():
    os.makedirs('tmp', exist_ok=True)
    os.makedirs('chapters', exist_ok=True)
    for fname, cur, title, num in PAGES:
        start = (len(INLINE), len(EQS), len(FIGS))
        convert_page(fname, cur, title, num)
    # batch-convert math
    md = []
    for i, t in enumerate(INLINE):
        md.append(f'ZZI{i}ZZ\n\n${t}$\n')
    for i, t in enumerate(CELLS):
        md.append(f'ZZC{i}ZZ\n\n$${t}$$\n')
    open('tmp/math.md', 'w').write('\n'.join(md))
    r = subprocess.run(['pandoc', '-f', 'markdown', '-t', 'typst', '--wrap=none', 'tmp/math.md'],
                       capture_output=True, text=True)
    if r.stderr: print('MATH WARN:', r.stderr[:3000], file=sys.stderr)
    out = r.stdout
    parts = re.split(r'^ZZ([IC])(\d+)ZZ$', out, flags=re.M)
    res_i, res_c = {}, {}
    for k in range(1, len(parts), 3):
        kind, idx, val = parts[k], int(parts[k+1]), parts[k+2].strip()
        if kind == 'I':
            v = val
            if v.startswith('$') and v.endswith('$'): v = v[1:-1].strip()
            res_i[idx] = v
        else:
            v = val
            if v.startswith('$') and v.endswith('$'): v = v[1:-1].strip()
            res_c[idx] = v
    missing = [i for i in range(len(INLINE)) if i not in res_i] + [i for i in range(len(CELLS)) if i not in res_c]
    if missing: print('MISSING math', missing[:20], file=sys.stderr)

    def eq_typst(eq):
        cur = eq['cur']
        def lab(tag):
            return san(f'{cur}-eqtn{tag}')
        if eq['kind'] in ('single', 'aligned'):
            body = res_c[eq['cell']]
            if eq['tag']:
                return f'#numeq("({eq["tag"]})", $ {body} $)<{lab(eq["tag"])}>'
            return f'#nonumeq($ {body} $)'
        rows = []
        for cells, tag in eq['rows']:
            cs = []
            for k, c in enumerate(cells):
                if c is None:
                    cs.append('[]')
                else:
                    cs.append(f'$display({res_c[c]})$')
            t = f'[#metadata("eq")<{lab(tag)}>({tag})]' if tag else '[]'
            rows.append(f'  {cs[0]}, {cs[1]}, {cs[2]}, {t},')
        return '#eqgrid(\n' + '\n'.join(rows) + '\n)'

    for fname, cur, title, num in PAGES:
        r = subprocess.run(['pandoc', '-f', 'html-auto_identifiers', '-t', 'typst', '--wrap=none',
                            '--lua-filter', 'scripts/filter.lua', f'tmp/{cur}.html'],
                           capture_output=True, text=True)
        if r.stderr: print(cur, 'PANDOC WARN:', r.stderr[:1000], file=sys.stderr)
        t = r.stdout
        t = re.sub(r'MATHPH(\d{5})X', lambda m: '$' + res_i[int(m.group(1))] + '$', t)
        t = re.sub(r'\s*EQPH(\d{4})X\s*', lambda m: '\n\n' + eq_typst(EQS[int(m.group(1))]) + '\n\n', t)
        t = re.sub(r'\s*FIGPH(\d{4})X\s*', lambda m: '\n\n' + FIGS[int(m.group(1))] + '\n\n', t)
        t = re.sub(r'\n{3,}', '\n\n', t)
        # re-enable smart quotes outside raw code
        segs = re.split(r'(```.*?```|`[^`\n]*`)', t, flags=re.S)
        t = ''.join(s if i % 2 else s.replace("\\'", "'").replace('\\"', '"') for i, s in enumerate(segs))
        if num:
            head = f'#chapter({num}, [{title}], <{cur}>)\n\n'
        else:
            head = f'#unchapter([{title}], <{cur}>)\n\n'
        open(f'chapters/{cur}.typ', 'w').write('#import "../lib.typ": *\n\n' + head + t)
    # validate links
    alltext = {cur: open(f'chapters/{cur}.typ').read() for _, cur, _, _ in PAGES}
    labels = set()
    for t in alltext.values():
        labels |= set(re.findall(r'(?<!\()<([A-Za-z0-9_-]+)>', t))
    bad = set()
    for cur, t in alltext.items():
        def fixlink(m):
            if m.group(1) in labels: return m.group(0)
            bad.add(m.group(1)); return '#box'
        t2 = re.sub(r'#link\(<([A-Za-z0-9_-]+)>\)', fixlink, t)
        open(f'chapters/{cur}.typ', 'w').write(t2)
    print('broken internal links removed:', len(bad), sorted(bad)[:40])
    print('inline', len(INLINE), 'cells', len(CELLS), 'eqs', len(EQS), 'figs', len(FIGS))

main()
