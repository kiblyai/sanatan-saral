#!/usr/bin/env python3
"""Build the pages of the prayers and aartis in tools/hymns/<slug>/, and the prayers page. Run from the site root:

    python3 tools/hymns/build.py                 # every hymn, and prayers.html
    python3 tools/split_languages.py             # afterwards: each new page's head script and canonical link

A hymn folder holds:
  text.json        the text, made by make_texts.py from public copies (never typed by hand); SOURCES.md says which
  hymn.py          SLUG, SCRIPT ('awadhi' or 'sanskrit'), SINGLE (True: one page only), YT (YouTube search words)
  langs.py         L[lang]: name, title, desc, h1, lede, eyebrow, intro (paragraphs), note, page_desc, vback, and a
                   label for each kind of verse in the text (refrain, stanza, chaupai, closing, shloka, extra)
  content/en.py    U[id] = dict(roman (Awadhi only), words, tr, simple); content/hi.py the same without roman;
                   content/<code>.py  U[id] = (translation, explanation)
  content/variants.py  V[id] = dict(alt, en, hi): another reading people will meet
A language gets pages when its content file exists. The Hanuman Chalisa has its own builder (tools/hanuman-chalisa/),
which this one is modelled on; its pages are listed on the prayers page too.
"""
import datetime, glob, html, importlib.util, json, os, re, sys, urllib.parse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TOOLS, 'gita'))
import common as CM
from translit import iast


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


GL = module(os.path.join(TOOLS, 'gita', 'langs.py'), 'gitalangs')
SITE = 'https://sanatan.space/'
EN = 'en xg xt xm xa xb xk xl'
DEV = '०१२३४५६७८९'
D2A = str.maketrans(DEV, '0123456789')
BTN_EN = dict(listen='▶ Listen to recitations', wa='Share on WhatsApp', copy='Copy', save='☆ Save', img='🖼 Picture')
SCRIPT = {'gu': 'GUJARATI', 'te': 'TELUGU', 'kn': 'KANNADA', 'ml': 'MALAYALAM', 'bn': 'BENGALI'}
NO_ROMAN = {'hi', 'mr'}


def e(t):
    return html.escape(t, quote=False)


def load(path):
    ns = {}
    exec(open(path, encoding='utf-8').read(), ns)
    return ns


def local(lang, t, sanskrit=False):
    """The Devanagari in Gujarati, Telugu, Kannada, Malayalam or Bengali script (pip install indic_transliteration)."""
    from indic_transliteration import sanscript
    if lang != 'bn':
        t = t.replace('़', '')
    if lang in ('te', 'kn', 'ml') and not sanskrit:
        t = t.replace('ँ', 'ं')
    if lang == 'ml':
        for nasal, group in (('ङ', 'कखगघ'), ('ञ', 'चछजझ'), ('ण', 'टठडढ'), ('न', 'तथदध'), ('म', 'पफबभ')):
            t = re.sub('ं(?=[%s])' % group, nasal + '्', t)
    out = sanscript.transliterate(t, sanscript.DEVANAGARI, getattr(sanscript, SCRIPT[lang]))
    if lang == 'bn':
        out = re.sub(r'(?<=[^\s্])য(?!়)', 'য়', out)
    return out


def num(lang, x):
    d = GL.L.get(lang, {}).get('digits')
    return ''.join(d[int(ch)] if d and ch.isdigit() else ch for ch in str(x))


