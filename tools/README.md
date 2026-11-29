# How the pages are built (read this before editing)

Since November 2026 every page holds **one language**.

- `/page.html` is English. `/hi/page.html`, `/gu/…`, `/te/…`, `/mr/…`, `/ta/…`, `/bn/…`, `/kn/…`, `/ml/…` are the same page in that language.
- Each page names itself as its canonical address and lists the other languages with `hreflang` links.
- The language buttons are links between these addresses. A small script at the top of each page (marked `/*lang-page*/`)
  sends a returning reader to the language they chose last (`localStorage` key `sd-lang`), honours `?lang=xx`, and on a first
  visit follows the browser language when that translation exists.
- There is no generator. The pages in this repository are the source. Edit the page for the language you are changing.

## Before November 2026

Every page carried all nine languages side by side (elements with class `en hi gu te mr ta bn kn ml`, and `xg xt xm xa xb xk xl`
on English text that a translation replaces), and CSS hid all but one. Pages were 3 to 4 times larger, and Google saw nine
languages on one address. The last commit in that form is `719281e`.

## Tools (run from the site root)

- `python3 tools/split_languages.py` cuts every page down to its own language, sets `<html lang>`, the canonical link and the
  head script. It is safe to run again and changes nothing on pages that are already split (`--check` only reports).
  If you paste in a page written in the old all-languages form, copy it to each language folder and run this tool.

## Things that still expect several languages

- `verse-tools.js`, `share.js`, `interactive.js` and `cards-xx.js` build some text in several languages at once and rely on CSS
  to show one. The rules that hide the others now live at the end of `style.css` (and inline on the home pages).
- A page in Gujarati, Telugu, Marathi, Tamil, Bengali, Kannada or Malayalam keeps its own `<style id="xx-css">` block in its
  head, after the page's own styles. Leave it there: its font rules have to come last to win.
- The split tool cannot be run on an already-split page to bring that block back. To redo the split from scratch, take the
  pages from commit `719281e` and run the tool on those.
- The home pages keep their verse-of-the-day list inline; each language's home page holds only English plus its own language.
- `style.css` and `lang.js` are linked as `?v=2`. Raise the number (in the pages, in `sw.js` and in `ASSET_V` in
  `split_languages.py`) whenever either file changes in a way old cached copies would break.

## Kids' story pictures

- `python3 tools/kids_art.py` draws the pictures for the fourteen stories on the kids page (three per story, one for each
  page of the story) and writes them into the site: `kids-art.js` holds all of them, and each `kids.html` gets the cover
  picture for every story card. Safe to run again.
- `python3 tools/kids_art.py --sheet preview.html` writes a page showing every picture, for checking before publishing.
- The characters and scenery are in `tools/kids_art_kit.py`. To change a picture, edit its scene in `tools/kids_art.py`.
- Sad moments are drawn gently on purpose (no arrows in flight, no injuries).

## Gita chapters 7 to 18

Chapters 1 to 6 were written straight into their pages. From chapter 7 on, each chapter is built from a data file.

- `tools/gita/content/cNN.py` holds what was written for the site: the chapter's name and outline, and for each verse the
  speaker, the word-by-word list and the translation. Edit a meaning or a translation here.
- `tools/gita/chNN.json` is that content joined with the Sanskrit. The Sanskrit is never typed by hand. It comes from an
  open copy of the public-domain text and is checked against two more (see `tools/gita/sources.py` for which copies,
  and for the typing faults it repairs). In chapters 7 to 18 the three copies agree letter for letter in 398 of the
  420 verses. For the other 22 the content file says which copy is followed and why (`SETTLED`): mostly a typing slip
  in one copy; in 8.7, 14.23 and 18.68 two readings exist in print and the one two copies share is used; in 9.21,
  11.54, 16.1, 17.23 and 17.25 one copy is followed against the other two, for the reason given there.
  `LINES` in a content file sets line breaks or spacing for a verse; the tool refuses it if any letter changes.
  `--check-words` is a spelling check on the word lists.
- `python3 tools/gita/build.py N`, then `python3 tools/split_languages.py`, writes `gita-N.html` and one page per verse,
  links them from the chapter before, the Gita hub, the search index, the sitemap and `llms.txt`. Safe to run again.
