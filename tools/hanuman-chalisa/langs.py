"""The words each language's Hanuman Chalisa pages use. A language gets pages when content/<code>.py exists.

{n} is a verse number. intro is a list of paragraphs (HTML allowed). The buttons (listen, WhatsApp, copy, save, picture)
come from tools/gita/langs.py, so they match the rest of the site.
"""

ORDER = ['en', 'hi', 'gu', 'te', 'mr', 'ta', 'bn', 'kn', 'ml']

L = {
    'en': dict(
        name='Hanuman Chalisa', doha='Doha {n}', chaupai='Chaupai {n}', closing='Closing doha',
        words='Word by word', tr='Translation', simple='In simple words', alt='Also recited as',
        vback='Read the whole Chalisa →', meaning='Meaning',
        page_desc=' Awadhi text, pronunciation, word meanings and a simple explanation.',
        title='Hanuman Chalisa: Lyrics with Meaning, Verse by Verse',
        desc='The complete Hanuman Chalisa by Tulsidas: all 40 chaupais and the dohas in Hindi (Awadhi), with English '
             'pronunciation, translation and a simple explanation of every verse.',
        h1='Hanuman Chalisa, with meaning', kicker='Prayers', home='Home',
        lede='The forty verses in praise of Hanuman, in the original Awadhi, with pronunciation, a translation and a simple '
             'explanation of every verse.',
        eyebrow='Tulsidas · 2 dohas, 40 chaupais and a closing doha',
        intro=['The Hanuman Chalisa is a hymn of forty verses (<i>chalis</i> means forty) in praise of Hanuman. It is '
               'traditionally ascribed to Goswami Tulsidas, the sixteenth-century poet of the Ramcharitmanas, and is written '
               'in Awadhi, the language of that book. It is probably the most often recited prayer in Hindu homes today.',
               'It opens with two dohas that ask for a clear mind and for strength, intelligence and knowledge. Chaupais 1 '
               'to 19 praise Hanuman and tell his deeds in the Ramayana; chaupais 20 to 40 tell what he does for those who '
               'remember him; a last doha asks him to live in the heart with Ram, Lakshman and Sita.',
               'Many people recite it on Tuesdays and Saturdays, in the morning or at dusk, after a bath and in front of a '
               'picture of Hanuman, but there is no strict rule: attention and devotion matter more than the time.',
               'Below is the whole text with pronunciation and a translation. Open any verse for the meaning of each word '
               'and a simple explanation.'],
        note='Text: the Gita Press edition (Gita Seva Trust), compared word by word with three other published copies; where '
             'you may meet a different reading, that verse\'s page says so. Pronunciation in plain Roman letters; '
             'meanings and explanations written for this site. Please report any errors.',
        all_verses='Read every verse →'),
    'hi': dict(
        name='हनुमान चालीसा', doha='दोहा {n}', chaupai='चौपाई {n}', closing='अन्तिम दोहा',
        words='शब्दार्थ', tr='भावार्थ', simple='सरल शब्दों में', alt='यह भी पढ़ा जाता है',
        vback='पूरी हनुमान चालीसा पढ़ें →', meaning='अर्थ',
        page_desc=' अवधी पाठ, शब्दार्थ, भावार्थ और सरल व्याख्या।',
        title='हनुमान चालीसा अर्थ सहित: हर चौपाई का भावार्थ और सरल व्याख्या',
        desc='गोस्वामी तुलसीदास कृत सम्पूर्ण हनुमान चालीसा: दोनों दोहे, चालीसों चौपाइयाँ और अन्तिम दोहा, हर एक का शब्दार्थ, भावार्थ और सरल व्याख्या।',
        h1='हनुमान चालीसा, अर्थ सहित', kicker='प्रार्थनाएँ', home='मुख्य पृष्ठ',
        lede='हनुमान जी की स्तुति के चालीस पद, मूल अवधी में, हर चौपाई के भावार्थ और सरल व्याख्या के साथ।',
        eyebrow='तुलसीदास · 2 दोहे, 40 चौपाइयाँ और अन्तिम दोहा',
        intro=['हनुमान चालीसा हनुमान जी की स्तुति में चालीस चौपाइयों का पाठ है। परम्परा से इसे रामचरितमानस के रचयिता गोस्वामी तुलसीदास '
               '(सोलहवीं शताब्दी) की रचना माना जाता है, और यह उसी की भाषा, अवधी में है। आज हिन्दू घरों में शायद यही सबसे अधिक पढ़ी जाने वाली प्रार्थना है।',
               'आरम्भ के दो दोहों में निर्मल मन और बल, बुद्धि, विद्या की प्रार्थना है। चौपाई 1 से 19 तक हनुमान जी की स्तुति और रामायण में उनके कार्य हैं; '
               'चौपाई 20 से 40 तक बताया गया है कि वे स्मरण करने वालों के लिए क्या करते हैं; अन्तिम दोहे में उन्हें राम, लक्ष्मण और सीता सहित हृदय में बसने की विनती है।',
               'बहुत लोग मंगलवार और शनिवार को, सुबह या सन्ध्या के समय, स्नान करके हनुमान जी के चित्र के सामने पाठ करते हैं, पर कोई कठोर नियम नहीं है: '
               'समय से अधिक महत्त्व ध्यान और भक्ति का है।',
               'नीचे पूरा पाठ भावार्थ के साथ है। किसी भी पद को खोलकर हर शब्द का अर्थ और सरल व्याख्या पढ़ें।'],
        note='पाठ: गीता प्रेस (गीता सेवा ट्रस्ट) का संस्करण, तीन अन्य प्रकाशित प्रतियों से शब्दशः मिलाकर; जहाँ कोई दूसरा पाठ भी प्रचलित है, '
             'उस पद के पृष्ठ पर बताया गया है। शब्दार्थ और व्याख्या इस साइट के लिए लिखे गए। कोई त्रुटि दिखे तो बताएँ।',
        all_verses='हर पद पढ़ें →'),
}
