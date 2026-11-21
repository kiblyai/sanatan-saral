#!/usr/bin/env python3
"""Build the Hanuman Chalisa pages. Run from the site root:

    python3 tools/hanuman-chalisa/build.py
    python3 tools/split_languages.py        # afterwards: sets each new page's head script and canonical link

Writes hanuman-chalisa.html (the whole text) and one page per verse (hanuman-chalisa-doha-1.html, -doha-2, -1 … -40,
-closing-doha), in English and in every language that has a content file (content/<code>.py), in that language's
folder. Also adds the pages to the sitemap, the search index, llms.txt and the "Key mantras" section of each home page.
Safe to run again.

The Awadhi text comes from text.json (made by make_text.py from the Gita Press copy, never typed by hand). The page
furniture (head, menu, footer) is copied from each language's dvadasha-jyotirlinga-stotram.html.
"""
import datetime, html, json, os, re, sys, urllib.parse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import langs as LG
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'gita'))
import importlib.util
_spec = importlib.util.spec_from_file_location('gitalangs', os.path.join(os.path.dirname(HERE), 'gita', 'langs.py'))
GL = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(GL)

SITE = 'https://sanatan.space/'
EN = 'en xg xt xm xa xb xk xl'
SLUG = 'hanuman-chalisa'
IMAGE = SITE + 'og/hanuman-chalisa.png?v=1'
DEV_DIGITS = '०१२३४५६७८९'
NO_ROMAN = {'hi', 'mr'}          # readers of these languages read the Devanagari itself
BTN_EN = dict(listen='▶ Listen to recitations', wa='Share on WhatsApp', copy='Copy', save='☆ Save', img='🖼 Picture')


def e(t):
    return html.escape(t, quote=False)


def load(path):
    ns = {}
    exec(open(path, encoding='utf-8').read(), ns)
    return ns


TEXT = json.load(open(os.path.join(HERE, 'text.json'), encoding='utf-8'))['units']
IDS = [u['id'] for u in TEXT]
EN_C = load(os.path.join(HERE, 'content', 'en.py'))['U']
VAR = load(os.path.join(HERE, 'content', 'variants.py'))['V']
LANGS = [l for l in LG.ORDER if l in LG.L and (l == 'en' or os.path.exists(os.path.join(HERE, 'content', l + '.py')))]
CONTENT = {'en': EN_C}
for l in LANGS[1:]:
    # a language file may give each verse as (translation, explanation) instead of a dict
    CONTENT[l] = {k: (dict(tr=v[0], simple=v[1]) if isinstance(v, tuple) else v)
                  for k, v in load(os.path.join(HERE, 'content', l + '.py'))['U'].items()}

# Telugu, Kannada, Malayalam, Gujarati and Bengali pages also give the text in their own script, converted from the
# Devanagari (pip install indic_transliteration). Tamil script cannot show the Awadhi sounds well, so Tamil pages give
# the Roman pronunciation, as English does.
SCRIPT = {'gu': 'GUJARATI', 'te': 'TELUGU', 'kn': 'KANNADA', 'ml': 'MALAYALAM', 'bn': 'BENGALI'}


def local(lang, t):
    from indic_transliteration import sanscript
    if lang != 'bn':
        t = t.replace('\u093c', '')                       # nukta: ड़ ढ़ are written ड ढ in these scripts
    if lang in ('te', 'kn', 'ml'):
        t = t.replace('ँ', 'ं')                            # chandrabindu: written as anusvara
    if lang == 'ml':                                       # Malayalam writes the nasal itself before a consonant: സങ്കട
        for nasal, group in (('ङ', 'कखगघ'), ('ञ', 'चछजझ'), ('ण', 'टठडढ'), ('न', 'तथदध'), ('म', 'पफबभ')):
            t = re.sub('ं(?=[%s])' % group, nasal + '्', t)
    out = sanscript.transliterate(t, sanscript.DEVANAGARI, getattr(sanscript, SCRIPT[lang]))
    if lang == 'bn':                                       # Bengali writes ya after a vowel as য়
        out = re.sub(r'(?<=[^\s্])য(?!়)', 'য়', out)
    return out