class Hymn:
    def __init__(self, folder):
        self.dir = folder
        cfg = load(os.path.join(folder, 'hymn.py'))
        self.slug, self.script, self.single, self.yt = cfg['SLUG'], cfg['SCRIPT'], cfg['SINGLE'], cfg['YT']
        self.parent = cfg.get('PARENT', 'prayers.html')     # the page above the hub; only prayers.html hubs are listed there
        self.keep = set(cfg.get('KEEP', []))
        self.chapter = cfg.get('CHAPTER')                  # verse pages written by hand elsewhere: linked to, not rewritten
        self.text = json.load(open(os.path.join(folder, 'text.json'), encoding='utf-8'))['units']
        self.ids = [u['id'] for u in self.text]
        self.L = load(os.path.join(folder, 'langs.py'))['L']
        vp = os.path.join(folder, 'content', 'variants.py')
        self.var = load(vp)['V'] if os.path.exists(vp) else {}
        self.content = {}
        for lang in CM.ORDER:
            p = os.path.join(folder, 'content', lang + '.py')
            if lang in self.L and os.path.exists(p):
                self.content[lang] = {k: (dict(tr=v[0], simple=v[1]) if isinstance(v, tuple) else v) for k, v in load(p)['U'].items()}
        self.langs = [l for l in CM.ORDER if l in self.content]
        self.image = SITE + 'og/%s.png?v=1' % self.slug

    # ---- checks ----
    def check(self):
        bad = []
        for l, C in self.content.items():
            if set(C) != set(self.ids):
                bad.append('%s %s: missing %s, extra %s' % (self.slug, l, sorted(set(self.ids) - set(C)), sorted(set(C) - set(self.ids))))
        for u in self.text:
            whole = ' '.join(u['lines']).replace('- ', '').replace('-', '')     # a compound split over two lines is one word
            for l, C in self.content.items():
                for w, _ in C.get(u['id'], {}).get('words', []):
                    for tok in w.replace('-', ' ').split():
                        if tok not in whole:
                            bad.append('%s %s %s: "%s" is not in the text' % (self.slug, l, u['id'], tok))
            if self.script == 'awadhi' and 'en' in self.content and len(self.content['en'][u['id']].get('roman', [])) != len(u['lines']):
                bad.append('%s en %s: give one Roman line for each line of the text' % (self.slug, u['id']))
        if bad:
            raise SystemExit('\n'.join(bad))

    # ---- words ----
    def W(self, lang, key):
        if key in BTN_EN:
            return BTN_EN[key] if lang == 'en' else GL.L[lang][key]
        if key in CM.C[lang]:
            return CM.C[lang][key]
        return self.L[lang][key]

    def label(self, lang, u):
        t = self.L[lang]['labels'][u['kind']]
        return t.format(n=num(lang, u['id'].replace('-', '.'))) if '{n}' in t else t

    def parent_name(self, lang):
        return self.L[lang].get('parent_name') or self.W(lang, 'kicker')

    def page_of(self, uid):
        return '%s-%s.html' % (self.slug, uid)

    def dev_html(self, u):
        return self._dev_html(u).replace(' ।', '\u00a0।').replace(' ॥', '\u00a0॥')   # keep the danda with its word

    def _dev_html(self, u):
        L = list(u['lines'])
        last = u['id'].split('-')[-1]
        n = ('॥%s॥' % ''.join(DEV[int(c)] for c in last)) if last.isdigit() else '॥'
        if u['kind'] == 'mantra':       # lines carry the source's own dandas
            return '<br/>'.join(L) + ' ' + n
        if u['kind'] == 'shanti':
            return '<br/>'.join(L)
        if u['kind'] == 'shloka':
            return '%s<br/>%s ।<br/>%s<br/>%s %s' % (L[0], L[1], L[2], L[3], n)
        if len(L) == 2:
            return '%s ।<br/>%s %s' % (L[0], L[1], n)
        return '<br/>'.join(L) + ' ' + n

    def roman_lines(self, lang, u):
        """The line under the Devanagari: the reader's own script, or Roman letters, or nothing (Hindi, Marathi)."""
        if lang in NO_ROMAN:
            return None
        if lang in SCRIPT:
            return [local(lang, x, self.script == 'sanskrit') for x in self.dev_html(u).split('<br/>')]
        if self.script == 'sanskrit':
            return [iast(x.replace('-', '')).translate(D2A) for x in u['lines']]     # pluta ३ → 3
        return self.content['en'][u['id']]['roman']

    # ---- page parts ----
    def sp(self, lang, t):
        return '<span class="%s">%s</span>' % (EN if lang == 'en' else lang, e(t))

    def cls(self, lang):
        return EN if lang == 'en' else lang

    def article(self, lang, u, full, link):
        C = self.content[lang][u['id']]
        sp = lambda t: self.sp(lang, t)
        name = self.W(lang, 'name')
        src = ('<a class="src" href="%s">%s</a>' % (href(lang, self.page_of(u['id'])), sp(self.W(lang, 'meaning') + ' →'))) if link \
            else ('<span class="src">%s</span>' % sp(name))
        out = ('<article class="verse" id="v-%s-%s">\n' % (self.slug, u['id'])
               + '<div class="v-head"><h3>%s</h3>%s</div>\n' % (sp(self.label(lang, u)), src)
               + '<p class="skt">%s</p>\n' % self.dev_html(u))
        r = self.roman_lines(lang, u)
        if r:
            if lang in SCRIPT:
                out += '<p class="%s" style="line-height:1.8;color:var(--ink-2);font-size:1.05rem">%s</p>\n' % (lang, '<br/>'.join(e(x) for x in r))
            else:
                out += '<p class="iast">%s</p>\n' % '<br/>'.join(e(x) for x in r)
        if u['kind'] == 'extra':
            out += '<p class="note">%s</p>\n' % sp(self.W(lang, 'extra_note'))
        if full and C.get('words'):
            out += ('<details class="words" open data-plain><summary>%s</summary><dl>%s</dl></details>\n'
                    % (sp(self.W(lang, 'words')), ''.join('<dt>%s</dt><dd>%s</dd>' % (e(a), sp(b)) for a, b in C['words'])))
        tr_div = '<div class="tr">' if self.single else '<div>'     # a one-page hymn shows its translation (vpage hides bare divs)
        out += '%s<span class="label">%s</span><p class="%s">%s</p></div>\n' % (tr_div, sp(self.W(lang, 'tr')), self.cls(lang), e(C['tr']))
        if full and C.get('simple'):
            out += '<div class="simple"><span class="label">%s</span><p class="%s">%s</p></div>\n' % (sp(self.W(lang, 'simple')), self.cls(lang), e(C['simple']))
        if full and u['id'] in self.var:
            v = self.var[u['id']]
            note = v.get(lang, '')
            out += ('<div class="note"><span class="label">%s</span><p lang="hi" style="font-family:var(--f-skt,serif);font-size:1.1rem;color:var(--ink);margin:.25rem 0">%s</p>%s</div>\n'
                    % (sp(self.W(lang, 'alt')), '<br/>'.join(e(x) for x in v['alt'].split(' / ')), ('<p class="%s">%s</p>' % (self.cls(lang), e(note))) if note else ''))
        q = urllib.parse.quote_plus('%s %s' % (self.yt, '' if self.single else self.label('en', u) if 'en' in self.content else ''))
        out += ('<p class="listen"><a href="https://www.youtube.com/results?search_query=%s" rel="noopener" target="_blank">%s</a>' % (q.strip('+'), sp(self.W(lang, 'listen')))
                + '<a class="share-wa" href="https://wa.me/" rel="noopener" target="_blank">%s</a>' % sp(self.W(lang, 'wa'))
                + '<button class="share-copy" type="button">%s</button><button class="v-save" type="button">%s</button>' % (sp(self.W(lang, 'copy')), sp(self.W(lang, 'save')))
                + '<button class="v-img" type="button">%s</button></p></article>' % sp(self.W(lang, 'img')))
        return out

    def verse_page(self, lang, i):
        u = self.text[i]
        C = self.content[lang][u['id']]
        page = self.page_of(u['id'])
        name = self.W(lang, 'name')
        first = self.roman_lines(lang, u)[0] if lang in ('en', 'ta') or lang in SCRIPT else u['lines'][0]
        first = first.rstrip(' ।॥-').split(',')[0]
        if self.parent != 'prayers.html' and len(first.split()) > 6:     # Upanishad prose: a long first line
            first = ' '.join(first.split()[:5]) + '…'
        headline = '%s %s: %s' % (name, self.label(lang, u), first)
        title = '%s – %s' % (headline, self.W(lang, 'meaning'))
        desc = shorten(C['tr']) + self.W(lang, 'page_desc')
        hub = href(lang, self.slug + '.html')
        crumbs = [(self.W(lang, 'home'), url(lang, '')), (self.parent_name(lang), url(lang, self.parent)),
                  (name, url(lang, self.slug + '.html')), (headline, url(lang, page))]
        s = head(furniture(lang), lang, page, title, desc, headline, crumbs, self.image, self.langs)
        s = sub1(r'<p class="kicker">.*?</p>', '<p class="kicker"><a href="%s#v-%s-%s" style="color:inherit">%s</a></p>' % (hub, self.slug, u['id'], self.sp(lang, name)), s, 'kicker')
        s = sub1(r'<h1>.*?</h1>', '<h1>%s</h1>' % self.sp(lang, headline), s, 'h1')
        s = sub1(r'<p class="lede[^"]*">.*?</p>', '<p class="lede %s">%s</p>' % (self.cls(lang), e(C['tr'])), s, 'lede')
        nav = ''
        if i > 0:
            nav += '<a class="vnav-prev" href="%s">%s</a>' % (href(lang, self.page_of(self.ids[i - 1])), self.sp(lang, '← ' + self.label(lang, self.text[i - 1])))
        if i < len(self.text) - 1:
            nav += '<a class="vnav-next" href="%s">%s</a>' % (href(lang, self.page_of(self.ids[i + 1])), self.sp(lang, self.label(lang, self.text[i + 1]) + ' →'))
        main = ('<main class="wrap vpage">\n<section class="stack">\n' + self.article(lang, u, True, False) + '\n</section>\n'
                + '<nav class="vnav" aria-label="More verses">%s</nav>\n' % nav
                + '<p class="vback"><a class="more" href="%s#v-%s-%s">%s</a></p>\n</main>' % (hub, self.slug, u['id'], self.sp(lang, self.W(lang, 'vback'))))
        return page, sub1(r'<main class="wrap vpage">.*?</main>', main, s, 'main')

    def hub_page(self, lang):
        page = self.slug + '.html'
        name = self.W(lang, 'name')
        crumbs = [(self.W(lang, 'home'), url(lang, '')), (self.parent_name(lang), url(lang, self.parent)), (name, url(lang, page))]
        s = head(furniture(lang), lang, page, self.W(lang, 'title'), self.W(lang, 'desc'), self.W(lang, 'title'), crumbs, self.image, self.langs)
        s = sub1(r'<p class="kicker">.*?</p>', '<p class="kicker"><a href="%s" style="color:inherit">%s</a></p>' % (href(lang, self.parent), self.sp(lang, self.parent_name(lang))), s, 'kicker')
        s = sub1(r'<h1>.*?</h1>', '<h1>%s</h1>' % self.sp(lang, self.W(lang, 'h1')), s, 'h1')
        s = sub1(r'<p class="lede[^"]*">.*?</p>', '<p class="lede %s">%s</p>' % (self.cls(lang), e(self.W(lang, 'lede'))), s, 'lede')
        toc = '' if self.single else '<div class="toc">%s</div>\n' % ''.join(
            '<a href="#v-%s-%s">%s</a>' % (self.slug, u['id'], e(num(lang, u['id'].replace('-', '.')) if re.fullmatch(r'[\d-]+', u['id']) else self.label(lang, u))) for u in self.text)
        main = ('<main class="wrap">\n<section id="verses">\n<div class="sec-head">\n'
                + '<p class="eyebrow">%s</p>\n' % self.sp(lang, self.W(lang, 'eyebrow'))
                + '<h2>%s</h2>\n' % self.sp(lang, name)
                + ''.join('<p class="%s">%s</p>\n' % (self.cls(lang), p) for p in self.W(lang, 'intro'))
                + '</div>\n' + toc
                + '<div class="stack" style="margin-top:1.2rem">\n'
                + '\n'.join(self.article(lang, u, self.single, not self.single) for u in self.text) + '\n</div>\n'
                + '<p class="note" style="margin-top:1.4rem">%s</p>\n' % self.sp(lang, self.W(lang, 'note'))
                + '<p style="margin-top:1rem"><a class="more" href="%s">%s</a></p>\n</section>\n</main>' % (href(lang, self.parent), self.sp(lang, self.parent_name(lang) + ' →')))
        return page, sub1(r'<main class="wrap vpage">.*?</main>', main, s, 'main')

    def build(self):
        self.check()
        urls = []
        for lang in self.langs:
            page, s = self.hub_page(lang)
            write(lang, page, s); urls.append(url(lang, page))
            if not self.single:
                for i in range(len(self.text)):
                    if self.text[i]['id'] in self.keep:
                        self.patch_kept(lang, i)
                        continue
                    page, s = self.verse_page(lang, i)
                    write(lang, page, s); urls.append(url(lang, page))
        return urls

    def patch_kept(self, lang, i):
        """A verse page written by hand for another part of the site keeps its own text; below it goes a second row of
        links, to the verses before and after it here and to this hub (between markers, so a rebuild replaces it)."""
        u = self.text[i]
        path = self.page_of(u['id']) if lang == 'en' else os.path.join(lang, self.page_of(u['id']))
        if not os.path.exists(path):
            return
        s = open(path, encoding='utf-8').read()
        s = re.sub(r'<!--series:%s-->.*?<!--/series-->\n' % re.escape(self.slug), '', s, flags=re.S)
        nav = ''
        if i > 0:
            nav += '<a class="vnav-prev" href="%s">%s</a>' % (href(lang, self.page_of(self.ids[i - 1])), self.sp(lang, '← ' + self.label(lang, self.text[i - 1])))
        if i < len(self.text) - 1:
            nav += '<a class="vnav-next" href="%s">%s</a>' % (href(lang, self.page_of(self.ids[i + 1])), self.sp(lang, self.label(lang, self.text[i + 1]) + ' →'))
        block = ('<!--series:%s--><nav class="vnav" aria-label="%s">%s</nav>\n' % (self.slug, html.escape(self.W(lang, 'name')), nav)
                 + '<p class="vback"><a class="more" href="%s#v-%s-%s">%s</a></p><!--/series-->\n' % (href(lang, self.slug + '.html'), self.slug, u['id'], self.sp(lang, self.W(lang, 'vback'))))
        k = s.index('</main>')
        write(lang, self.page_of(u['id']), s[:k] + block + s[k:])

    def search_entries(self):
        page = self.slug + '.html'
        hi = self.content.get('hi', {})
        out = []
        for u in self.text:
            r = self.roman_lines('en', u)
            out.append({'page': page, 'id': 'v-%s-%s' % (self.slug, u['id']),
                        't_en': self.label('en', u), 't_hi': self.label('hi', u) if hi else '',
                        'r_en': self.L['en']['name'], 'r_hi': self.L['hi']['name'],
                        'skt': self.dev_html(u).replace('<br/>', '\n'), 'iast': ' | '.join(r),
                        'tr_en': self.content['en'][u['id']]['tr'], 'tr_hi': hi[u['id']]['tr'] if hi else '',
                        's_en': '', 's_hi': '', 'words': []})
        return out


