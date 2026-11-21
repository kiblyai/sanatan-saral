#!/usr/bin/env python3
"""Write tools/hymns/<slug>/text.json for each hymn from public copies. Nothing is typed by hand; the only changes made
to a copy are listed below as FIXES, each decided by comparing copies (see <slug>/SOURCES.md).

    python3 tools/hymns/make_texts.py GP_DIR WIKI_DIR POPULAR_JAGDISH

GP_DIR    folder with the Gita Press files from github.com/sanskrit/raw_etexts (purANam/mishram/misc-gp/raw/stotra/)
WIKI_DIR  folder with durga-chalisa.wiki (Hindi Wikisource text, as kept in github.com/KarmicDaoist/akhand-108 texts/raw/)
POPULAR_JAGDISH  vishnu_aarti.txt from github.com/rupesh0105/Mangal-Path (content/vishnu/), for the verse most homes add
"""
import html, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
GP, WIKI, POP = sys.argv[1:4]


def lines_of(path):
    t = open(path, encoding='utf-8').read()
    s = html.unescape(re.sub(r'<br\s*/?>', '\n', t))
    s = re.sub(r'<[^>]+>', '\n', s)
    return [unicodedata.normalize('NFC', l.strip()) for l in s.split('\n') if l.strip()]


def clean(x):
    x = re.sub(r'\s*॥\s*[०-९]+\s*॥\s*$', '', x)
    x = re.sub(r'॥\s*(ॐ|जय०|सुर०)?\s*॥?\s*$', '', x)        # refrain markers at line ends
    x = x.replace('\u200d', '').replace('\u200c', '')           # joiners only change how a conjunct is drawn
    return x.rstrip('।॥ ').strip()


def save(slug, units, source):
    for u in units:
        for x in u['lines']:
            if not re.fullmatch(r'[ऀ-ॿ ,!?ऽ\-]+', x):
                raise SystemExit('%s: unexpected characters in: %s' % (slug, x))
    os.makedirs(os.path.join(HERE, slug), exist_ok=True)
    json.dump({'source': source, 'units': units}, open(os.path.join(HERE, slug, 'text.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(slug, len(units), 'units')


# Om Jai Jagdish Hare: Gita Press, Aarti Sangrah ("भगवान् जगदीश्वर")
L = lines_of(os.path.join(GP, 'arti-sangrah.html'))
i = L.index('ॐ जय जगदीश हरे, प्रभु! जय जगदीश हरे॥')
assert L[i - 1] == 'भगवान् जगदीश्वर' and L[i + 16] == 'भगवान् ब्रह्मा, विष्णु, महेश'
u = [{'id': 'refrain', 'kind': 'refrain', 'lines': [clean(L[i]), clean(L[i + 1])]}]
for k in range(7):
    u.append({'id': str(k + 1), 'kind': 'stanza', 'lines': [clean(L[i + 2 + 2 * k]), clean(L[i + 3 + 2 * k])]})
P = [unicodedata.normalize('NFC', l.strip()) for l in open(POP, encoding='utf-8') if l.strip()]
j = P.index('तन मन धन सब है तेरा।')
assert P[j + 1] == 'स्वामी सब कुछ है तेरा।'                # the repeated half-line is left out, as in the other verses
u.append({'id': 'tan-man-dhan', 'kind': 'extra', 'lines': [clean(P[j]), clean(P[j + 2])]})
save('om-jai-jagdish-hare', u, 'Gita Press, Aarti Sangrah; last verse from popular copies (not in Gita Press)')

# Ganesh aarti "Jai Ganesh Deva": Gita Press, Ganesh Stotra Ratnakar, "आरती (१)"
L = lines_of(os.path.join(GP, 'ganesh-stotra-ratnakar.html'))
i = L.index('जय गणेश जय गणेश जय गणेश देवा।')
assert L[i - 1] == 'आरती (१)' and L[i + 10] == 'आरती (२)'
save('ganesh-aarti', [{'id': str(k + 1), 'kind': 'stanza', 'lines': [clean(L[i + 2 * k]), clean(L[i + 2 * k + 1])]} for k in range(5)],
     'Gita Press, Ganesh Stotra Ratnakar, Aarti 1')

# Shiv Tandav Stotram: Gita Press, Stotra Ratnavali no. 14 (each verse is 4 lines, then a Hindi translation line)
L = lines_of(os.path.join(GP, 'strotratnavali.html'))
i = L.index('जटाटवीगलज्जलप्रवाहपावितस्थले')
assert L[i - 1] == '१४—शिवताण्डवस्तोत्रम्'
u = []
for k in range(15):
    v = L[i + 5 * k:i + 5 * k + 4]
    if not re.search(r'॥\s*%s\s*॥$' % ''.join('०१२३४५६७८९'[int(c)] for c in str(k + 1)), v[3]):
        raise SystemExit('Shiv Tandav: verse %d not where expected' % (k + 1))
    u.append({'id': str(k + 1), 'kind': 'shloka', 'lines': [clean(x) for x in v]})
save('shiv-tandav-stotram', u, 'Gita Press, Stotra Ratnavali, no. 14')

# Durga Chalisa: Hindi Wikisource, with two corrections where the other copies agree against it
FIXES = {1: ('नमो नमो दुर्गे दुःख हरनी', 'नमो नमो अम्बे दुःख हरनी'),   # 4 of 5 other copies read अम्बे
         40: ('श्री दुर्गा चालीसा जो कोई गावै', 'दुर्गा चालीसा जो कोई गावै')}  # 4 of 5 have no श्री
t = unicodedata.normalize('NFC', open(os.path.join(WIKI, 'durga-chalisa.wiki'), encoding='utf-8').read())
u = []
for m in re.finditer(r'^(.+?)।\s*(.+?)[।॥]\s*([०-९]+)\s*॥\s*$', t, re.M):
    n = int(m.group(3).translate(str.maketrans('०१२३४५६७८९', '0123456789')))
    a, b = m.group(1).strip(), m.group(2).strip()
    if n in FIXES:
        old, new = FIXES[n]
        if old not in (a, b):
            raise SystemExit('Durga Chalisa %d: expected "%s"' % (n, old))
        a, b = [new if x == old else x for x in (a, b)]
    u.append({'id': str(n), 'kind': 'chaupai', 'lines': [a, b]})
if [x['id'] for x in u] != [str(k) for k in range(1, 41)]:
    raise SystemExit('Durga Chalisa: chaupais not numbered 1 to 40')
m = re.search(r'^(देवीदास.+?)।\s*(.+?)॥\s*$', t, re.M)
u.append({'id': 'closing', 'kind': 'closing', 'lines': [m.group(1).strip(), m.group(2).strip()]})
save('durga-chalisa', u, 'Hindi Wikisource (Durga Chalisa), compared with five other copies')