def check():
    """Every unit has its content; every Awadhi word in a word list is in the text; Roman lines match the Awadhi."""
    bad = []
    for l, C in CONTENT.items():
        if set(C) != set(IDS):
            bad.append('%s: units missing %s, extra %s' % (l, sorted(set(IDS) - set(C)), sorted(set(C) - set(IDS))))
    for u in TEXT:
        text = ' '.join(u['lines']).split()
        for l, C in CONTENT.items():
            for w, _ in C.get(u['id'], {}).get('words', []):
                for tok in w.split():
                    if tok not in text:
                        bad.append('%s %s: "%s" is not in the text' % (l, u['id'], tok))
        roman = EN_C[u['id']]['roman']
        dev = u['lines'] if u['kind'] == 'chaupai' else [u['lines'][0] + ' ' + u['lines'][1], u['lines'][2] + ' ' + u['lines'][3]]
        for r, d in zip(roman, dev):
            if len(r.replace(',', '').split()) != len(d.split()):
                bad.append('en %s: Roman "%s" has a different number of words from "%s"' % (u['id'], r, d))
    if bad:
        raise SystemExit('\n'.join(bad))


def num(lang, x):
    d = GL.L.get(lang, {}).get('digits')
    return ''.join(d[int(ch)] if d and ch.isdigit() else ch for ch in str(x))


def W(lang, key):
    if key in BTN_EN:
        return BTN_EN[key] if lang == 'en' else GL.L[lang][key]
    return LG.L[lang][key]


def sp(lang, t):
    return '<span class="%s">%s</span>' % (EN if lang == 'en' else lang, e(t))


def href(lang, page):
    return page if lang == 'en' else '/%s/%s' % (lang, page)


def url(lang, page):
    return SITE + ('' if lang == 'en' else lang + '/') + page


def page_of(uid):
    return '%s-%s.html' % (SLUG, uid)


def label(lang, u):
    if u['id'] == 'closing-doha':
        return W(lang, 'closing')
    n = u['id'].replace('doha-', '')
    return W(lang, 'doha' if u['kind'] == 'doha' else 'chaupai').format(n=num(lang, n))


def dev_html(u):
    L = u['lines']
    if u['kind'] == 'doha':
        return '%s<br/>%s ।<br/>%s<br/>%s ॥' % tuple(L)
    n = ''.join(DEV_DIGITS[int(ch)] for ch in u['id'])
    return '%s ।<br/>%s ॥%s॥' % (L[0], L[1], n)