# ---------- shared page helpers ----------

def href(lang, page):
    return page if lang == 'en' else '/%s/%s' % (lang, page)


def url(lang, page):
    return SITE + ('' if lang == 'en' else lang + '/') + page


def sub1(pattern, repl, s, what):
    new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('template changed: could not find ' + what)
    return new


def shorten(t, limit=150):
    return t if len(t) <= limit else t[:limit].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def furniture(lang):
    return open('dvadasha-jyotirlinga-stotram.html' if lang == 'en' else '%s/dvadasha-jyotirlinga-stotram.html' % lang, encoding='utf-8').read()


def head(s, lang, page, title, desc, headline, crumbs, image, langs):
    u = url(lang, page)
    site = re.search(r'<title>.*\| ([^<]*)</title>', s).group(1)
    full = '%s | %s' % (title, site)
    s = sub1(r'<title>.*?</title>', '<title>%s</title>' % e(full), s, 'title')
    s = sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc), s, 'description')
    s = sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % u, s, 'canonical')
    s = sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % u, s, 'og:url')
    s = sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % html.escape(full), s, 'og:title')
    s = sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % html.escape(desc), s, 'og:description')
    s = sub1(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="%s">' % image, s, 'og:image')
    s = sub1(r'<meta name="twitter:image" content="[^"]*">', '<meta name="twitter:image" content="%s">' % image, s, 'twitter:image')
    js = lambda d: json.dumps(d, ensure_ascii=False).replace('</', '<\\/')
    art = {"@context": "https://schema.org", "@type": "Article", "headline": headline, "description": desc, "url": u,
           "inLanguage": lang, "image": image, "isPartOf": {"@type": "WebSite", "name": site, "url": SITE}, "mainEntityOfPage": u}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": it} for i, (n, it) in enumerate(crumbs)]}
    s = sub1(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "Article".*?</script>',
             '<script type="application/ld+json">%s</script>' % js(art), s, 'article data')
    s = sub1(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>',
             '<script type="application/ld+json">%s</script>' % js(bc), s, 'breadcrumb data')
    s = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', s)
    block = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, url(l, page)) for l in langs)
    block += '<link rel="alternate" hreflang="x-default" href="%s">\n' % url('en', page)
    s = s.replace('</head>', block + '</head>', 1)
    return re.sub(r'<meta content="[a-z]{2}_[A-Z]{2}" property="og:locale:alternate"/>\n', '', s)


