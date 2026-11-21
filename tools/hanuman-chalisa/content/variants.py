# Readings other than the Gita Press text that readers will meet. alt = the line as the other copies give it
# (build.py checks that it is found in one of the copies named in SOURCES.md, ignoring spaces and the nukta).
# rb = proposed by Jagadguru Rambhadracharya (copy: github.com/spatsariya/Hanuman-Chalisa---Correction-Suggested-by-Rambhadracharya-);
# otherwise the reading of most popular copies (github.com/gurbaxani/hanuman-chalisa, anonatul/hanuman-chalisa-api, gita/hanuman-chalisa).
# en/hi = a short note on the English and Hindi pages; other languages show only "Also recited as" and the line.

V = {
    '6': dict(alt='शंकर स्वयं केसरी नंदन', rb=True,
              en="Jagadguru Rambhadracharya reads this line as 'Shankar svayam Kesarinandan', 'Kesari's son is Shankar himself', "
                 "since Hanuman is held to be Shiva's own incarnation rather than his son. Gita Press and most copies keep 'Sankar suvan'.",
              hi='जगद्गुरु रामभद्राचार्य जी इसे "शंकर स्वयं केसरीनंदन" पढ़ते हैं, क्योंकि हनुमान जी शिव के पुत्र नहीं, स्वयं शिव के अवतार माने जाते हैं। '
                 'गीता प्रेस और अधिकांश प्रतियों में "संकर सुवन" ही है।'),
    '11': dict(alt='लाय संजीवन लखन जियाये', rb=False,
               en="Many copies read 'Sanjivan'; Gita Press prints 'Sajivan'. Both name the life-giving herb.",
               hi='कई प्रतियों में "संजीवन" है, गीता प्रेस में "सजीवन"। दोनों का अर्थ एक ही है, जीवन देने वाली बूटी।'),
    '25': dict(alt='नासै रोग हरै सब पीड़ा', rb=False,
               en="Often recited 'peeda' (पीड़ा); Gita Press keeps the Awadhi 'peera' (पीरा). The meaning, pain, is the same.",
               hi='प्रायः "पीड़ा" बोला जाता है; गीता प्रेस में अवधी रूप "पीरा" है। अर्थ एक ही है।'),
    '27': dict(alt='सब पर राम राय सिरताजा', rb=True,
               en="Jagadguru Rambhadracharya reads 'Sab par Ram Rai sirtaja', 'Ram the king, crown over all', in place of "
                  "'tapasvi raja', since Ram is called king here, not ascetic.",
               hi='जगद्गुरु रामभद्राचार्य जी "तपस्वी राजा" के स्थान पर "सब पर राम राय सिरताजा" (सबके सिरमौर राजा राम) पढ़ते हैं।'),
    '32': dict(alt='सादर हो रघुपति के दासा', rb=True,
               en="Jagadguru Rambhadracharya reads 'Sadar ho Raghupati ke dasa', 'you are, with reverence, Ram's servant', in "
                  "place of 'Sada raho', which reads like a wish rather than praise.",
               hi='जगद्गुरु रामभद्राचार्य जी "सदा रहो" के स्थान पर "सादर हो रघुपति के दासा" पढ़ते हैं, क्योंकि हनुमान जी तो सदा ही राम के दास हैं।'),
    '36': dict(alt='संकट कटै मिटै सब पीड़ा', rb=False,
               en="Often recited 'peeda' (पीड़ा); Gita Press keeps the Awadhi 'peera' (पीरा).",
               hi='प्रायः "पीड़ा" बोला जाता है; गीता प्रेस में अवधी रूप "पीरा" है।'),
    '37': dict(alt='जय जय जय हनुमान गोसाईं', rb=False,
               en="Most people say 'Jai jai jai'; Gita Press prints 'Jai' as 'जै'. They are the same word.",
               hi='अधिकतर लोग "जय जय जय" बोलते हैं; गीता प्रेस में "जै" छपा है। दोनों एक ही शब्द हैं।'),
    '38': dict(alt='यह सत बार पाठ कर कोई', rb=True,
               en="Jagadguru Rambhadracharya reads 'Yah sat bar', 'this, a hundred times', in place of 'Jo sat bar'.",
               hi='जगद्गुरु रामभद्राचार्य जी "जो सत बार" के स्थान पर "यह सत बार" पढ़ते हैं।'),
    '39': dict(alt='जो यह पढ़ै हनुमान चालीसा', rb=False,
               en="Gita Press prints 'Chalisa' as 'चलीसा'; almost everyone says 'चालीसा'. The word is the same.",
               hi='गीता प्रेस में "चलीसा" छपा है; प्रायः सभी "चालीसा" बोलते हैं। शब्द एक ही है।'),
}