def article(lang, u, own_page):
    C = CONTENT[lang][u['id']]
    E = EN_C[u['id']]
    uid = u['id']
    name = W(lang, 'name')
    src = ('<span class="src">%s</span>' % sp(lang, name)) if own_page else \
          ('<a class="src" href="%s">%s</a>' % (href(lang, page_of(uid)), sp(lang, W(lang, 'meaning') + ' →')))
    out = ('<article class="verse" id="v-%s-%s">\n' % (SLUG, uid)
           + '<div class="v-head"><h3>%s</h3>%s</div>\n' % (sp(lang, label(lang, u)), src)
           + '<p class="skt">%s</p>\n' % dev_html(u)
           + ('' if lang in NO_ROMAN else
              '<p class="%s" style="line-height:1.8;color:var(--ink-2);font-size:1.05rem">%s</p>\n' % (lang, '<br/>'.join(e(local(lang, x)) for x in dev_html(u).split('<br/>'))) if lang in SCRIPT else
              '<p class="iast">%s</p>\n' % '<br/>'.join(e(x.strip()) for r in E['roman'] for x in r.split(','))))
    if own_page and C.get('words'):
        out += ('<details class="words" open data-plain><summary>%s</summary><dl>%s</dl></details>\n'
                % (sp(lang, W(lang, 'words')), ''.join('<dt>%s</dt><dd>%s</dd>' % (e(a), sp(lang, b)) for a, b in C['words'])))
    out += '<div><span class="label">%s</span><p class="%s">%s</p></div>\n' % (sp(lang, W(lang, 'tr')), EN if lang == 'en' else lang, e(C['tr']))
    if own_page and C.get('simple'):
        out += '<div class="simple"><span class="label">%s</span><p class="%s">%s</p></div>\n' % (sp(lang, W(lang, 'simple')), EN if lang == 'en' else lang, e(C['simple']))
    if own_page and uid in VAR:
        v = VAR[uid]
        note = v.get(lang, '')
        out += ('<div class="note"><span class="label">%s</span><p lang="hi" style="font-family:var(--f-skt,serif);font-size:1.1rem;color:var(--ink);margin:.25rem 0">%s</p>%s</div>\n'
                % (sp(lang, W(lang, 'alt')), e(v['alt']), ('<p class="%s">%s</p>' % (EN if lang == 'en' else lang, e(note))) if note else ''))
    q = urllib.parse.quote_plus('Hanuman Chalisa %s' % label('en', u))
    out += ('<p class="listen"><a href="https://www.youtube.com/results?search_query=%s" rel="noopener" target="_blank">%s</a>' % (q, sp(lang, W(lang, 'listen')))
            + '<a class="share-wa" href="https://wa.me/" rel="noopener" target="_blank">%s</a>' % sp(lang, W(lang, 'wa'))
            + '<button class="share-copy" type="button">%s</button><button class="v-save" type="button">%s</button>' % (sp(lang, W(lang, 'copy')), sp(lang, W(lang, 'save')))
            + '<button class="v-img" type="button">%s</button></p></article>' % sp(lang, W(lang, 'img')))
    return out


def sub1(pattern, repl, s, what):
    new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('template changed: could not find ' + what)
    return new


def shorten(t, limit=150):
    if len(t) <= limit:
        return t
    return t[:limit].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def head(s, lang, page, title, desc, headline, crumbs):
    u = url(lang, page)
    site = re.search(r'<title>.*\| ([^<]*)</title>', s).group(1)
    full = '%s | %s' % (title, site)
    s = sub1(r'<title>.*?</title>', '<title>%s</title>' % e(full), s, 'title')
    s = sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc), s, 'description')
    s = sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % u, s, 'canonical')
    s = sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % u, s, 'og:url')
    s = sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % html.escape(full), s, 'og:title')
    s = sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % html.escape(desc), s, 'og:description')
    s = sub1(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="%s">' % IMAGE, s, 'og:image')
    s = sub1(r'<meta name="twitter:image" content="[^"]*">', '<meta name="twitter:image" content="%s">' % IMAGE, s, 'twitter:image')
    js = lambda d: json.dumps(d, ensure_ascii=False).replace('</', '<\\/')
    art = {"@context": "https://schema.org", "@type": "Article", "headline": headline, "description": desc, "url": u,
           "inLanguage": lang, "image": IMAGE, "isPartOf": {"@type": "WebSite", "name": site, "url": SITE}, "mainEntityOfPage": u}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": it} for i, (n, it) in enumerate(crumbs)]}
    s = sub1(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "Article".*?</script>',
             '<script type="application/ld+json">%s</script>' % js(art), s, 'article data')
    s = sub1(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>',
             '<script type="application/ld+json">%s</script>' % js(bc), s, 'breadcrumb data')
    s = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', s)
    block = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, url(l, page)) for l in LANGS)
    block += '<link rel="alternate" hreflang="x-default" href="%s">\n' % url('en', page)
    s = s.replace('</head>', block + '</head>', 1)
    s = re.sub(r'<meta content="[a-z]{2}_[A-Z]{2}" property="og:locale:alternate"/>\n', '', s)
    return s


def furniture(lang):
    path = 'dvadasha-jyotirlinga-stotram.html' if lang == 'en' else '%s/dvadasha-jyotirlinga-stotram.html' % lang
    return open(path, encoding='utf-8').read()