def write(lang, page, s):
    path = page if lang == 'en' else os.path.join(lang, page)
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != s:
        open(path, 'w', encoding='utf-8').write(s)


# ---------- the prayers page ----------

def prayer_list():
    """(slug, {lang: (name, lede)}) for the Hanuman Chalisa and every hymn here, in the order they are listed."""
    hc = module(os.path.join(TOOLS, 'hanuman-chalisa', 'langs.py'), 'hclangs').L
    items = [('hanuman-chalisa', {l: (hc[l]['name'], hc[l]['lede']) for l in hc if os.path.exists(href(l, 'hanuman-chalisa.html').lstrip('/'))})]
    for h in HYMNS:
        if h.parent == 'prayers.html':
            items.append((h.slug, {l: (h.L[l]['name'], h.L[l]['lede']) for l in h.langs}))
    return items


def prayers_page(lang):
    page = 'prayers.html'
    W = CM.C[lang]
    cls = EN if lang == 'en' else lang
    sp = lambda t: '<span class="%s">%s</span>' % (cls, e(t))
    crumbs = [(W['home'], url(lang, '')), (W['kicker'], url(lang, page))]
    s = head(furniture(lang), lang, page, W['p_title'], W['p_desc'], W['p_title'], crumbs, SITE + 'og/prayers.png?v=1',
             [l for l in CM.ORDER if l == 'en' or os.path.isdir(l)])
    s = sub1(r'<p class="kicker">.*?</p>', '<p class="kicker">%s</p>' % sp(W['kicker']), s, 'kicker')
    s = sub1(r'<h1>.*?</h1>', '<h1>%s</h1>' % sp(W['p_h1']), s, 'h1')
    s = sub1(r'<p class="lede[^"]*">.*?</p>', '<p class="lede %s">%s</p>' % (cls, e(W['p_lede'])), s, 'lede')
    cards = ''
    for slug, names in prayer_list():
        n, lede = names.get(lang) or names['en']
        l2 = lang if lang in names else 'en'
        cards += ('<article class="verse"><div class="v-head"><h3><a href="%s" style="color:inherit;text-decoration:none">%s</a></h3></div>'
                  '<p class="%s">%s</p><p><a class="more" href="%s">%s</a></p></article>\n'
                  % (href(l2, slug + '.html'), sp(n), cls, e(lede), href(l2, slug + '.html'), sp(W['p_open'])))
    main = '<main class="wrap">\n<section>\n<div class="stack">\n' + cards + '</div>\n</section>\n</main>'
    return page, sub1(r'<main class="wrap vpage">.*?</main>', main, s, 'main')