- The site follows the 700-verse numbering, in which chapter 13 has 34 verses. The three copies count 35 there, so
  site verse 13.n is their 13.(n+1).
- Verses that already had a page with a full explanation (two in most chapters, listed as `featured`) keep that page;
  only its previous/next links are updated.
- Chapters 7 to 18 are in all nine languages. Each language's translation is in `tools/gita/content/<file>NN.py`
  (`hNN.py` for Hindi, `guNN.py`, `teNN.py`, `mrNN.py`, `taNN.py`, `bnNN.py`, `knNN.py`, `mlNN.py`): `T` holds one line
  per verse and `META` the chapter outline; a verse that already had a page in that language keeps it and is left out of
  `T` (its translation is read back from that page). The words each language uses on its pages (site name, buttons,
  "Krishna said:" and so on) are in `tools/gita/langs.py`. For each content file, `build.py` writes `xx/gita-N.html` and
  `xx/gita-N-V.html`: Sanskrit, pronunciation and translation, with the word-by-word list on the English page. Where the
  speaker changes, the translation must open with that language's "... said:"; the build warns if it does not.
- Chapters 1 to 6 were made by hand in English and in the first languages. Kannada and Malayalam got them later from
  the same tool: `tools/gita/make_early.py` reads the Sanskrit back from the English pages into `ch01.json` to
  `ch06.json` (checking that it would print identically), and for chapters 1 to 6 `build.py` writes only the languages
  that have a content file, then rewrites the hreflang lines on every language's copy of each page. It never rewrites
  the hand-made pages otherwise. A new language's first build needs `xx/gita-6.html` and `xx/gita-6-10.html` to copy
  from; for Kannada and Malayalam these were made from the Telugu pages with that language's header and footer.
- To rebuild the data you need the three copies in one folder: `verse.json` from github.com/gita/gita (data/),
  `B/<chapter>-<verse>.json` from github.com/vedicscriptures/bhagavad-gita (slok/), and `C/<chapter>.json` from
  github.com/bhavykhatri/DharmicData (SrimadBhagvadGita/).

## Sharing pictures (og/)

`python3 tools/og_images.py` remakes every picture in `og/` from its page's own top line and title (English, with
the Hindi page's title under it); `python3 tools/og_images.py gita-7 kids` remakes only those. Run it after changing
a page title. Pages link to the pictures as `og/<name>.png?v=2`: apps such as WhatsApp keep an old picture for a long
time, so after remaking pictures that are already shared, raise that number in all pages so the apps fetch the new ones.
The fonts it uses are in `tools/og-fonts` (SIL Open Font License).

## Publishing (every session, every time)

- This repository is the only copy of the site. Work in a fresh clone or run `git pull` first, change files in place, and
  commit only what you changed. Never delete the working tree and copy in a folder built elsewhere: on 17 Nov 2026 that
  removed two days of Kannada and Malayalam work for twenty minutes (fixed in `34db892`).
- Before pushing, `git pull --rebase`. If anything arrived, check it is not undone by your change.
- One session publishes at a time. If two sessions are working on the site, the second one waits or works on a branch.
- Pushing to `main` publishes through GitHub Pages in a minute or two. `.github/workflows/indexnow.yml` then sends the
  changed pages to Bing (IndexNow), after waiting for the new version to be live. Run that workflow by hand to resubmit
  every page. Its key file is the 32-character `.txt` file at the site root; do not delete it.
- After adding many pages, resubmit `sitemap.xml` in Google Search Console and Bing Webmaster Tools.
- Keep secrets out of this repository; it is public (GitHub Pages needs that on the free plan). The push-notification
  private key lives only with the owner.

## Search and AI crawlers

- `robots.txt` allows every crawler and names the AI search crawlers. It blocks only `contact.html?…`, the per-verse
  "report an error" links, which also carry `rel="nofollow"` (set in `verse-tools.js`).
- `llms.txt` is a plain map of the site for AI assistants. Add a line when a new section appears.

## Analytics

- Google Analytics `G-4CG3165QMS`. Opening any page with `?notrack=1` stops counting visits from that browser
  (`?notrack=0` undoes it); the switch is the small script just before the analytics tag on every page.