def verse_page(lang, i):
    u = TEXT[i]
    C = CONTENT[lang][u['id']]
    page = page_of(u['id'])
    name = W(lang, 'name')
    if lang in ('en', 'ta'):
        first = EN_C[u['id']]['roman'][0].split(',')[0]
    else:
        first = local(lang, u['lines'][0]) if lang in SCRIPT else u['lines'][0]
    title = '%s %s: %s – %s' % (name, label(lang, u), first, W(lang, 'meaning'))
    headline = '%s %s: %s' % (name, label(lang, u), first)
    desc = shorten(C['tr']) + W(lang, 'page_desc')
    crumbs = [(W(lang, 'home'), url(lang, '')), (name, url(lang, SLUG + '.html')), (headline, url(lang, page))]
    s = head(furniture(lang), lang, page, title, desc, headline, crumbs)
    hub = href(lang, SLUG + '.html')
    s = sub1(r'<p class="kicker">.*?</p>', '<p class="kicker"><a href="%s#v-%s-%s" style="color:inherit">%s</a></p>' % (hub, SLUG, u['id'], sp(lang, name)), s, 'kicker')
    s = sub1(r'<h1>.*?</h1>', '<h1>%s</h1>' % sp(lang, headline), s, 'h1')
    s = sub1(r'<p class="lede[^"]*">.*?</p>', '<p class="lede %s">%s</p>' % (EN if lang == 'en' else lang, e(C['tr'])), s, 'lede')
    nav = ''
    if i > 0:
        nav += '<a class="vnav-prev" href="%s">%s</a>' % (href(lang, page_of(IDS[i - 1])), sp(lang, '← ' + label(lang, TEXT[i - 1])))
    if i < len(TEXT) - 1:
        nav += '<a class="vnav-next" href="%s">%s</a>' % (href(lang, page_of(IDS[i + 1])), sp(lang, label(lang, TEXT[i + 1]) + ' →'))
    main = ('<main class="wrap vpage">\n<section class="stack">\n' + article(lang, u, True) + '\n</section>\n'
            + '<nav class="vnav" aria-label="More verses">%s</nav>\n' % nav
            + '<p class="vback"><a class="more" href="%s#v-%s-%s">%s</a></p>\n</main>' % (hub, SLUG, u['id'], sp(lang, W(lang, 'vback'))))
    return page, sub1(r'<main class="wrap vpage">.*?</main>', main, s, 'main')


def hub_page(lang):
    page = SLUG + '.html'
    name = W(lang, 'name')
    crumbs = [(W(lang, 'home'), url(lang, '')), (name, url(lang, page))]
    s = head(furniture(lang), lang, page, W(lang, 'title'), W(lang, 'desc'), W(lang, 'title'), crumbs)
    s = sub1(r'<p class="kicker">.*?</p>', '<p class="kicker"><a href="%s" style="color:inherit">%s</a></p>' % (href(lang, 'prayers.html'), sp(lang, W(lang, 'kicker'))), s, 'kicker')
    s = sub1(r'<h1>.*?</h1>', '<h1>%s</h1>' % sp(lang, W(lang, 'h1')), s, 'h1')
    s = sub1(r'<p class="lede[^"]*">.*?</p>', '<p class="lede %s">%s</p>' % (EN if lang == 'en' else lang, e(W(lang, 'lede'))), s, 'lede')
    cls = EN if lang == 'en' else lang
    toc = ''.join('<a href="#v-%s-%s">%s</a>' % (SLUG, u['id'], e(label(lang, u) if u['kind'] == 'doha' else num(lang, u['id']))) for u in TEXT)
    main = ('<main class="wrap">\n<section id="verses">\n<div class="sec-head">\n'
            + '<p class="eyebrow">%s</p>\n' % sp(lang, W(lang, 'eyebrow'))
            + '<h2>%s</h2>\n' % sp(lang, name)
            + ''.join('<p class="%s">%s</p>\n' % (cls, p) for p in W(lang, 'intro'))
            + '</div>\n<div class="toc">%s</div>\n' % toc
            + '<div class="stack" style="margin-top:1.2rem">\n' + '\n'.join(article(lang, u, False) for u in TEXT) + '\n</div>\n'
            + '<p class="note" style="margin-top:1.4rem">%s</p>\n</section>\n</main>' % sp(lang, W(lang, 'note')))
    return page, sub1(r'<main class="wrap vpage">.*?</main>', main, s, 'main')