# ---------- site files ----------

def update_sitemap(urls):
    s = open('sitemap.xml', encoding='utf-8').read()
    today = datetime.date.today().isoformat()
    add = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, today) for u in urls if '<loc>%s</loc>' % u not in s)
    if add:
        open('sitemap.xml', 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>'))


def update_search():
    s = open('search-index.js', encoding='utf-8').read()
    i, j = s.index('{'), s.rindex('}') + 1
    d = json.loads(s[i:j])
    for h in HYMNS:
        page = h.slug + '.html'
        d['pages'][page] = [h.L['en']['name'], h.L['hi']['name']]
        d['verses'] = [x for x in d['verses'] if x.get('page') != page] + h.search_entries()
    d['pages']['prayers.html'] = [CM.C['en']['p_h1'], CM.C['hi']['p_h1']]
    open('search-index.js', 'w', encoding='utf-8').write(s[:i] + json.dumps(d, ensure_ascii=False) + s[j:])


def update_llms():
    s = open('llms.txt', encoding='utf-8').read()
    lines = s.split('\n')
    groups = [('hanuman-chalisa.html', [('prayers', CM.C['en']['p_title'], CM.C['en']['p_desc'])]
               + [(h.slug, h.L['en']['title'], h.L['en']['desc']) for h in HYMNS if h.parent == 'prayers.html'])]
    for parent in sorted({h.parent for h in HYMNS} - {'prayers.html'}):
        groups.append((parent, [(h.slug, h.L['en']['title'], h.L['en']['desc']) for h in HYMNS if h.parent == parent]))
    for after, items in groups:
        anchor = next(k for k, l in enumerate(lines) if '(%s%s)' % (SITE, after) in l)
        add = ['- [%s](%s%s.html): %s' % (t, SITE, slug, d) for slug, t, d in items if '(%s%s.html)' % (SITE, slug) not in s]
        lines[anchor + 1:anchor + 1] = add
    open('llms.txt', 'w', encoding='utf-8').write('\n'.join(lines))


def link_home():
    """Under the Hanuman Chalisa line in the home page's "Key mantras" section, a line to the prayers page."""
    for lang in CM.ORDER:
        path = 'index.html' if lang == 'en' else '%s/index.html' % lang
        if not os.path.exists(path):
            continue
        s = open(path, encoding='utf-8').read()
        if 'href="%s"' % href(lang, 'prayers.html') in s:
            continue
        m = re.search(r'<p><a class="more" href="[^"]*hanuman-chalisa\.html">.*?</a></p>\n', s)
        if not m:
            print('  home link not added in', path); continue
        cls = EN if lang == 'en' else lang
        line = '<p><a class="more" href="%s"><span class="%s">%s →</span></a></p>\n' % (href(lang, 'prayers.html'), cls, e(CM.C[lang]['p_h1']))
        open(path, 'w', encoding='utf-8').write(s[:m.end()] + line + s[m.end():])


def link_parents():
    """In a parent page other than prayers.html, a line under each hymn's chapter (hymn.py CHAPTER, langs.py from_parent)."""
    for h in HYMNS:
        if h.parent == 'prayers.html':
            continue
        for lang in h.langs:
            path = h.parent if lang == 'en' else '%s/%s' % (lang, h.parent)
            if not os.path.exists(path):
                continue
            s = open(path, encoding='utf-8').read()
            mark = '<!--full:%s-->' % h.slug
            line = '%s<p style="margin-top:.9rem"><a class="more" href="%s">%s</a></p>\n' % (mark, href(lang, h.slug + '.html'), h.sp(lang, h.L[lang]['from_parent']))
            s = re.sub(re.escape(mark) + r'.*?\n', '', s)
            i = s.index('<div class="chapter" id="%s">' % h.chapter)
            j = s.find('<div class="chapter"', i + 10)
            j = s.rindex('</div>', i, j if j > 0 else s.index('</main>'))
            write(lang, h.parent, s[:j] + line + s[j:])


HYMNS = [Hymn(d) for d in sorted(glob.glob(os.path.join(HERE, '*'))) if os.path.exists(os.path.join(d, 'hymn.py'))
         and os.path.exists(os.path.join(d, 'content', 'en.py')) and os.path.exists(os.path.join(d, 'content', 'hi.py'))]
ORDER_PREF = ['durga-chalisa', 'om-jai-jagdish-hare', 'shiv-tandav-stotram', 'ganesh-aarti', 'isha-upanishad', 'kena-upanishad', 'mandukya-upanishad']
HYMNS.sort(key=lambda h: ORDER_PREF.index(h.slug) if h.slug in ORDER_PREF else 99)


def main():
    urls = []
    for h in HYMNS:
        urls += h.build()
    for lang in [l for l in CM.ORDER if l == 'en' or os.path.isdir(l)]:
        page, s = prayers_page(lang)
        write(lang, page, s); urls.append(url(lang, page))
    update_sitemap(urls)
    update_search()
    update_llms()
    link_home()
    link_parents()
    print('%d pages: %s' % (len(urls), ', '.join('%s (%s)' % (h.slug, ' '.join(h.langs)) for h in HYMNS)))


if __name__ == '__main__':
    main()