- Events worth knowing: `banner_view` and `banner_click` (home-page festival banner), `card_status`, `card_share`,
  `card_link_share` (festival card maker), `card_download` (Diwali card), `intl_to_english` and `intl_request_more`
  (the overseas test pages, content group `intl-test`), `listen_verse`, `switch_language`.

## Festivals

- Festival pages: `gita-jayanti.html`, `makar-sankranti.html`, `vasant-panchami.html`, `maha-shivaratri.html`, `holi.html`
  (English and Hindi written; other languages follow the same files in each folder) and `diwali.html`.
- `festival-card.html?f=gita|sankranti|vasant|shivaratri|holi` is one card maker for all of them. Each festival's colours,
  greetings and messages are in the `F` object in its script.
- The home-page banner (the `fest2` block on every language's `index.html`) shows the next festival from 40 days before.
  Its festival list and dates are in that block's `F` array. To retire it, remove the `fest2` block from each home page.
- Dates come from Drik Panchang for New Delhi and Raleigh, NC (the calendar page lists the source).

## Overseas test pages

- `/es/ /ru/ /de/ /fr/ /ja/ /it/ /id/ /zh/ /pt/ /pl/ /nl/`: a home page and a Gita overview each, linked from every English
  and Indian-language home and Gita page. Judge them by the `intl-test` content group before writing more.

## Hanuman Chalisa

- `python3 tools/hanuman-chalisa/build.py`, then `python3 tools/split_languages.py`, writes `hanuman-chalisa.html` (the
  whole text) and one page per verse (`hanuman-chalisa-doha-1.html`, `-doha-2`, `-1` to `-40`, `-closing-doha`) in
  English and in every language with a content file, and adds them to the sitemap, search index, llms.txt and the
  "Key mantras" section of each home page. Safe to run again; it rewrites only its own pages.
- `text.json` is the Gita Press text, read by `make_text.py` from a public copy and compared with three more (see
  `tools/hanuman-chalisa/SOURCES.md`). Never type the Awadhi by hand.
- `content/en.py` has the Roman pronunciation, word meanings, translation and "In simple words" for each verse;
  `content/hi.py` the same in Hindi; `content/<code>.py` for other languages (translation and explanation).
  `content/variants.py` lists other readings shown on a verse's page. Page words per language are in `langs.py`.
- Gujarati, Telugu, Kannada, Malayalam and Bengali pages also show the text in their own script, converted from the
  Devanagari at build time (`pip install indic_transliteration`); Tamil pages show the Roman pronunciation instead, since
  Tamil script cannot show the Awadhi sounds. Hindi and Marathi readers read the Devanagari itself.
- The furniture (menu, footer) is copied from each language's `dvadasha-jyotirlinga-stotram.html`.

## Prayers and aartis

- `python3 tools/hymns/build.py`, then `python3 tools/split_languages.py`, writes the Durga Chalisa (a page per verse),
  Om Jai Jagdish Hare and Ganesh Aarti (one page each), the Shiv Tandav Stotram (a page per verse) and `prayers.html`,
  which lists them with the Hanuman Chalisa, in all nine languages; and updates the sitemap, search index, llms.txt
  and a "Prayers and aartis" line under the Hanuman Chalisa line on each home page. Safe to run again.
- Each hymn is a folder in `tools/hymns/` (`hymn.py`, `langs.py`, `text.json`, `content/`); the builder's docstring
  says what goes where. To add one: write its source extraction in `make_texts.py`, then the folder. Words shared by
  all hymn pages are in `tools/hymns/common.py`.
- Texts: `tools/hymns/SOURCES.md`. Never type the hymn text by hand.
- Sanskrit hymns get IAST from `tools/gita/translit.py`; Awadhi/Hindi ones take Roman lines from `content/en.py`.
- The Isha, Kena and Mandukya Upanishads use the same builder (hymn.py `PARENT = 'upanishads.html'`): hubs
  `isha-upanishad.html`, `kena-upanishad.html`, `mandukya-upanishad.html`, a page per verse, and a link under each
  chapter of `upanishads.html`. Texts from `tools/hymns/make_upanishads.py`. Hand-made verse pages listed in `KEEP`
  are not rewritten; a second row of links is added to them between `<!--series:...-->` markers.
