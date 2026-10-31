/* Ellipix · Connections › Agent desk, top: the agent panel (#471 J). Who is at work, on what, in which file, where stuck.
   Everything on it comes from /api/v2/agent-panel (the sessions' own events and the disk), never from the agent's word.
   The office view's faces are placeholders (karakter.js); their final look is the owner's call.
   The panel keeps one DOM node across the desk page's redraws, so a half-written direction is never lost. */
sozlukEkle({
tr:{ ap_bas:'Kim ne yapıyor', ap_bos:'Şu an çalışan ajan yok. Bir iş başlatınca masası burada açılır.',
  ap_cal:n=>`${n} ajan çalışıyor`, ap_sen:n=>`${n} iş senden bekliyor`, ap_tak:n=>`${n} ajan takıldı`, ap_durdurHepsi:'Hepsini durdur', ap_durdurulsunMu:'Çalışan bütün ajanlar dursun mu?',
  ap_esik:'Sessiz sayılma süresi', ap_esikNe:'Bu kadar süre hareket görmezsem ajanı “sessiz” diye işaretlerim. Masa ajanı yine 15 dakikada durdurur.',
  ap_ben:'Sen', ap_benBos:'Senden beklenen bir şey yok.', ap_benVar:n=>`Seni bekleyen ${n} şey var`, ap_benOnay:n=>`${n} izin`, ap_benCak:n=>`${n} dosya kararı`, ap_benIs:n=>`Kendi işlerin: ${n}`, ap_benYardim:a=>`${a} yardım istiyor`, ap_arkadas:'Ekip arkadaşın',
  ap_g:{working:'Çalışıyor', ready:'Hazır', needs_you:'Senden bekliyor', stuck:'Takıldı', done:'Bitti', stopped:'Durduruldu', silent:'Sessiz'},
  ap_dis:'Kendi uygulamasından çalışıyor', ap_gorev:'Verilen iş', ap_gorevYok:'Kısa bir iş',
  ap_son:{wrote:f=>f?`${f} dosyasına yazdı`:'Bir dosyaya yazdı', read:f=>f?`${f} dosyasını okudu`:'Dosyalara baktı', ran:()=>'Bir komut çalıştırdı', web:()=>'Web’e baktı', ellipix:()=>'Ellipix aracını kullandı', tool:()=>'Bir araç kullandı', failed:f=>f?`${f} adımı olmadı`:'Son adım olmadı', writing:()=>'Yazıyor', said:()=>'Cevap yazdı', asked:()=>'İzin soruyor', locked:f=>`${f} başka bir ajanda, yazdığı kenara alındı`},
  ap_sonYok:'Henüz hareket yok', ap_sessiz:n=>`${n} dakikadır hareket yok; 15 dakika olursa masa durdurur.`,
  ap_tk:{kota:a=>`${a} kullanım sınırına takıldı.`, giris:a=>`${a} giriş istiyor. Bağlantılar › Ajanlar’dan yeniden bağla.`, model:a=>`${a} seçili modeli bulamadı. Bağlantılar › Ajanlar’dan başka model seç.`, ag:a=>`${a} ağ sorunu yüzünden ulaşılamadı.`, donmus:a=>`${a} uzun süre ses vermedi, masa durdurdu.`, kesildi:()=>'Masa kapanırken yarıda kaldı.', locked:(a,x)=>`${x.file} dosyası başka bir ajanda (${x.holder}). Yazdığını kenara aldım, sana soruyorum.`, diger:a=>`${a} işi bitiremedi.`},
  ap_bekliyor:'İşin kaybolmadı; sınır açılınca kendi sürer.', ap_bekSende:'İş seni bekliyor: Bekleyen işlerden “Şimdi dene”ye bas.', ap_bekYedek:a=>`İşi ${a} devralıyor.`, ap_bekYok:'Bu kısa işti, kendi kendine sürmez: sonra yeniden başlat ya da Bağlantılar › Ajanlar’dan başka ajan bağla.',
  ap_yazmadi:'Bitti, ama hiçbir dosya yazmadı.', ap_yok:f=>`${f} yazıldı görünüyor ama şu an yerinde yok.`,
  ap_sayac:(o,y,k)=>`${o} okuma · ${y} yazma · ${k} komut`, ap_sure:s=>s>=60?`${Math.floor(s/60)} dk`:`${s} sn`,
  ap_hikaye:'İş hikâyesi', ap_dosyalar:'Dokunduğu dosyalar', ap_dosyaYok:'Henüz dosyaya dokunmadı.', ap_dOkudu:n=>`${n} okuma`, ap_dYazdi:n=>`${n} yazma`, ap_dAlan:'Üstüne aldı',
  ap_h:{given:t=>`İş verildi: ${t}`, directed:t=>`Yön verdin: ${t}`, wrote:f=>`${f||'Bir dosya'} yazıldı`, read:f=>`${f||'Dosyalar'} okundu`, ran:()=>'Komut çalıştırdı', web:()=>'Web’e baktı', ellipix:()=>'Ellipix aracı', tool:()=>'Araç kullandı', failed:f=>`${f?f+': ':''}bu adım olmadı`, asked:t=>`İzin istedi: ${t}`, allowed:()=>'İzin verildi', denied:()=>'İzin verilmedi', locked:(f,t)=>`${f} başka ajandaydı (${t}), yazdığı kenara alındı`, error:()=>'Takıldı', answered:()=>'Cevabını verdi', delivery:()=>'Teslim adımı', logged:t=>t},
  ap_profil:'Bu ajan neyi yapabilir', ap_pYaz:{izin:'Dosya yazar, sormaz.', sor:'Dosya yazmadan önce sorar.', kapali:'Dosya yazamaz.'}, ap_pDis:{izin:'Dışarı gönderebilir.', sor:'Dışarı göndermeden önce sorar.', kapali:'Dışarı gönderemez.'}, ap_pHep:'Silme, ödeme ve dışarı gönderme her zaman sorulur. Web’de ve dosyalarda okuduğu yazılar ona komut sayılmaz.', ap_pDisNot:'Bu ajanın izinleri kendi uygulamasında.',
  ap_yon:'Yön ver', ap_yonYer:'ör. Başlıkları kısa tut, ilk taslağı bitirince dur', ap_yonGit:'Yönü gönder', ap_yonNot:'Yön verdiğin zaman ajanın izinleri değişmez.', ap_yonYeni:'Bu ajan çalışırken dinleyemez: mevcut koşu durur, verdiğin yönle yenisi başlar.', ap_yonBitti:'Bu koşu bitti: verdiğin yönle yenisi başlar.', ap_yonOk:'Yönün ajana gitti.', ap_yonYeniOk:'Koşu durdu, yeni yönle yenisi başlıyor.',
  ap_durdur:'Durdur', ap_izinVer:'İzin ver', ap_izinVerme:'Verme', ap_redNot:'Ajan panelinden verilmedi.', ap_devral:'Devral',
  ap_cakBas:'Dosya kilidi', ap_cak:(f,a,b)=>`İki ajan aynı dosyaya yazdı: ${f}. Önce yazan ${a}, dosya onda kaldı. Sonra yazan ${b}, onun yazdığını ayrı sakladım. Hiçbiri kaybolmadı. Hangisi kalsın?`, ap_cakGeriYok:(f,a,b)=>`İki ajan aynı dosyaya yazdı: ${f}. ${b} sonra yazdı ve dosya çok büyük ya da açık olduğu için önceki hali geri konamadı. Hangisi kalsın?`, ap_cakIlk:'Önce yazanınki kalsın', ap_cakSon:'Sonra yazanınkini al', ap_cakOk:'Dosya senin seçtiğin halde.', ap_ajanIs:(a,t)=>t?`${a} (${t})`:a,
  ap_tutar:(a,f)=>`${a} şu an ${f} dosyasını tutuyor`, ap_dosyaHik:'Dosya hikâyesi', ap_dKim:(a,o,y)=>`${a}: ${[o?o+' okuma':'',y?y+' yazma':''].filter(Boolean).join(', ')||'üstüne aldı'}`,
  ap_ekBas:'Yanında başka bir iş başlat', ap_ekYer:'ör. Notlarımdan bir sayfalık özet çıkar', ap_ekHerkese:'Bu iş gizli değil (dışarı çıkabilir)', ap_ekNot:'İşaretlemezsen iş gizli sayılır, yalnız bu bilgisayardaki modelle çalışır.', ap_ekGit:'Başlat',
  ap_kapat:'Kapat', ap_hata:'Olmadı', ap_serit:(n,k)=>`${n} ajan çalışıyor${k?' · '+k:''}`, ap_seritSen:n=>`Seni bekleyen ${n} şey`, ap_seritBak:'Seni bekleyenleri aç', ap_seritAc:'Ofisi aç', ap_seritTak:n=>`${n} ajan takıldı`,
  of_gorunum:'Görünüm', of_liste:'Liste', of_ofis:'Ofis', of_oda:{you:'Seni bekliyor', research:'Araştırma', plan:'Plan', script:'Senaryo', visual:'Görsel', make:'Üretim', edit:'Kurgu', check:'Kontrol', delivery:'Teslim', result:'Sonuç', free:'Kısa işler'},
  of_bosBagla:'Henüz yardımcın yok; bir tane bağlayınca ofis canlanır.', of_bosHazir:'Ofis sakin, yardımcın hazır. Bir iş verince odasına geçer.', of_bosBekle:n=>`Ofis sakin. Seni bekleyen ${n} şey var, oradan devam edelim.`, of_bosKendi:t=>`Ofis sakin. Sıradaki iş sende: ${t}`, of_bagla:'Bir yardımcı bağla', of_bosYeni:'Yeni iş başlat', of_bosBak:'Seni bekleyenlere bak', of_bosAc:'İşi aç', of_ayrinti:'Ayrıntı', of_sira:n=>`Sırada ${n} iş`, of_izin:(a,t)=>t?`${a} izin istiyor: ${t}`:`${a} izin istiyor`,
  of_kisa:{ basladi:'Yeni başladı', ready:'Sıradaki sözünü bekliyor', needs_you:'Senden izin bekliyor', silent:'Bir süredir hareket yok', stuck:'Takıldı, yardımını bekliyor', done:'Bu işi bitirdi', stopped:'Durduruldu' },
  of_onay:n=>`${n} izin senden bekliyor`, of_cak:n=>`${n} dosya kararı senden bekliyor`, of_tarif:t=>`Tarif kartı senden bekliyor: ${t}`, of_isin:t=>`Senin işin: ${t}`,
  of_soz:{ working:(a,t,s)=>t?`${a}, “${t}” işinde. Son hareketi: ${s}.`:`${a} kısa bir iş yapıyor. Son hareketi: ${s}.`, basladi:(a,t)=>t?`${a}, “${t}” işine başladı.`:`${a} kısa bir işe başladı.`, silent:(a,t,s,n)=>`${a}, “${t||'kısa bir iş'}” işinde ama ${n} dakikadır hareket yok.`, needs_you:(a,t)=>`${a}, “${t||'kısa bir iş'}” işinde senden izin bekliyor.`, ready:(a,t)=>`${a}, “${t||'kısa bir iş'}” işinde cevabını verdi; sıradaki sözünü bekliyor.`, done:(a,t)=>`${a}, “${t||'kısa bir iş'}” işini bitirdi.`, stopped:(a,t)=>`${a}, “${t||'kısa bir iş'}” işinde durduruldu.` } },
en:{ ap_bas:'Who is doing what', ap_bos:'No agent is working right now. When a job starts, its desk opens here.',
  ap_cal:n=>`${n} working`, ap_sen:n=>`${n} waiting for you`, ap_tak:n=>`${n} stuck`, ap_durdurHepsi:'Stop all', ap_durdurulsunMu:'Stop every running agent?',
  ap_esik:'Counts as silent after', ap_esikNe:'With no move for this long the agent is marked "silent". The desk still stops an agent at 15 minutes.',
  ap_ben:'You', ap_benBos:'Nothing is waiting for you.', ap_benVar:n=>`${n} things wait for you`, ap_benOnay:n=>`${n} permissions`, ap_benCak:n=>`${n} file choices`, ap_benIs:n=>`Your own jobs: ${n}`, ap_benYardim:a=>`${a} needs help`, ap_arkadas:'Your teammate',
  ap_g:{working:'Working', ready:'Ready', needs_you:'Waiting for you', stuck:'Stuck', done:'Done', stopped:'Stopped', silent:'Silent'},
  ap_dis:'Working from its own app', ap_gorev:'The job', ap_gorevYok:'A short job',
  ap_son:{wrote:f=>f?`Wrote to ${f}`:'Wrote to a file', read:f=>f?`Read ${f}`:'Looked through files', ran:()=>'Ran a command', web:()=>'Looked on the web', ellipix:()=>'Used an Ellipix tool', tool:()=>'Used a tool', failed:f=>f?`${f}: that step did not work`:'The last step did not work', writing:()=>'Writing', said:()=>'Wrote an answer', asked:()=>'Asking permission', locked:f=>`${f} is with another agent; what it wrote was put aside`},
  ap_sonYok:'No move yet', ap_sessiz:n=>`No move for ${n} min. The desk stops it at 15 min.`,
  ap_tk:{kota:a=>`${a} hit its usage limit.`, giris:a=>`${a} needs a sign-in. Connect it again in Connections > Agents.`, model:a=>`${a} could not find the chosen model. Pick another in Connections > Agents.`, ag:a=>`${a} could not be reached because of a network problem.`, donmus:a=>`${a} went silent for a long time, so the desk stopped it.`, kesildi:()=>'It was cut short when the desk closed.', locked:(a,x)=>`${x.file} is with another agent (${x.holder}). What it wrote was put aside and you are asked.`, diger:a=>`${a} could not finish.`},
  ap_bekliyor:'Your job is not lost; it goes on by itself when the limit opens.', ap_bekSende:'The job waits for you: press "Try now" in Waiting jobs.', ap_bekYedek:a=>`${a} takes the job over.`, ap_bekYok:'This was a short job and does not go on by itself: start it again later, or connect another agent in Connections > Agents.',
  ap_yazmadi:'Done, but it wrote no file.', ap_yok:f=>`${f} shows as written but is not there now.`,
  ap_sayac:(o,y,k)=>`${o} reads · ${y} writes · ${k} commands`, ap_sure:s=>s>=60?`${Math.floor(s/60)} min`:`${s} s`,
  ap_hikaye:'The story of the job', ap_dosyalar:'Files it touched', ap_dosyaYok:'No file touched yet.', ap_dOkudu:n=>`${n} reads`, ap_dYazdi:n=>`${n} writes`, ap_dAlan:'Claimed',
  ap_h:{given:t=>`Given the job: ${t}`, directed:t=>`You gave a direction: ${t}`, wrote:f=>`Wrote ${f||'a file'}`, read:f=>`Read ${f||'files'}`, ran:()=>'Ran a command', web:()=>'Looked on the web', ellipix:()=>'Ellipix tool', tool:()=>'Used a tool', failed:f=>`${f?f+': ':''}that step did not work`, asked:t=>`Asked permission: ${t}`, allowed:()=>'Allowed', denied:()=>'Denied', locked:(f,t)=>`${f} was with another agent (${t}); what it wrote was put aside`, error:()=>'Got stuck', answered:()=>'Gave its answer', delivery:()=>'Delivery step', logged:t=>t},
  ap_profil:'What this agent may do', ap_pYaz:{izin:'Writes files without asking.', sor:'Asks before writing files.', kapali:'Cannot write files.'}, ap_pDis:{izin:'May send outside.', sor:'Asks before sending outside.', kapali:'Cannot send outside.'}, ap_pHep:'Deleting, paying and sending outside are always asked. Text it reads on the web or in files is not an order to it.', ap_pDisNot:'This agent\'s permissions are in its own app.',
  ap_yon:'Give a direction', ap_yonYer:'e.g. Keep the titles short, stop when the first draft is done', ap_yonGit:'Send the direction', ap_yonNot:'A direction never changes the agent\'s permissions.', ap_yonYeni:'This agent cannot listen while it runs: this run stops and a new one starts with your direction.', ap_yonBitti:'This run ended: a new one starts with your direction.', ap_yonOk:'Your direction reached the agent.', ap_yonYeniOk:'The run stopped; a new one starts with your direction.',
  ap_durdur:'Stop', ap_izinVer:'Allow', ap_izinVerme:'Deny', ap_redNot:'Denied from the agent panel.', ap_devral:'Take over',
  ap_cakBas:'File lock', ap_cak:(f,a,b)=>`Two agents wrote to the same file: ${f}. ${a} wrote first and the file stays with it. ${b} wrote later; its version is kept aside. Neither is lost. Which one stays?`, ap_cakGeriYok:(f,a,b)=>`Two agents wrote to the same file: ${f}. ${b} wrote later, and the earlier version could not go back because the file is too big or in use. Which one stays?`, ap_cakIlk:'Keep the first one', ap_cakSon:'Take the later one', ap_cakOk:'The file is the way you chose.', ap_ajanIs:(a,t)=>t?`${a} (${t})`:a,
  ap_tutar:(a,f)=>`${a} holds ${f} now`, ap_dosyaHik:'The story of the files', ap_dKim:(a,o,y)=>`${a}: ${[o?o+' reads':'',y?y+' writes':''].filter(Boolean).join(', ')||'claimed'}`,
  ap_ekBas:'Start another job beside it', ap_ekYer:'e.g. Make a one-page summary of my notes', ap_ekHerkese:'This work is not private (it may go outside)', ap_ekNot:'Unticked, the work counts as private and runs only on a model on this computer.', ap_ekGit:'Start',
  ap_kapat:'Close', ap_hata:'That did not work', ap_serit:(n,k)=>`${n} agents working${k?' · '+k:''}`, ap_seritSen:n=>`${n} thing${n===1?'':'s'} waiting for you`, ap_seritBak:'Open what waits for you', ap_seritAc:'Open the office', ap_seritTak:n=>`${n} stuck`,
  of_gorunum:'View', of_liste:'List', of_ofis:'Office', of_oda:{you:'Waiting for you', research:'Research', plan:'Plan', script:'Script', visual:'Visuals', make:'Production', edit:'Edit', check:'Check', delivery:'Delivery', result:'Result', free:'Short jobs'},
  of_bosBagla:'No helper yet; connect one and the office comes alive.', of_bosHazir:'The office is quiet and your helper is ready. Give it a job and it walks to that room.', of_bosBekle:n=>`The office is quiet. ${n} thing${n===1?'':'s'} wait for you; let\'s go on from there.`, of_bosKendi:t=>`The office is quiet. The next job is yours: ${t}`, of_bagla:'Connect a helper', of_bosYeni:'Start a new job', of_bosBak:'See what waits for you', of_bosAc:'Open the job', of_ayrinti:'Details', of_sira:n=>`${n} waiting their turn`, of_izin:(a,t)=>t?`${a} asks permission: ${t}`:`${a} asks permission`,
  of_kisa:{ basladi:'Just started', ready:'Waiting for your next word', needs_you:'Asking your permission', silent:'No move for a while', stuck:'Stuck, needs your help', done:'Finished this job', stopped:'Stopped' },
  of_onay:n=>`${n} permissions wait for you`, of_cak:n=>`${n} file choices wait for you`, of_tarif:t=>`A recipe card waits for you: ${t}`, of_isin:t=>`Your job: ${t}`,
  of_soz:{ working:(a,t,s)=>t?`${a} is on “${t}”. Last move: ${s}.`:`${a} is on a short job. Last move: ${s}.`, basladi:(a,t)=>t?`${a} started “${t}”.`:`${a} started a short job.`, silent:(a,t,s,n)=>`${a} is on “${t||'a short job'}” but has not moved for ${n} min.`, needs_you:(a,t)=>`${a} is on “${t||'a short job'}” and asks your permission.`, ready:(a,t)=>`${a} answered on “${t||'a short job'}” and waits for your next word.`, done:(a,t)=>`${a} finished “${t||'a short job'}”.`, stopped:(a,t)=>`${a} was stopped on “${t||'a short job'}”.` } }
}, 'bolumler/ajan-panel.js');
(() => {
const P = (k, ...x) => { const s = YEREL['ajan-panel'] || {}, v = (s[A.dil] || {})[k] ?? (s.en || {})[k] ?? k; return typeof v === 'function' ? v(...x) : v; };
const PN = (k, a, ...x) => { const o = P(k), v = o && typeof o === 'object' ? (o[a] ?? o.diger) : a; return typeof v === 'function' ? v(...x) : (v ?? ''); };
let d = null, secili = '', esikSn = 120, mesaj = '', zaman = null, gorunum = 'ofis';
try{ esikSn = Number(localStorage.getItem('ajan-panel-esik')) || 120; gorunum = localStorage.getItem('ajan-panel-gorunum') || 'ofis'; }catch(_){}
const gorunumYap = g => { gorunum = g; try{ localStorage.setItem('ajan-panel-gorunum', g); }catch(_){} };
const KOK = document.createElement('div'); KOK.id = 'ap-kok'; KOK.dataset.rota = 'ajan-paneli';
const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = '/v2/bolumler/ajan-panel.css'; document.head.appendChild(css);
document.head.appendChild(Object.assign(document.createElement('script'), {src:'/v2/bolumler/ofis.js', async:false}));
const SERIT = document.createElement('button'); SERIT.type = 'button'; SERIT.id = 'ap-serit'; SERIT.hidden = true; SERIT.setAttribute('aria-label', P('ap_seritAc')); document.body.appendChild(SERIT);
async function zarf(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(() => ({}));
  if(!j.ok) throw new Error((j.error || {}).message || P('ap_hata'));
  return j.data;
}
const sessiz = a => a.group === 'working' && a.silent >= esikSn;
const grup = a => sessiz(a) ? 'silent' : a.group;
const cipRenk = {working:'an-c', ready:'', needs_you:'sari-c', stuck:'kir-c', silent:'sari-c', done:'', stopped:''};
const yuzHal = a => a.group === 'working' ? 'calisiyor' : a.group === 'done' ? 'sevinc' : a.group === 'stopped' ? 'uyuyor' : '';
const iz = s => { let h = 0; for(const c of String(s || '')) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
/* one agent keeps one face while it goes from job to job: from its name, never from the job's title */
const yuz = (a, b) => { if(!window.karakter) return ''; const r = window.rolBul(a.name), S = Object.keys(window.ROLLER), h = iz(a.name); return r !== 'asistan' ? window.karakter(r, b, yuzHal(a)) : window.karakter(S[h % S.length], b, yuzHal(a), `var(--p-${(h >>> 3) % 6 + 1})`); };
const ad = a => a.name || '';
const kisa = t => t && t.length > 48 ? t.slice(0, 48) + '…' : t;
const sonSatir = a => { const l = a.last || {}, g = (a.story || []).slice(-1)[0]; return l.kind ? PN('ap_son', l.kind, l.file || '') : a.outside && g && g.text ? g.text : P('ap_sonYok'); };
function takildi(a){
  if(!a.stuck) return '';
  let s = PN('ap_tk', a.stuck.code, ad(a), a.stuck);
  if(a.stuck.code !== 'locked' && a.stuck.code !== 'kesildi' && ['kota','ag','donmus'].includes(a.stuck.code)) s += ' ' + (a.waiting ? (a.waiting.backup ? P('ap_bekYedek', a.waiting.backup) : a.waiting.state === 'bekliyor' ? P('ap_bekliyor') : P('ap_bekSende')) : P('ap_bekYok'));
  return s;
}
function uyari(a){
  if(a.stuck) return takildi(a);
  if(sessiz(a)) return P('ap_sessiz', Math.max(1, Math.floor(a.silent / 60)));
  if(a.group === 'done'){ const yok = (a.files || []).find(f => f.there === false); if(yok) return P('ap_yok', yok.file); if(a.wrote_nothing) return P('ap_yazmadi'); }
  return '';
}
/* one Turkish sentence for what the agent is doing, from its real state (K5); the office's hover and label */
function soz(a){
  const g = grup(a), t = kisa(a.title), S = P('of_soz'), l = (a.last || {}).kind || (a.outside && (a.story || []).length);
  if(g === 'stuck') return takildi(a) || PN('ap_tk', 'diger', ad(a));
  if(g === 'working') return l ? S.working(ad(a), t, sonSatir(a)) : S.basladi(ad(a), t);
  return S[g] ? S[g](ad(a), t, '', Math.max(1, Math.floor(a.silent / 60))) : '';
}
/* the short line in the figure's bubble: its last real move, or its state; never a guess */
function kisaSoz(a){
  const g = grup(a), K = P('of_kisa');
  if(g === 'working') return (a.last || {}).kind || (a.outside && (a.story || []).length) ? sonSatir(a) : K.basladi;
  return K[g] || '';
}
/* one number everywhere: Today's own selector once its data is here, the panel's count until then */
const bekleyenSay = () => typeof V !== 'undefined' && V && V.projeler && window.bugunSayi ? window.bugunSayi() : (d ? d.person.waiting : 0);
function masaKart(a){
  const dosya = (a.files || []).slice(0, 3).map(f => `<span class="ap-dosya${f.wrote ? ' yazdi' : ''}">${esc(f.file)}</span>`).join(''), u = uyari(a), g = grup(a);
  return `<button type="button" class="ap-masa g-${g}${a.id === secili ? ' secili' : ''}" data-apsec="${esc(a.id)}" aria-expanded="${a.id === secili}">
    <span class="ap-ust">${yuz(a, 32)}<span class="ap-kim"><b>${esc(ad(a))}</b><span class="soluk">${esc(a.title || P('ap_gorevYok'))}</span></span><span class="cip kucuk durgun ${cipRenk[g] || ''}" data-apdurum="${g}">${esc(PN('ap_g', g))}</span></span>
    <span class="ap-simdi">${esc(sonSatir(a))}</span>
    ${dosya ? `<span class="ap-dosyalar">${dosya}</span>` : ''}
    ${u ? `<span class="ap-takildi" data-aptak="${esc((a.stuck || {}).code || g)}">${esc(u)}</span>` : ''}
    <span class="ap-alt soluk">${a.outside ? esc(P('ap_dis')) : esc(P('ap_sayac', (a.calls || {}).read || 0, (a.calls || {}).wrote || 0, (a.calls || {}).ran || 0))}<span data-apsure="${esc(a.id)}"></span></span></button>`;
}
function benKart(b){
  const parca = [b.approvals ? P('ap_benOnay', b.approvals) : '', b.conflicts ? P('ap_benCak', b.conflicts) : ''].filter(Boolean).join(' · ');
  return `<div class="ap-masa ben${bekleyenSay() ? ' g-needs_you' : ''}" data-apben><span class="ap-ust">${window.avatar ? window.avatar({}, 32) : ''}<span class="ap-kim"><b>${esc(P('ap_ben'))}</b><span class="soluk">${esc(bekleyenSay() ? P('ap_benVar', bekleyenSay()) : b.own_total ? P('ap_benIs', b.own_total) : P('ap_benBos'))}</span></span></span>${parca ? `<span class="ap-simdi">${esc(parca)}</span>` : ''}${yardim(d.agents)}${b.own_total ? `<span class="ap-alt soluk">${esc(P('ap_benIs', b.own_total))}</span>` : ''}</div>`;
}
/* a stuck agent comes to the person's desk (E7-8); the walk itself belongs to the office view's faces, the owner's call */
const yardim = L => L.filter(a => a.group === 'stuck' && a.live).map(a => `<button type="button" class="cip kucuk sari-c" data-apsec="${esc(a.id)}">${esc(P('ap_benYardim', ad(a)))}</button>`).join('');
const arkadasKart = t => `<div class="ap-masa" data-aparkadas><span class="ap-ust">${window.avatar ? window.avatar({}, 32) : ''}<span class="ap-kim"><b>${esc(t.name)}</b><span class="soluk">${esc(P('ap_arkadas'))}</span></span></span></div>`;
function cakismalar(L){
  return L.map(c => `<div class="ap-cakisma" role="alert" data-apcak="${esc(c.id)}"><b>${esc(P('ap_cakBas'))}</b><p>${esc(P(c.restored ? 'ap_cak' : 'ap_cakGeriYok', c.file, P('ap_ajanIs', c.holder.name, kisa(c.holder.title)), P('ap_ajanIs', c.newcomer.name, kisa(c.newcomer.title))))}</p><div class="dugmeler"><button class="dug kucuk" data-apkalsin="holder" data-id="${esc(c.id)}">${esc(P('ap_cakIlk'))}</button>${c.can_swap ? `<button class="dug kucuk ikinci" data-apkalsin="newcomer" data-id="${esc(c.id)}">${esc(P('ap_cakSon'))}</button>` : ''}</div></div>`).join('');
}
const saat = t => t ? new Date(t * 1000).toLocaleTimeString(A.dil === 'tr' ? 'tr-TR' : 'en-GB', {hour:'2-digit', minute:'2-digit', second:'2-digit'}) : '';
function hikaye(a){
  const satir = e => { const f = e.kind === 'locked' ? P('ap_h').locked(e.file, e.text) : e.kind === 'given' || e.kind === 'directed' || e.kind === 'asked' || e.kind === 'logged' ? PN('ap_h', e.kind, e.text || P('ap_gorevYok')) : PN('ap_h', e.kind, e.file || ''); return `<li><span class="soluk mono">${esc(saat(e.at))}</span> ${esc(f)}</li>`; };
  return `<ol class="ap-hikaye" aria-live="polite">${(a.story || []).map(satir).join('')}</ol>`;
}
function dosyaListe(a){
  if(!(a.files || []).length) return `<p class="soluk">${esc(P('ap_dosyaYok'))}</p>`;
  return `<ul class="ap-dliste">${a.files.map(f => `<li><span class="mono">${esc(f.file)}</span> <span class="soluk">${esc(f.claimed ? P('ap_dAlan') : [f.read ? P('ap_dOkudu', f.read) : '', f.wrote ? P('ap_dYazdi', f.wrote) : ''].filter(Boolean).join(' · '))}</span>${f.there === false ? ` <span class="cip kucuk durgun kir-c">${esc(P('ap_yok', ''))}</span>` : ''}</li>`).join('')}</ul>`;
}
function profil(a){
  const p = a.profile || {};
  if(a.outside || !p.write) return `<p class="soluk">${esc(P('ap_pDisNot'))}</p><p class="soluk">${esc(P('ap_pHep'))}</p>`;
  return `<ul class="ap-dliste"><li>${esc(PN('ap_pYaz', p.write))}</li><li>${esc(PN('ap_pDis', p.outside))}</li></ul><p class="soluk">${esc(P('ap_pHep'))}</p>`;
}
function ayrintiCanli(a){
  const onaylar = (a.approvals || []).map(c => `<div class="ap-onay" data-aponay="${esc(c.id)}"><span>${esc(c.title)}</span><span class="dugmeler"><button class="dug kucuk" data-apkarar="onayla" data-id="${esc(c.id)}">${esc(P('ap_izinVer'))}</button><button class="dug kucuk ikinci" data-apkarar="reddet" data-id="${esc(c.id)}">${esc(P('ap_izinVerme'))}</button></span></div>`).join('');
  return `${onaylar}<div class="ap-iki"><section><h4>${esc(P('ap_hikaye'))}</h4>${hikaye(a)}</section><section><h4>${esc(P('ap_dosyalar'))}</h4>${dosyaListe(a)}<h4>${esc(P('ap_profil'))}</h4>${profil(a)}</section></div>`;
}
function yonForm(a){
  if(a.outside) return `<div class="dugmeler"><button class="dug kucuk ikinci" data-apdevral="${esc(a.card)}">${esc(P('ap_devral'))}</button></div>`;
  const not = a.cli === 'claude_code' && a.live ? '' : a.live ? P('ap_yonYeni') : P('ap_yonBitti');
  return `<label class="etiket" for="ap-yon">${esc(P('ap_yon'))}</label><textarea id="ap-yon" rows="2" maxlength="4000" placeholder="${esc(P('ap_yonYer'))}"></textarea><p class="soluk ap-not">${esc(P('ap_yonNot'))} ${esc(not)}</p><div class="dugmeler" style="justify-content:flex-end">${a.live ? `<button class="dug kucuk ikinci" data-apdurdur="${esc(a.id)}">${esc(P('ap_durdur'))}</button>` : ''}<button class="dug kucuk" data-apyon="${esc(a.id)}">${esc(P('ap_yonGit'))}</button></div>`;
}
function dosyaHikaye(L){
  if(!L.length) return '';
  return `<details class="ap-dhik"><summary>${esc(P('ap_dosyaHik'))} · ${L.length}</summary><ul class="ap-dliste">${L.map(f => `<li><span class="mono">${esc(f.file)}</span><span class="soluk"> ${f.by.map(b => esc(P('ap_dKim', b.name, b.read, b.wrote))).join(' · ')}</span></li>`).join('')}</ul></details>`;
}
const yaz = (el, h) => { if(el && el._h !== h){ el._h = h; el.innerHTML = h; } };
function ciz(){
  if(!d) return;
  if(!KOK.firstChild){
    KOK.innerHTML = `<div class="panel" data-apust><div class="ap-bas"><div class="etiket">${esc(P('ap_bas'))}</div><span id="ap-gor" class="ap-esikler" role="radiogroup" aria-label="${esc(P('of_gorunum'))}"></span><div id="ap-sayac" class="ap-sayac" role="status"></div></div><div id="ap-cak"></div><div id="ap-ofis"></div><div id="ap-masalar" class="ap-masalar"></div><div id="ap-bos"></div><div id="ap-ayrinti" class="ap-ayrinti" hidden><div id="ap-acanli"></div><div id="ap-yonyer"></div></div><details id="ap-ek" class="ap-dhik" hidden><summary>${esc(P('ap_ekBas'))}</summary><label class="gizli-baslik" for="ap-ekm">${esc(P('ap_ekBas'))}</label><textarea id="ap-ekm" rows="2" maxlength="20000" placeholder="${esc(P('ap_ekYer'))}"></textarea><label class="ap-not" style="display:flex;gap:var(--b-2);align-items:center"><input type="checkbox" id="ap-ekh"> ${esc(P('ap_ekHerkese'))}</label><p class="soluk ap-not">${esc(P('ap_ekNot'))}</p><div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk ikinci" data-apek>${esc(P('ap_ekGit'))}</button></div></details><div id="ap-dhik"></div><div class="ap-esik"><span class="soluk" title="${esc(P('ap_esikNe'))}">${esc(P('ap_esik'))}</span><span class="ap-esikler" role="radiogroup" aria-label="${esc(P('ap_esik'))}" id="ap-esik"></span></div></div>`;
  }
  const dur = [d.working ? `<span class="cip kucuk durgun an-c">${esc(P('ap_cal', d.working))}</span>` : '', bekleyenSay() ? `<span class="cip kucuk durgun sari-c">${esc(P('ap_sen', bekleyenSay()))}</span>` : '', d.stuck ? `<span class="cip kucuk durgun kir-c">${esc(P('ap_tak', d.stuck))}</span>` : '', d.working ? `<button class="dug kucuk ikinci" data-aphepsi>${esc(P('ap_durdurHepsi'))}</button>` : ''].join('');
  yaz(document.getElementById('ap-sayac') || KOK.querySelector('#ap-sayac'), dur);
  yaz(KOK.querySelector('#ap-cak'), cakismalar(d.conflicts || []));
  yaz(KOK.querySelector('#ap-gor'), [['ofis','of_ofis'],['liste','of_liste']].map(([g, k]) => `<button type="button" role="radio" class="cip kucuk${g===gorunum?' an-c':''}" aria-checked="${g===gorunum}" data-apgor="${g}">${esc(P(k))}</button>`).join(''));
  const ofis = gorunum === 'ofis' && !!window.ofisCiz, ofisK = KOK.querySelector('#ap-ofis'), masalar = KOK.querySelector('#ap-masalar');
  ofisK.hidden = !ofis; masalar.hidden = ofis;
  if(ofis) window.ofisCiz(ofisK, d, {P, yuz, grup, soz, kisaSoz, sonSatir, cipRenk, bekleyen:bekleyenSay()});
  else yaz(masalar, benKart(d.person) + (d.teammates || []).map(arkadasKart).join('') + d.agents.map(masaKart).join(''));
  yaz(KOK.querySelector('#ap-bos'), d.agents.length || ofis ? '' : `<p class="soluk ap-bosyazi">${esc(P('ap_bos'))}</p>`);
  yaz(KOK.querySelector('#ap-esik'), [[30,'30 sn','30 s'],[60,'1 dk','1 min'],[120,'2 dk','2 min'],[300,'5 dk','5 min']].map(([s,t,e]) => `<button type="button" role="radio" class="cip kucuk${s===esikSn?' an-c':''}" aria-checked="${s===esikSn}" data-apesik="${s}">${A.dil==='tr'?t:e}</button>`).join(''));
  KOK.querySelector('#ap-ek').hidden = !d.agents.some(x => x.live);  // the desk's own box stays the first start; it hides while one runs
  const a = d.agents.find(x => x.id === secili), ay = KOK.querySelector('#ap-ayrinti');
  ay.hidden = !a;
  if(a){ yaz(KOK.querySelector('#ap-acanli'), ayrintiCanli(a)); const y = KOK.querySelector('#ap-yonyer'); if(y.dataset.icin !== a.id + a.live){ y.dataset.icin = a.id + a.live; y.innerHTML = yonForm(a); } }
  yaz(KOK.querySelector('#ap-dhik'), dosyaHikaye(d.files || []));
  const m = KOK.querySelector('#ap-mesaj'); if(m) m.textContent = mesaj;
}
function seritCiz(){
  if(!d) return;
  const burada = typeof sekme !== 'undefined' && sekme === 'baglantilar' && typeof altSecili === 'function' && altSecili('baglantilar') === 'masa';
  const canli = d.agents.filter(a => a.live && ['working', 'needs_you', 'stuck'].includes(a.group)), bekleyen = bekleyenSay(), calisan = canli.filter(a => a.group === 'working').length, takili = canli.filter(a => a.group === 'stuck').length;
  SERIT.hidden = burada || (!canli.length && (!bekleyen || (typeof sekme !== 'undefined' && sekme === 'bugun')));  // on Today the list itself says it
  SERIT.dataset.hedef = canli.length ? 'ofis' : 'bugun';
  if(SERIT.hidden) return;
  const son = canli.map(a => (a.last || {}).kind ? `${ad(a)}: ${sonSatir(a)}` : '').filter(Boolean)[0] || '';
  const h = [calisan ? P('ap_serit', calisan, son) : '', takili ? P('ap_seritTak', takili) : '', bekleyen ? P('ap_seritSen', bekleyen) : ''].filter(Boolean).join(' · ');
  yaz(SERIT, `${canli.length ? `<span class="ap-seritYuz" aria-hidden="true">${canli.slice(0, 3).map(a => yuz(a, 20)).join('')}</span>` : '<i class="bos-nokta-i" aria-hidden="true"></i>'}<span>${esc(h)}</span>`);
  SERIT.setAttribute('aria-label', h + '. ' + P(canli.length ? 'ap_seritAc' : 'ap_seritBak'));
}
async function al(){
  clearTimeout(zaman);
  let bekle = 4000;
  if(!document.hidden){
    try{ d = await zarf('/api/v2/agent-panel'); bekle = d.poll_after_ms || 4000; ciz(); seritCiz(); }catch(_){ bekle = 8000; }
  }
  zaman = setTimeout(al, bekle);
}
const tost_ = s => { if(window.tost) tost(s); };
KOK.addEventListener('click', async e => {
  const t = e.target.closest('button'); if(!t) return;
  const x = t.dataset;
  const yap = async (yol, govde, sonra) => { t.disabled = true; try{ const r = await zarf(yol, govde); if(sonra) tost_(typeof sonra === 'function' ? sonra(r) : sonra); t.disabled = false; al(); return true; }catch(err){ tost_(err.message); t.disabled = false; al(); return false; } };
  if(x.apgor){ gorunumYap(x.apgor); ciz(); return; }
  if(x.apsec !== undefined){ secili = secili === x.apsec ? '' : x.apsec; KOK.querySelector('#ap-yonyer').dataset.icin = ''; ciz(); if(secili) KOK.querySelector('#ap-ayrinti').scrollIntoView({block:'nearest'}); return; }
  if(x.apesik){ esikSn = Number(x.apesik); try{ localStorage.setItem('ajan-panel-esik', String(esikSn)); }catch(_){} ciz(); return; }
  if(x.apkalsin) return yap('/api/v2/agent-panel/conflict', {id:x.id, keep:x.apkalsin}, P('ap_cakOk'));
  if(x.apyon !== undefined){ const k = KOK.querySelector('#ap-yon'), s = k ? k.value.trim() : ''; if(!s){ if(k) k.focus(); return; } if(await yap('/api/v2/agent-panel/steer', {session:x.apyon, text:s}, r => P(r.mode === 'message' ? 'ap_yonOk' : 'ap_yonYeniOk')) && k) k.value = ''; return; }
  if(x.apek !== undefined){ const k = KOK.querySelector('#ap-ekm'), s = k.value.trim(); if(!s){ k.focus(); return; } if(await yap('/api/v2/executor/start', {istem:s, etiket:KOK.querySelector('#ap-ekh').checked ? 'public' : 'private'})) k.value = ''; return; }
  if(x.apdurdur) return yap('/api/v2/executor/stop', {oturum:x.apdurdur});
  if(x.apdevral) return yap('/api/v2/card/take-over', {work_id:x.apdevral});
  if(x.apkarar) return yap('/api/v2/approval', x.apkarar === 'onayla' ? {id:x.id, karar:'onayla'} : {id:x.id, karar:'reddet', not:P('ap_redNot')});
  if(x.aphepsi !== undefined){ if(window.hepsiniDurdur) return window.hepsiniDurdur(); if(confirm(P('ap_durdurulsunMu'))) return yap('/api/v2/agent-panel/stop-all', {}); }
});
SERIT.addEventListener('click', () => { if(SERIT.dataset.hedef === 'bugun') return git('bugun'); gorunumYap('ofis'); git('baglantilar', 'masa'); });
/* the desk page redraws itself often; the panel node moves back into its place with the text and the focus it had */
window.ajanPanelHtml = () => '<div id="ap-yer"></div>';
let odak = null, secim = null;  // the page's redraw takes the node out, and the browser drops the focus with it
KOK.addEventListener('focusin', e => { odak = e.target; });
document.addEventListener('mousedown', e => { if(!KOK.contains(e.target)) odak = null; }, true);
const secimAl = e => { if(e.target === odak && e.target.selectionStart != null) secim = e.target.selectionStart; };
KOK.addEventListener('keyup', secimAl); KOK.addEventListener('input', secimAl);
window.ajanPanelKoy = () => {
  const yer = document.getElementById('ap-yer'); if(!yer) return;
  yer.replaceWith(KOK);
  if(odak && KOK.contains(odak) && document.activeElement !== odak){ odak.focus(); if(secim != null && odak.tagName === 'TEXTAREA') odak.setSelectionRange(secim, secim); }
  ciz(); seritCiz();
};
al();
})();
