#!/usr/bin/env python3
"""Make text.json for the Isha, Kena and Mandukya Upanishads from public copies. Nothing here is typed by hand
except the few corrections in FIXES, each of which follows the other copies (see SOURCES.md).

    python3 -I tools/hymns/make_upanishads.py SRC_DIR

SRC_DIR holds:
  gp/        a (sparse) clone of github.com/sanskrit/raw_etexts, for
               vedAntam/advaitam/advaita-shAradA/mUla/{Isha,Kena_pada,Mandukya}.md   (the base text: the Sringeri
                                                                                     Advaita Sharada mula, the text
                                                                                     Shankara commented on)
               mixed/gretil_devanAgarI/1_sanskr/1_veda/4_upa/mandukya-upanisad.md    (to find the Mandukya mantras)
               mixed/ebhAratI-sampat/upaniShadaH/anyAH_upaniShadaH/IshAdi_nau_upaniShadaH.md  (Gita Press; peace mantras)
  drdhaval2785_sanskritworld_texts/   github.com/drdhaval2785/sanskritworld_texts (Isha peace mantra)
  cahcblr_sanchaya/                   github.com/cahcblr/sanchaya (Kena peace mantra)
Run with -I: the sources are downloads.
"""
import difflib, json, os, re, sys, unicodedata

S = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
AS = S + '/gp/vedAntam/advaitam/advaita-shAradA/mUla/'
GR = S + '/gp/mixed/gretil_devanAgarI/1_sanskr/1_veda/4_upa/'
NAU = S + '/gp/mixed/ebhAratI-sampat/upaniShadaH/anyAH_upaniShadaH/IshAdi_nau_upaniShadaH.md'
DRD = S + '/drdhaval2785_sanskritworld_texts/vedic-literature/upanishad/'
SAN = S + '/cahcblr_sanchaya/Vedic texts/SV/kenopanishat.txt'
D2A = str.maketrans('०१२३४५६७८९', '0123456789')

# Corrections to the base text, each matching the other copies compared (GRETIL, drdhaval2785, Gita Press).
FIXES = {
    ('isha', '6'): [('भूतानि आत्मन्येवानुपश्यति', 'भूतान्यात्मन्येवानुपश्यति')],
    ('isha', '7'): [('भूतानि आत्मैवाभूद्', 'भूतान्यात्मैवाभूद्')],
    ('mandukya', '7'): [('अदृश्यमव्यवहार्य', 'अदृष्टमव्यवहार्य'),
                        # word spacing only, as GRETIL and drdhaval2785 print it
                        ('नबहिःप्रज्ञं', 'न बहिःप्रज्ञं'), ('नप्रज्ञानघनं नप्रज्ञं', 'न प्रज्ञानघनं न प्रज्ञं')],
}
# Where a line breaks in a passage the base text gives without a danda (words, not letters: nothing is added).
BREAK_AFTER = {
    ('isha', '16'): ['रश्मीन्समूह', 'तत्ते पश्यामि'],
    ('kena', '2-1'): ['ब्रह्मणो रूपं'],
}


def rd(p):
    return unicodedata.normalize('NFC', open(p, encoding='utf-8').read()).replace('‍', '').replace('‌', '')


def split_numbered(t, pat=r'॥\s*_?([०-९0-9]+)\s*॥'):
    out, last = [], 0
    for m in re.finditer(pat, t):
        out.append((int(m.group(1).translate(D2A)), t[last:m.start()]))
        last = m.end()
    return out


def clean_as(seg):
    keep = []
    for l in (x.strip() for x in seg.split('\n')):
        end = l.startswith('इति') and any(w in l for w in ('भाष्य', 'खण्ड', 'सम्पूर्ण', 'समाप्त'))
        if not l or l.startswith('#') or l == '**' or end:
            keep = [] if l.startswith('#') or end else keep
            continue
        keep.append(l)
    return '\n'.join(keep)


def lines_of(text, key=None):
    """One string → display lines, each ending with its own danda as in the source (the last has none)."""
    t = text.replace('—\n', '').replace('—', '')
    t = re.sub(r'\s+', ' ', t).strip().rstrip('।॥ ').strip()
    t = re.sub(r'^ओं(?= )', 'ॐ', t).replace(' ओं ', ' ॐ ').replace('। ओं ', '। ॐ ')
    for a, b in FIXES.get(key, []):
        if a not in t:
            raise SystemExit('fix not applied: %s %s' % (key, a))
        t = t.replace(a, b)
    for w in BREAK_AFTER.get(key, []):
        if w + ' ' not in t:
            raise SystemExit('break not found: %s %s' % (key, w))
        t = t.replace(w + ' ', w + '\n', 1)
    t = re.sub(r' ([।॥]) ', r' \1\n', t)
    return [x.strip() for x in t.split('\n')]


def norm(v):
    v = v.replace('ओं', 'ॐ').replace('ॐ', '').replace('ꣳ', 'ं')
    M = dict(zip('आइईउऊऋएऐओऔ', 'ािीुूृेैोौ'))
    v = re.sub(r'्\s*अ', '', v)
    v = re.sub(r'्\s*([आइईउऊऋएऐओऔ])', lambda m: M[m.group(1)], v)
    v = re.sub(r'[\s\-–—।॥|,.!;:"\'’‘“”()\[\]{}=*_ऽ0-9०-९¦^A-Za-z]', '', v)
    for nas, grp in (('ङ', 'कखगघ'), ('ञ', 'चछजझ'), ('ण', 'टठडढ'), ('न', 'तथदध'), ('म', 'पफबभ')):
        v = re.sub(nas + '्(?=[%s])' % grp, 'ं', v)
    return v.replace('ँ', 'ं')


