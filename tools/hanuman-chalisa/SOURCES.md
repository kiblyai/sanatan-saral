# Hanuman Chalisa: where the text comes from

**Text used:** the Gita Press (Gita Seva Trust) booklet *Shri Hanuman Chalisa*, as digitised in
github.com/sanskrit/raw_etexts, `purANam/mishram/misc-gp/raw/stotra/sri-hanumanchalisa.html`.
`make_text.py` reads it into `text.json`; nothing is typed by hand.

**Compared with** (word by word, after Unicode normalisation, 21 Nov 2026):

1. github.com/gita/hanuman-chalisa, `hanuman-chalisa-in-hindi/index.html` (hanumanchalisa.net)
2. github.com/gurbaxani/hanuman-chalisa, `messages/hi.json`
3. github.com/anonatul/hanuman-chalisa-api, `data/hanumanChalisa.json`

Result: no difference in wording. Every difference was spelling: Sanskritised forms in the other copies where Gita Press
keeps the Awadhi (विद्या/बिद्या, वरन/बरन, शंकर/संकर, पीड़ा/पीरा, कोई/कोइ, जय/जै, चालीसा/चलीसा), anusvara for
chandrabindu (संहारे/सँहारे), and a few typing slips in copy 1 (विकत for बिकट, बंधन for बंदन, तुह्मारो, दीह्ना).
Copy 2 has लहहिं for लहै in chaupai 22.

Readings a reader is likely to meet are shown on the verse's page (`content/variants.py`), including the four
changes proposed by Jagadguru Rambhadracharya (chaupais 6, 27, 32, 38), taken from
github.com/spatsariya/Hanuman-Chalisa---Correction-Suggested-by-Rambhadracharya-.
