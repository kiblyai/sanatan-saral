# Prayers and aartis: where the texts come from

`make_texts.py` builds every `text.json` from these copies; nothing is typed by hand. Compared 21 Nov 2026, letter by
letter after Unicode normalisation (ignoring spacing, punctuation and nasal spelling).

## Om Jai Jagdish Hare
Gita Press, *Aarti Sangrah*, "भगवान् जगदीश्वर" (github.com/sanskrit/raw_etexts, misc-gp/raw/stotra/arti-sangrah.html):
refrain and seven verses. The verse "तन मन धन सब है तेरा", sung in most homes but not in Gita Press, is taken from
github.com/rupesh0105/Mangal-Path (content/vishnu/vishnu_aarti.txt) and marked on the page as an added verse. Popular
copies differ from Gita Press only in repetition ("स्वामी", the second half of each verse sung twice) and
"दास जनों के संकट"; noted on the page.

## Ganesh Aarti (जय गणेश देवा)
Gita Press, *Ganesh Stotra Ratnakar*, Aarti 1 (misc-gp/raw/stotra/ganesh-stotra-ratnakar.html), five verses.
Compared with github.com/2004durgesh/aarti-sangrah and BadshahAk/panditji-website: popular versions use
"माथे पर तिलक सोहे", start verse 4 with "पान चढ़े", and add "सूर श्याम शरण आए"; noted on the page.

## Shiv Tandav Stotram
Gita Press, *Stotra Ratnavali*, no. 14 (misc-gp/raw/stotra/strotratnavali.html), 15 verses. Compared with Hindi
Wikisource (github.com/KarmicDaoist/akhand-108, texts/raw/shiv-tandav-stotram.wiki), github.com/vikrantblu/marathi_tts
and pulkitbajaj1999/stuti (verses 1-10). Differences: spelling (मूर्द्धनि/मूर्धनि, श्रियै/श्रिये); verse 6 "महाकपालि
सम्पदे शिरो" (Wikisource: "महः कपालि सम्पदे सरिज्"); verse 10 अखर्व (one copy अगर्व); verse 11 order of
"श्वसद्विनिर्गमत्क्रमस्फुरत्" in one copy; verse 13 विलोल (two copies विमुक्त). Wikisource has two extra verses
(निलिम्पनाथनागरी…, प्रचण्डवाडवानल…) and another last verse; not used. Verses 6 and 13 are noted on their pages.

## Durga Chalisa
No Gita Press digitisation was found. Base: Hindi Wikisource (akhand-108, texts/raw/durga-chalisa.wiki), compared
with github.com/deepakmahakale/aarti, rupesh0105/Mangal-Path, niikkhilsharma/hanuman-chalisa-website,
SachinWhoCodes/hinduintellectual (a near copy of Wikisource) and Balbudhi/bhakti (song lyrics with repeats).
Two changes where the other copies agree against Wikisource (FIXES in make_texts.py): chaupai 1 "नमो नमो अम्बे
दुःख हरनी" (4 of 5), chaupai 40 without "श्री" (4 of 5). Other differences were spelling (प्रगट/परगट, का/को,
बिनसावें/बिनशावें) or single copies (निराकार, भैरवी, तव, काम क्रोध, एक चित). Noted on the pages: chaupai 1,
11 (हिरणाकुश in one copy) and 40.