def gretil(f, tag):
    lines, out = rd(GR + f).split('\n'), {}
    for i, l in enumerate(lines):
        m = re.search(r'॥\s*%s_(\d+)\s*॥' % tag, l)
        if m:
            seg, j = [l[:m.start()]], i - 1
            while j >= 0 and lines[j].strip() and '॥' not in lines[j] and not lines[j].startswith('#'):
                seg.insert(0, lines[j]); j -= 1
            out[m.group(1).translate(D2A)] = '\n'.join(x.strip() for x in seg)
    return out


def nau_bold(start, end):
    t = rd(NAU)
    i = t.index(start); j = t.index(end, i)
    return ' '.join(b for b in re.findall(r'\*\*([^*]+?)\*\*', t[i:j], flags=re.S))


def compare(name, a, b):
    """Print every letter-level difference between two copies (after ignoring sandhi spacing and nasal spelling)."""
    a, b = norm(a), norm(b)
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal':
            print('  %s: …%s[%s→%s]%s…' % (name, a[max(0, a1 - 8):a1], a[a1:a2], b[b1:b2], a[a2:a2 + 8]))


def unit(uid, kind, lines):
    return {'id': uid, 'kind': kind, 'lines': lines}


def shanti_isha():
    t = rd(DRD + 'IshAvAsyopaniShad_shA~NkarabhAShya.txt')
    i = t.index('ओं पूर्णमदः'); j = t.index('शान्तिः ।', i) + len('शान्तिः ।')
    txt = t[i:j].replace('ओं', 'ॐ')
    compare('isha shanti vs Gita Press', txt, nau_bold('**ॐ पूर्णमदः', '**ॐ शान्तिः शान्तिः शान्तिः**') + ' ॐ शान्तिः शान्तिः शान्तिः')
    L = lines_of(txt.replace('\n\n', ' '))
    return [x for x in L[:-1]] + [L[-1] + ' ॥']


def shanti_kena():
    t = rd(SAN)
    i = t.index('ॐ आप्यायन्तु'); j = t.index('शान्तिः ॥', i) + len('शान्तिः ॥')
    txt = t[i:j]
    compare('kena shanti vs Gita Press', txt, nau_bold('**ॐ आप्यायन्तु', '**ॐ**=हे परब्रह्म'))
    L = lines_of(txt)
    return L[:-1] + [L[-1] + ' ॥']


def shanti_mandukya():
    t = nau_bold('**माण्डूक्योपनिषद्**', '**देवाः**')
    t = t.replace('माण्डूक्योपनिषद्', '').replace('शान्तिपाठ', '').replace('!', '').strip()
    k = rd(DRD + 'kaivalyopaniShad.txt').replace('Oं', 'ॐ')
    i = k.index('ॐ भद्रं'); j = k.index('शान्तिः ।', i) + len('शान्तिः ।')
    compare('mandukya shanti vs drdhaval2785 (Kaivalya)', t, k[i:j])
    t = t.replace('॥', ' ॥ ').replace('।', ' । ')
    t = re.sub(r'(शान्तिः)\s*(?=शान्तिः)', r'\1 ', t)
    L = lines_of(t)
    return L[:-1] + [L[-1] + ' ॥']


def isha():
    units = [unit('shanti', 'shanti', shanti_isha())]
    for n, s in split_numbered(rd(AS + 'Isha.md')):
        units.append(unit(str(n), 'mantra', lines_of(clean_as(s), ('isha', str(n)))))
    assert [u['id'] for u in units[1:]] == [str(n) for n in range(1, 19)]
    return units


def kena():
    t = rd(AS + 'Kena_pada.md').replace('३ इत्यधिदैवतम् ॥\n४ ॥', '३ इत्यधिदैवतम् ॥ ४ ॥')
    units, k, prev = [unit('shanti', 'shanti', shanti_kena())], 0, 99
    for n, s in split_numbered(t):
        if n <= prev:
            k += 1
        prev = n
        uid = '%d-%d' % (k, n)
        units.append(unit(uid, 'mantra', lines_of(clean_as(s), ('kena', uid))))
    assert [len([u for u in units if u['id'].startswith('%d-' % k)]) for k in (1, 2, 3, 4)] == [9, 5, 12, 9]
    return units


def mandukya():
    """The base text interleaves the mantras with Gaudapada's karikas; each mantra is the item that matches GRETIL's."""
    items = [clean_as(s) for n, s in split_numbered(rd(AS + 'Mandukya.md'))]
    g = gretil('mandukya-upanisad.md', 'मन्दुप्')
    units = [unit('shanti', 'shanti', shanti_mandukya())]
    for n in range(1, 13):
        r, best = max((difflib.SequenceMatcher(None, norm(g[str(n)]), norm(x), autojunk=False).ratio(), x) for x in items)
        if r < 0.95:
            raise SystemExit('mandukya %d: no match (%.2f)' % (n, r))
        units.append(unit(str(n), 'mantra', lines_of(best, ('mandukya', str(n)))))
    return units


if __name__ == '__main__':
    for slug, f in (('isha-upanishad', isha), ('kena-upanishad', kena), ('mandukya-upanishad', mandukya)):
        units = f()
        d = os.path.join(OUT, slug)
        os.makedirs(d, exist_ok=True)
        json.dump({'source': 'see tools/hymns/SOURCES.md', 'units': units},
                  open(os.path.join(d, 'text.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(slug, len(units), 'units')
