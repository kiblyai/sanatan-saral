#!/usr/bin/env python3
"""Write tools/hanuman-chalisa/text.json, the Hanuman Chalisa's Awadhi text, from the Gita Press copy.

    python3 tools/hanuman-chalisa/make_text.py path/to/sri-hanumanchalisa.html

The text is never typed by hand. It is read from the Gita Press (Gita Seva Trust) booklet "Shri Hanuman Chalisa" as
digitised in github.com/sanskrit/raw_etexts, file purANam/mishram/misc-gp/raw/stotra/sri-hanumanchalisa.html, and was
compared word by word with three more copies (see SOURCES.md): every difference was a spelling variant (बिद्या/विद्या,
सँहारे/संहारे, पीरा/पीड़ा and the like) or a known variant reading, listed in content/variants.py. Gita Press is the
edition most homes and temples use, so its spelling is kept throughout.
"""
import html, json, os, re, sys, unicodedata

src = open(sys.argv[1], encoding='utf-8').read()
s = html.unescape(re.sub(r'<br\s*/?>', '\n', src))
s = re.sub(r'<[^>]+>', '\n', s)
L = [unicodedata.normalize('NFC', l.strip()) for l in s.split('\n') if l.strip()]
i = L.index('श्रीगुरु चरन सरोज रज')
if L[i + 8] != 'चौपाई' or L[i + 89] != 'दोहा' or L[i + 94] != '॥ इति॥':
    raise SystemExit('the source file is not laid out as expected')
clean = lambda x: x.rstrip('।॥ ').strip()
units = [{'id': 'doha-1', 'kind': 'doha', 'lines': [clean(x) for x in L[i:i + 4]]},
         {'id': 'doha-2', 'kind': 'doha', 'lines': [clean(x) for x in L[i + 4:i + 8]]}]
c = L[i + 9:i + 89]
for k in range(40):
    units.append({'id': str(k + 1), 'kind': 'chaupai', 'lines': [clean(c[2 * k]), clean(c[2 * k + 1])]})
units.append({'id': 'closing-doha', 'kind': 'doha', 'lines': [clean(x) for x in L[i + 90:i + 94]]})
for u in units:
    for x in u['lines']:
        if not re.fullmatch(r'[ऀ-ॿ -]+', x):
            raise SystemExit('unexpected characters in: ' + x)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'text.json')
json.dump({'source': 'Gita Press, Shri Hanuman Chalisa (github.com/sanskrit/raw_etexts, misc-gp/raw/stotra/sri-hanumanchalisa.html)',
           'units': units}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(units), 'units written to', out)
