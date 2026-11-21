/* Verse tools: Save (bookmark) and Picture card, plus text size. Per-viewer data stays in this browser. */
(function(){
  var SKEY='sd-saved', ZKEY='sd-size';
  function L(){return document.documentElement.getAttribute('data-lang')==='hi'?1:0}
  function load(k){try{return JSON.parse(localStorage.getItem(k)||'{}')}catch(e){return {}}}
  function store(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
  function pageName(){var p=location.pathname.split('/').pop()||'index.html';return p.indexOf('.html')<0?'index.html':p}
  function txt(el){return el?el.textContent.replace(/\s+/g,' ').trim():''}
  function both(card,sel){var b=card.querySelector(sel);if(!b)return['',''];return[txt(b.querySelector('.en'))||txt(b),txt(b.querySelector('.hi'))||txt(b)]}
  function verseData(card){
    var trDiv=Array.prototype.find.call(card.children,function(d){return d.tagName==='DIV'&&!d.classList.contains('simple')&&!d.classList.contains('v-head')&&d.querySelector('.label')});
    var tr=['',''];
    if(trDiv){tr=[Array.prototype.map.call(trDiv.querySelectorAll('p.en'),txt).filter(function(s){return s.indexOf('→')<0}).join(' '),
                 Array.prototype.map.call(trDiv.querySelectorAll('p.hi'),txt).filter(function(s){return s.indexOf('→')<0}).join(' ')]}
    var LC=document.documentElement.getAttribute('data-lang')||'en',cur=null;
    if(LC!=='en'&&LC!=='hi'){var o=function(sel){var b=card.querySelector(sel);var e=b&&b.querySelector('.'+LC);return e?txt(e):''};
      cur={t:o('.v-head h3'),r:o('.src'),tr:trDiv?Array.prototype.map.call(trDiv.querySelectorAll('p.'+LC),txt).filter(function(s){return s.indexOf('→')<0}).join(' '):''};
      if(!cur.tr)cur=null}
    return {key:pageName()+'#'+card.id,t:both(card,'.v-head h3'),r:both(card,'.src'),cur:cur,
      skt:Array.prototype.map.call(card.querySelectorAll('.skt'),function(p){return p.innerText.trim()}).join('\n'),tr:tr,at:Date.now()};
  }
  /* ---------- save ---------- */
  function paintSaved(){
    var s=load(SKEY);
    document.querySelectorAll('.v-save').forEach(function(b){
      var c=b.closest('.verse'); var on=c&&!!s[pageName()+'#'+c.id];
      b.classList.toggle('on',on); b.setAttribute('aria-pressed',on);
      b.innerHTML=on?'<span class="en xg xt xm xa xb xk xl">★ Saved</span><span class="hi">★ सहेजा</span><span class="gu">★ સાચવ્યું</span><span class="te">★ భద్రపరచబడింది</span><span class="mr">★ जतन केले</span><span class="ta">★ சேமிக்கப்பட்டது</span><span class="bn">★ সংরক্ষিত</span><span class="kn">★ ಉಳಿಸಲಾಗಿದೆ</span><span class="ml">★ സൂക്ഷിച്ചു</span>':'<span class="en xg xt xm xa xb xk xl">☆ Save</span><span class="hi">☆ सहेजें</span><span class="gu">☆ સાચવો</span><span class="te">☆ భద్రపరచండి</span><span class="mr">☆ जतन करा</span><span class="ta">☆ சேமி</span><span class="bn">☆ সংরক্ষণ করুন</span><span class="kn">☆ ಉಳಿಸಿ</span><span class="ml">☆ സൂക്ഷിക്കൂ</span>';
    });
  }
  /* ---------- picture card ---------- */
  var MS=null;function mw(ctx,t){if(!MS){MS=document.createElement('span');MS.setAttribute('aria-hidden','true');MS.style.cssText='position:absolute;left:-99999px;top:0;white-space:pre;visibility:hidden;letter-spacing:0;word-spacing:0';document.body.appendChild(MS)}MS.style.font=ctx.font;MS.textContent=t;var w=MS.getBoundingClientRect().width;return w>0?w:ctx.measureText(t).width}
  function wrap(ctx,text,max){var words=text.split(/\s+/),lines=[],cur='';words.forEach(function(w){var t=cur?cur+' '+w:w;if(mw(ctx,t)>max&&cur){lines.push(cur);cur=w}else cur=t});if(cur)lines.push(cur);return lines}
  async function makeCard(d){
    var W=1080,H=1350,c=document.createElement('canvas');c.width=W;c.height=H;var x=c.getContext('2d');
    /* centre each line by measuring it (Safari can draw canvas text left-aligned from the middle when relying on textAlign) */
    /* measure with the page (Safari's canvas mis-measures web fonts), then draw from the left edge */
    function ct(s,y){x.textAlign='left';x.direction='ltr';x.fillText(s,(W-mw(x,s))/2,y)}
    try{await Promise.all(['500 54px "Tiro Devanagari Sanskrit"','600 44px "Cormorant Garamond"','400 34px Nunito','400 34px Poppins'].map(function(f){return document.fonts.load(f,'ॐ अ A')}))}catch(e){}
    var g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,'#D8E8E2');g.addColorStop(.55,'#E4E3F0');g.addColorStop(1,'#F4EDE1');x.fillStyle=g;x.fillRect(0,0,W,H);
    var rg=x.createRadialGradient(W*.85,H*.92,10,W*.85,H*.92,520);rg.addColorStop(0,'rgba(126,106,58,.22)');rg.addColorStop(1,'rgba(126,106,58,0)');x.fillStyle=rg;x.fillRect(0,0,W,H);
    x.fillStyle='#7E6A3A';x.textAlign='center';x.font='400 86px "Tiro Devanagari Sanskrit", serif';ct('ॐ',170);
    x.strokeStyle='rgba(126,106,58,.45)';x.lineWidth=2;x.beginPath();x.moveTo(W/2-120,215);x.lineTo(W/2+120,215);x.stroke();
    var l=L();
    var TR=d.cur?d.cur.tr:(d.tr[l]||d.tr[0]),REF=d.cur&&d.cur.r?d.cur.r:(d.r[l]||d.r[0]);
    var TF=l&&!d.cur?'Poppins, sans-serif':'Nunito, "Noto Sans", sans-serif';
    /* shrink until the verse and its meaning fit between the divider (y=260) and the reference (y=H-220) */
    var k=1,sl,tl,total,TOP=260,BOT=H-220;
    for(;k>=.55;k-=.05){
      x.font='400 '+Math.round(64*k)+'px "Tiro Devanagari Sanskrit", serif';
      sl=[];d.skt.split('\n').slice(0,6).forEach(function(line){wrap(x,line,W-150).forEach(function(s){sl.push(s)})});
      x.font='400 '+Math.round((l&&!d.cur?46:50)*k)+'px '+TF;
      tl=wrap(x,TR,W-180);
      total=sl.length*96*k+90*k+tl.length*70*k;
      if(total<=BOT-TOP)break;
    }
    if(k<.55){k=.55;var room=Math.max(2,Math.floor((BOT-TOP-sl.length*96*k-90*k)/(70*k)));if(tl.length>room){tl=tl.slice(0,room);tl[room-1]=tl[room-1].replace(/\s+\S*$/,'')+' …'}total=sl.length*96*k+90*k+tl.length*70*k}
    var y=TOP+Math.max(0,(BOT-TOP-total)/2)+64*k;
    x.fillStyle='#20363A';x.font='400 '+Math.round(64*k)+'px "Tiro Devanagari Sanskrit", serif';
    sl.forEach(function(s){ct(s,y);y+=96*k});
    y+=10*k;x.fillStyle='rgba(32,54,58,.25)';x.fillRect(W/2-40,y-30*k,80,3);y+=60*k;
    x.fillStyle='#3C6C72';x.font='400 '+Math.round((l&&!d.cur?46:50)*k)+'px '+TF;
    tl.forEach(function(s){ct(s,y);y+=70*k});
    x.fillStyle='#83672C';x.font='600 46px "Cormorant Garamond", serif';ct(REF,H-140);
    x.fillStyle='#566B6D';x.font='400 30px Nunito, sans-serif';ct('Sanatan Dharma Saral · सनातन धर्म सरल',H-90);
    return c;
  }
  var modal=null;
  function showModal(canvas,d){
    if(!modal){modal=document.createElement('div');modal.className='vt-modal';modal.innerHTML='<div class="vt-box" role="dialog" aria-modal="true" aria-label="Verse picture"><img alt=""><p class="vt-hint"></p><div class="vt-row"><button type="button" class="vt-save"></button><button type="button" class="vt-close"></button></div></div>';document.body.appendChild(modal);
      modal.addEventListener('click',function(e){if(e.target===modal||e.target.classList.contains('vt-close'))modal.hidden=true});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&modal&&!modal.hidden)modal.hidden=true});}
    var l=L(),url=canvas.toDataURL('image/png');
    modal.querySelector('img').src=url; modal.querySelector('img').alt=d.t[l];
    var LC=document.documentElement.getAttribute('data-lang')||'en';
    var S={en:['Close','Save picture','Press and hold the picture to save or share it.','Saved ✓'],
      hi:['बन्द करें','चित्र सहेजें','चित्र को दबाकर रखें और सहेजें या भेजें।','सहेजा गया ✓'],
      gu:['બંધ કરો','ચિત્ર સાચવો','ચિત્રને દબાવી રાખો અને સાચવો અથવા મોકલો.','સાચવ્યું ✓'],
      te:['మూసివేయండి','చిత్రం భద్రపరచండి','భద్రపరచడానికి లేదా పంపడానికి చిత్రాన్ని నొక్కి పట్టుకోండి.','భద్రపరచబడింది ✓'],
      mr:['बंद करा','चित्र जतन करा','चित्र दाबून धरा आणि जतन करा किंवा पाठवा.','जतन केले ✓'],
      ta:['மூடு','படத்தைச் சேமி','சேமிக்க அல்லது அனுப்பப் படத்தை அழுத்திப் பிடியுங்கள்.','சேமிக்கப்பட்டது ✓'],
      bn:['বন্ধ করুন','ছবি সংরক্ষণ করুন','সংরক্ষণ বা পাঠাতে ছবিটি চেপে ধরে রাখুন।','সংরক্ষিত ✓'],
      kn:['ಮುಚ್ಚಿ','ಚಿತ್ರ ಉಳಿಸಿ','ಉಳಿಸಲು ಅಥವಾ ಕಳುಹಿಸಲು ಚಿತ್ರವನ್ನು ಒತ್ತಿ ಹಿಡಿಯಿರಿ.','ಉಳಿಸಲಾಗಿದೆ ✓'],
      ml:['അടയ്ക്കൂ','ചിത്രം സൂക്ഷിക്കൂ','സൂക്ഷിക്കാനോ അയയ്ക്കാനോ ചിത്രത്തിൽ അമർത്തിപ്പിടിക്കൂ.','സൂക്ഷിച്ചു ✓']}[LC]||null;
    if(!S)S=l?['बन्द करें','चित्र सहेजें','चित्र को दबाकर रखें और सहेजें या भेजें।','सहेजा गया ✓']:['Close','Save picture','Press and hold the picture to save or share it.','Saved ✓'];
    if(d.cur&&d.cur.t)modal.querySelector('img').alt=d.cur.t;
    modal.querySelector('.vt-close').textContent=S[0];
    var sv=modal.querySelector('.vt-save'); sv.textContent=S[1]; sv.hidden=false;
    modal.querySelector('.vt-hint').textContent=S[2];
    sv.onclick=function(){canvas.toBlob(function(blob){var name=(d.r[0]||'verse').replace(/[^\w.-]+/g,'-')+'.png';
        var f=window.File?new File([blob],name,{type:'image/png'}):null;
        if(f&&navigator.canShare&&navigator.canShare({files:[f]})&&/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)){navigator.share({files:[f]}).catch(function(){});return}
        var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},800);sv.textContent=S[3]},'image/png')};
    modal.hidden=false;
  }
  document.addEventListener('click',async function(e){
    var b=e.target.closest('.v-save');
    if(b){var c=b.closest('.verse');if(!c)return;var s=load(SKEY),d=verseData(c);if(s[d.key])delete s[d.key];else s[d.key]=d;store(SKEY,s);paintSaved();return}
    var im=e.target.closest('.v-img');
    if(im){var c2=im.closest('.verse');if(!c2)return;im.disabled=true;try{var d2=verseData(c2);showModal(await makeCard(d2),d2)}finally{im.disabled=false}}
    var z=e.target.closest('[data-size]');
    if(z&&z.tagName==='BUTTON'){setSize(z.dataset.size)}
  });
  /* ---------- text size ---------- */
  function setSize(sz){document.documentElement.setAttribute('data-size',sz);store(ZKEY,{s:sz});
    document.querySelectorAll('button[data-size]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.size===sz)})}
  setSize((load(ZKEY).s)||'m');
  paintSaved();
  document.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',function(){setTimeout(paintSaved,0)})});
})();