def write(lang, page, s):
    path = page if lang == 'en' else os.path.join(lang, page)
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if old != s:
        open(path, 'w', encoding='utf-8').write(s)


def update_sitemap(urls):
    path = 'sitemap.xml'
    s = open(path, encoding='utf-8').read()
    today = datetime.date.today().isoformat()
    add = ''
    for u in urls:
        if '<loc>%s</loc>' % u not in s:
            add += '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, today)
    if add:
        open(path, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>'))


def update_search():
    path = 'search-index.js'
    s = open(path, encoding='utf-8').read()
    i, j = s.index('{'), s.rindex('}') + 1
    d = json.loads(s[i:j])
    page = SLUG + '.html'
    d['pages'][page] = [LG.L['en']['name'], LG.L['hi']['name']]
    d['verses'] = [x for x in d['verses'] if x.get('page') != page]
    hi = CONTENT.get('hi', {})
    for u in TEXT:
        d['verses'].append({
            'page': page, 'id': 'v-%s-%s' % (SLUG, u['id']),
            't_en': label('en', u), 't_hi': label('hi', u) if hi else '',
            'r_en': LG.L['en']['name'], 'r_hi': LG.L['hi']['name'],
            'skt': re.sub(r'<br/>', '\n', dev_html(u)), 'iast': ' | '.join(EN_C[u['id']]['roman']),
            'tr_en': EN_C[u['id']]['tr'], 'tr_hi': hi[u['id']]['tr'] if hi else '', 's_en': '', 's_hi': '', 'words': []})
    open(path, 'w', encoding='utf-8').write(s[:i] + json.dumps(d, ensure_ascii=False) + s[j:])


def update_llms():
    path = 'llms.txt'
    s = open(path, encoding='utf-8').read()
    if SITE + SLUG + '.html' in s:
        return
    line = '- [%s](%s%s.html): %s' % (LG.L['en']['title'], SITE, SLUG, LG.L['en']['desc'])
    anchor = '(%sgita.html)' % SITE
    out, done = [], False
    for l in s.split('\n'):
        out.append(l)
        if anchor in l and not done:
            out.append(line); done = True
    if not done:
        raise SystemExit('llms.txt: no Gita line to follow')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))


def link_home():
    """A line under the heading of the home page's "Key mantras" section, in each language that has the pages."""
    for lang in LANGS:
        path = 'index.html' if lang == 'en' else '%s/index.html' % lang
        s = open(path, encoding='utf-8').read()
        if 'href="%s"' % href(lang, SLUG + '.html') in s:
            continue
        i = s.find('id="mantras"')
        j = s.find('</div>\n<div class="stack">', i)
        if i < 0 or j < 0:
            print('  home link not added in', path)
            continue
        line = '<p><a class="more" href="%s">%s</a></p>\n' % (href(lang, SLUG + '.html'), sp(lang, W(lang, 'h1') + ' →'))
        open(path, 'w', encoding='utf-8').write(s[:j] + line + s[j:])


def main():
    check()
    urls = []
    for lang in LANGS:
        page, s = hub_page(lang)
        write(lang, page, s); urls.append(url(lang, page))
        for i in range(len(TEXT)):
            page, s = verse_page(lang, i)
            write(lang, page, s); urls.append(url(lang, page))
    update_sitemap(urls)
    update_search()
    update_llms()
    link_home()
    print('%d pages in %s' % (len(urls), ', '.join(LANGS)))


if __name__ == '__main__':
    main()