/* Print: a button in the top bar, a link in the footer, and print-friendly styles. */
(function(){
  var css='.print-btn{flex-shrink:0;display:inline-flex;align-items:center;gap:.3rem;font:inherit;font-size:.92rem;color:var(--ink,#20363A);background:var(--paper,#fff);border:1.5px solid var(--line,#ccd);border-radius:99px;padding:.26rem .7rem;cursor:pointer;white-space:nowrap}'+
  '.print-btn:hover{border-color:var(--indigo,#3C6C72)}.print-btn svg{width:16px;height:16px}'+
  '@media (max-width:560px){.print-btn .pl{display:none}.print-btn{padding:.3rem .5rem;order:3}}'+
  '.print-foot{margin:.6rem 0}.print-foot a{cursor:pointer}'+
  '.print-only{display:none}'+
  '@media print{'+
   '@page{margin:16mm 14mm}'+
   'html,body{background:#fff!important;color:#111!important}'+
   '.bar,.topnav,.menu,.lang,.print-btn,.print-foot,.listen,.conn,.v-save,.v-img,.vt-modal,.share,.chat,.ask-box,form,nav,button,.toc,div[style*="space-between"]:has(> a.more),p:has(> a.more:only-child),.read-btn,[data-read-id],.no-print{display:none!important}'+
   '*{box-shadow:none!important;text-shadow:none!important;animation:none!important;transition:none!important}'+
   '.hero{background:none!important;padding:0 0 8mm!important;color:#111!important}'+
   '.verse,.card,figure,table,.tldr{break-inside:avoid;page-break-inside:avoid;background:#fff!important;border-color:#bbb!important}'+
   'h1,h2,h3{break-after:avoid;color:#111!important}'+
   'a{color:#111!important;text-decoration:none!important}'+
   '.wrap{max-width:none!important}'+
   '.print-only{display:block!important;font-size:10pt;color:#555!important;border-top:1px solid #bbb;margin-top:8mm;padding-top:3mm}'+
  '}';
  var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
  var ic='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M6 14h12v7H6z"/></svg>';
  var opened=[];
  function doPrint(){window.print()}
  window.addEventListener('beforeprint',function(){opened=[];document.querySelectorAll('main details:not([open])').forEach(function(d){d.open=true;opened.push(d)})});
  window.addEventListener('afterprint',function(){opened.forEach(function(d){d.open=false});opened=[]});
  var bar=document.querySelector('.bar .wrap');
  if(bar){var b=document.createElement('button');b.type='button';b.className='print-btn';b.setAttribute('aria-label','Print this page');
    b.innerHTML=ic+'<span class="pl"><span class="en xg xt xm xa xb xk xl">Print</span><span class="hi">प्रिंट</span><span class="gu">પ્રિન્ટ</span><span class="te">ప్రింట్</span><span class="mr">प्रिंट</span><span class="ta">அச்சிடு</span><span class="bn">প্রিন্ট</span><span class="kn">ಮುದ್ರಿಸಿ</span><span class="ml">അച്ചടിക്കൂ</span></span>';b.addEventListener('click',doPrint);
    var lang=bar.querySelector('.lang');bar.insertBefore(b,lang||null)}
  var foot=document.querySelector('footer');
  if(foot){var p=document.createElement('p');p.className='print-foot';
    p.innerHTML='<a role="button" tabindex="0">'+'<span class="en xg xt xm xa xb xk xl">🖨 Print this page</span><span class="hi">🖨 यह पृष्ठ प्रिंट करें</span><span class="gu">🖨 આ પાનું પ્રિન્ટ કરો</span><span class="te">🖨 ఈ పేజీ ప్రింట్ చేయండి</span><span class="mr">🖨 हे पान प्रिंट करा</span><span class="ta">🖨 இந்தப் பக்கத்தை அச்சிடுங்கள்</span><span class="bn">🖨 এই পাতা প্রিন্ট করুন</span><span class="kn">🖨 ಈ ಪುಟವನ್ನು ಮುದ್ರಿಸಿ</span><span class="ml">🖨 ഈ പേജ് അച്ചടിക്കൂ</span></a>';
    var a=p.querySelector('a');a.addEventListener('click',doPrint);a.addEventListener('keydown',function(e){if(e.key==='Enter')doPrint()});
    foot.insertBefore(p,foot.firstChild);
    var po=document.createElement('p');po.className='print-only';
    po.textContent='Sanatan Dharma Saral · सनातन धर्म सरल — '+location.href.replace(/^https?:\/\//,'').split('#')[0];
    foot.appendChild(po)}
})();

/* Read aloud with the device's own voice (Sanskrit, then the meaning). Pronunciation depends on the phone. */
(function(){
  if(!('speechSynthesis' in window))return;
  var synth=window.speechSynthesis, current=null, toastShown=false;
  function L(){return document.documentElement.getAttribute('data-lang')==='hi'?1:0}
  function pick(langs){var vs=synth.getVoices();for(var i=0;i<langs.length;i++){var v=vs.find(function(x){return x.lang&&x.lang.replace('_','-').toLowerCase().indexOf(langs[i])===0});if(v)return v}return null}
  function clean(t){return t.replace(/[।॥|]+/g,'. ').replace(/[०-९0-9]+/g,' ').replace(/\s+/g,' ').trim()}
  function label(b,on){b.innerHTML=on?'<span class="en xg xt xm xa xb xk xl">■ Stop</span><span class="hi">■ रोकें</span><span class="gu">■ રોકો</span><span class="te">■ ఆపండి</span><span class="mr">■ थांबवा</span><span class="ta">■ நிறுத்து</span><span class="bn">■ থামান</span><span class="kn">■ ನಿಲ್ಲಿಸಿ</span><span class="ml">■ നിർത്തൂ</span>':'<span class="en xg xt xm xa xb xk xl">🔊 Read aloud</span><span class="hi">🔊 सुनाएँ</span><span class="gu">🔊 સંભળાવો</span><span class="te">🔊 చదివి వినిపించు</span><span class="mr">🔊 ऐकवा</span><span class="ta">🔊 கேளுங்கள்</span><span class="bn">🔊 শুনুন</span><span class="kn">🔊 ಕೇಳಿಸು</span><span class="ml">🔊 കേൾപ്പിക്കൂ</span>';b.setAttribute('aria-pressed',on)}
  function toast(){if(toastShown)return;toastShown=true;var t=document.createElement('div');t.className='ra-toast';t.setAttribute('role','status');
    t.innerHTML='<span class="en xg xt xm xa xb xk xl">Using your phone\'s voice. Sanskrit pronunciation may not be exact; learn chanting from a teacher.</span><span class="hi">आपके फ़ोन की आवाज़ से। संस्कृत उच्चारण पूरी तरह सही न भी हो; पाठ किसी गुरु से सीखें।</span><span class="gu">તમારા ફોનના અવાજથી. સંસ્કૃત ઉચ્ચાર પૂરેપૂરો સાચો ન પણ હોય; પાઠ કોઈ ગુરુ પાસે શીખો.</span><span class="te">మీ ఫోన్ గొంతుతో. సంస్కృత ఉచ్చారణ పూర్తిగా సరిగ్గా ఉండకపోవచ్చు; పఠనాన్ని గురువు దగ్గర నేర్చుకోండి.</span><span class="mr">तुमच्या फोनच्या आवाजात. संस्कृत उच्चार पूर्णपणे अचूक नसू शकतात; पठण एखाद्या गुरूंकडून शिका.</span><span class="ta">உங்கள் ஃபோனின் குரலில். சம்ஸ்கிருத உச்சரிப்பு முழுமையாகச் சரியாக இல்லாமல் இருக்கலாம்; பாராயணத்தை ஒரு குருவிடம் கற்றுக்கொள்ளுங்கள்.</span><span class="bn">আপনার ফোনের কণ্ঠে। সংস্কৃত উচ্চারণ পুরোপুরি নির্ভুল নাও হতে পারে; পাঠ কোনো গুরুর কাছে শিখুন।</span><span class="kn">ನಿಮ್ಮ ಫೋನಿನ ಧ್ವನಿಯಲ್ಲಿ. ಸಂಸ್ಕೃತ ಉಚ್ಚಾರ ಸಂಪೂರ್ಣ ಸರಿಯಾಗಿಲ್ಲದಿರಬಹುದು; ಪಠಣವನ್ನು ಗುರುವಿನಿಂದ ಕಲಿಯಿರಿ.</span><span class="ml">നിങ്ങളുടെ ഫോണിന്റെ ശബ്ദത്തിൽ. സംസ്കൃത ഉച്ചാരണം പൂർണ്ണമായി ശരിയാകണമെന്നില്ല; പാഠം ഒരു ഗുരുവിൽ നിന്ന് പഠിക്കൂ.</span>';
    document.body.appendChild(t);setTimeout(function(){t.remove()},6000)}
  function stop(){synth.cancel();if(current){label(current,false);current=null}}
  function speak(btn){
    var card=btn.closest('.verse');if(!card)return;
    if(current===btn){stop();return}
    stop();current=btn;label(btn,true);toast();
    var skt=Array.prototype.map.call(card.querySelectorAll('.skt'),function(p){return p.innerText}).join(' ');
    var trDiv=Array.prototype.find.call(card.children,function(d){return d.tagName==='DIV'&&!d.classList.contains('simple')&&d.querySelector('.label')});
    var l=L(), tr='';
    if(trDiv)tr=Array.prototype.map.call(trDiv.querySelectorAll(l?'p.hi':'p.en'),function(p){return p.textContent}).filter(function(s){return s.indexOf('→')<0}).join(' ');
    var parts=[[clean(skt),['sa','hi','mr','ne'],.82],[tr,l?['hi']:['en-in','en'],.95]];
    var queue=parts.filter(function(p){return p[0]}).map(function(p){var u=new SpeechSynthesisUtterance(p[0]);var v=pick(p[1]);if(v){u.voice=v;u.lang=v.lang}else{u.lang=p[1][0]==='sa'?'hi-IN':(l?'hi-IN':'en-IN')}u.rate=p[2];return u});
    if(!queue.length){stop();return}
    queue[queue.length-1].onend=function(){if(current===btn){label(btn,false);current=null}};
    queue.forEach(function(u){u.onerror=function(){if(current===btn){label(btn,false);current=null}};synth.speak(u)});
  }
  var st=document.createElement('style');
  st.textContent='.listen .v-say{font:inherit;font-size:.9rem;border:0;background:none;padding:0;color:var(--ink-2);cursor:pointer}.listen .v-say:hover,.listen .v-say[aria-pressed="true"]{color:var(--kumkum)}'+
    '.ra-toast{position:fixed;left:50%;bottom:max(16px,env(safe-area-inset-bottom));transform:translateX(-50%);z-index:70;max-width:min(92vw,440px);background:var(--ink,#20363A);color:var(--paper,#fff);padding:.65rem 1rem;border-radius:14px;font-size:.88rem;box-shadow:0 8px 24px rgba(0,0,0,.2)}'+
    '@media print{.v-say,.ra-toast{display:none!important}}';
  document.head.appendChild(st);
  document.querySelectorAll('.verse .listen').forEach(function(row){
    if(row.querySelector('.v-say'))return;
    var b=document.createElement('button');b.type='button';b.className='v-say';label(b,false);
    b.title='Uses your device voice';
    row.insertBefore(b,row.firstChild);
  });
  document.addEventListener('click',function(e){var b=e.target.closest('.v-say');if(b)speak(b)});
  if(synth.onvoiceschanged!==undefined)synth.onvoiceschanged=function(){};
  addEventListener('pagehide',stop);
})();

/* Tap a word: turns each verse's word-by-word list into tappable Sanskrit words. */
(function(){
  function L(){return document.documentElement.getAttribute('data-lang')==='hi'?1:0}
  var st=document.createElement('style');
  st.textContent='.wbw{margin:.2rem 0 .6rem}.wbw-h{font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;font-weight:700;color:var(--gold);margin:0 0 .35rem}'+
   '.wbw-row{display:flex;flex-wrap:wrap;gap:.3rem}.wbw-row button{font:inherit;font-family:var(--f-skt,"Tiro Devanagari Sanskrit",serif);font-size:1.05rem;line-height:1.3;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:10px;padding:.12rem .55rem;cursor:pointer}'+
   '.wbw-row button[aria-pressed="true"]{background:var(--indigo);border-color:var(--indigo);color:var(--paper)}'+
   '.wbw-out{margin:.45rem 0 0;padding:.55rem .8rem;border-radius:12px;background:var(--paper-2);font-size:.98rem;min-height:2.4rem}.wbw-out b{font-family:var(--f-skt,"Tiro Devanagari Sanskrit",serif);font-weight:400;font-size:1.1rem;margin-right:.4rem}'+
   '.wbw-all{font:inherit;font-size:.85rem;border:0;background:none;color:var(--ink-2);text-decoration:underline;cursor:pointer;padding:0;margin-top:.35rem}'+
   '.verse details.words.wbw-src{display:none}.verse details.words.wbw-src.wbw-show{display:block}'+
   '@media print{.wbw{display:none!important}.verse details.words.wbw-src{display:block!important}}';
  document.head.appendChild(st);
  document.querySelectorAll('.verse details.words').forEach(function(d){
    var dts=d.querySelectorAll('dt'); if(!dts.length||d.hasAttribute('data-plain'))return;
    var box=document.createElement('div'); box.className='wbw';
    box.innerHTML='<p class="wbw-h"><span class="en xg xt xm xa xb xk xl">Tap a word for its meaning</span><span class="hi">अर्थ जानने के लिए शब्द छुएँ</span><span class="gu">અર્થ જાણવા શબ્દને સ્પર્શો</span><span class="te">అర్థం కోసం పదాన్ని తాకండి</span><span class="mr">अर्थ जाणण्यासाठी शब्दाला स्पर्श करा</span><span class="ta">பொருள் அறியச் சொல்லைத் தொடுங்கள்</span><span class="bn">অর্থ জানতে শব্দ ছুঁয়ে দেখুন</span><span class="kn">ಅರ್ಥ ತಿಳಿಯಲು ಪದವನ್ನು ಮುಟ್ಟಿ</span><span class="ml">അർത്ഥം അറിയാൻ വാക്കിൽ തൊടൂ</span></p><div class="wbw-row"></div><p class="wbw-out" aria-live="polite"><span class="en xg xt xm xa xb xk xl">Tap any Sanskrit word above.</span><span class="hi">ऊपर किसी भी संस्कृत शब्द को छुएँ।</span><span class="gu">ઉપરના કોઈ પણ સંસ્કૃત શબ્દને સ્પર્શો.</span><span class="te">పైన ఏ సంస్కృత పదాన్నైనా తాకండి.</span><span class="mr">वरील कोणत्याही संस्कृत शब्दाला स्पर्श करा.</span><span class="ta">மேலே உள்ள எந்தச் சம்ஸ்கிருதச் சொல்லையும் தொடுங்கள்.</span><span class="bn">ওপরের যেকোনো সংস্কৃত শব্দ ছুঁয়ে দেখুন।</span><span class="kn">ಮೇಲಿನ ಯಾವುದೇ ಸಂಸ್ಕೃತ ಪದವನ್ನು ಮುಟ್ಟಿ.</span><span class="ml">മുകളിലുള്ള ഏത് സംസ്കൃതവാക്കിലും തൊടൂ.</span></p><button type="button" class="wbw-all"><span class="en xg xt xm xa xb xk xl">Show the full word list</span><span class="hi">पूरी शब्द-सूची दिखाएँ</span><span class="gu">આખી શબ્દ-સૂચિ બતાવો</span><span class="te">పూర్తి పదాల జాబితా చూపించు</span><span class="mr">संपूर्ण शब्दसूची दाखवा</span><span class="ta">முழுச் சொல்பட்டியலைக் காட்டு</span><span class="bn">পুরো শব্দতালিকা দেখান</span><span class="kn">ಪೂರ್ಣ ಪದಪಟ್ಟಿ ತೋರಿಸಿ</span><span class="ml">മുഴുവൻ വാക്കുകളുടെ പട്ടിക കാണിക്കൂ</span></button>';
    var row=box.querySelector('.wbw-row'), out=box.querySelector('.wbw-out');
    dts.forEach(function(dt){
      var dd=dt.nextElementSibling; var b=document.createElement('button'); b.type='button'; b.textContent=dt.textContent; b.setAttribute('aria-pressed','false');
      b.addEventListener('click',function(){
        row.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed','false')}); b.setAttribute('aria-pressed','true');
        var en=dd&&dd.querySelector('.en'), hi=dd&&dd.querySelector('.hi'), gu=dd&&dd.querySelector('.gu'), te=dd&&dd.querySelector('.te'), mr=dd&&dd.querySelector('.mr'), ta=dd&&dd.querySelector('.ta'), bn=dd&&dd.querySelector('.bn'), kn=dd&&dd.querySelector('.kn'), ml=dd&&dd.querySelector('.ml');/*gu-te-mr-ta-bn-kn-ml*/
        out.innerHTML='<b></b><span class="en'+(gu?' xg':'')+(te?' xt':'')+(mr?' xm':'')+(ta?' xa':'')+(bn?' xb':'')+(kn?' xk':'')+(ml?' xl':'')+'"></span><span class="hi"></span>'+(gu?'<span class="gu"></span>':'')+(te?'<span class="te"></span>':'')+(mr?'<span class="mr"></span>':'')+(ta?'<span class="ta"></span>':'')+(bn?'<span class="bn"></span>':'')+(kn?'<span class="kn"></span>':'')+(ml?'<span class="ml"></span>':'');
        out.querySelector('b').textContent=dt.textContent;
        out.querySelector('.en').textContent=(en?en.textContent:(dd?dd.textContent:''));
        out.querySelector('.hi').textContent=(hi?hi.textContent:(dd?dd.textContent:''));
        if(gu)out.querySelector('.gu').textContent=gu.textContent;
        if(te)out.querySelector('.te').textContent=te.textContent;
        if(mr)out.querySelector('.mr').textContent=mr.textContent;
        if(ta)out.querySelector('.ta').textContent=ta.textContent;
        if(bn)out.querySelector('.bn').textContent=bn.textContent;
        if(kn)out.querySelector('.kn').textContent=kn.textContent;
        if(ml)out.querySelector('.ml').textContent=ml.textContent;
      });
      row.appendChild(b);
    });
    box.querySelector('.wbw-all').addEventListener('click',function(){d.classList.toggle('wbw-show');d.open=d.classList.contains('wbw-show')});
    d.classList.add('wbw-src');
    d.parentNode.insertBefore(box,d);
  });
})();

/* Report a mistake: links each verse to the contact page with the reference filled in. */
(function(){
  document.querySelectorAll('.verse .listen').forEach(function(row){
    if(row.querySelector('.v-report'))return;
    var card=row.closest('.verse'), src=card&&card.querySelector('.src .en');
    var ref=(src?src.textContent.trim():'')+(card&&card.id?' ('+(location.pathname.split('/').pop()||'index.html')+'#'+card.id+')':'');
    var a=document.createElement('a'); a.className='v-report'; a.rel='nofollow'; a.href='contact.html?topic=correction&ref='+encodeURIComponent(ref);
    a.innerHTML='<span class="en xg xt xm xa xb xk xl">⚑ Report a mistake</span><span class="hi">⚑ त्रुटि बताएँ</span><span class="gu">⚑ ભૂલ જણાવો</span><span class="te">⚑ తప్పు తెలియజేయండి</span><span class="mr">⚑ चूक कळवा</span><span class="ta">⚑ பிழையைத் தெரிவியுங்கள்</span><span class="bn">⚑ ভুল জানান</span><span class="kn">⚑ ತಪ್ಪು ತಿಳಿಸಿ</span><span class="ml">⚑ തെറ്റ് അറിയിക്കൂ</span>';
    row.appendChild(a);
  });
  var st=document.createElement('style');st.textContent='.listen .v-report{font-size:.9rem;color:var(--ink-2);text-decoration:none}.listen .v-report:hover{color:var(--kumkum)}@media print{.v-report{display:none!important}}';document.head.appendChild(st);
})();
