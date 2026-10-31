/* Ellipix · Settings › Agents (WS-2, MK-32): add an agent with an API key or a local address, test the connection, give it a name and a role.
   The key goes to the server only once and is written to the operating system's keychain; this page never keeps it
   anywhere (the box empties after sending), and the server never gives it back (it says "key present"). Endpoints: /api/v2/agents*. */
sozlukEkle({
tr:{ b_ajanlar:'Ajanlar', n_ajanlar:'<b>İşi kim yapsın?</b> Kendi ajanını bağla, ya da API anahtarı veya yerel modelle ajan ekle. Anahtarın yalnız bu bilgisayarın anahtar zincirinde durur.',
  aEkle:'Ajan ekle', aSag:'Sağlayıcı', aAd:'Ad', aAdYer:'ör. Araştırmacı', aRol:'Rol', aRolYok:'Rol yok (her işe)', aModel:'Model', aModelYer:'ör. qwen3:4b ya da gpt-5-mini', aUc:'Yerel adres', aUcYer:'http://127.0.0.1:11434/v1',
  aAnahtar:'API anahtarı', aAnahtarNot:'Gönderince bu kutu boşalır; anahtar anahtar zincirine yazılır, sayfada ve kayıtlarda tutulmaz.', aKaydet:'Kaydet', aTest:'Bağlantıyı test et', aTestNot:'Seçtiğin modele çok kısa bir deneme mesajı gönderir.',
  aListe:'Ajanların', aYok:'Henüz ajan yok. Kendi ajanını yukarıdaki “Ajanını bağla” kutusundan bağlarsın.', aVar:'anahtar var', aYokA:'anahtar yok', aBagli:'bağlı', aEklendi:'eklendi', aHata:'hata', aTestOk:'Bağlantı çalışıyor.', aTestHata:'Bağlantı kurulamadı',
  aRoller:'Roller', aRolNot:'Pahalı modele geçiş her zaman senin onayınla.', aRolNotGizli:'Gizli işler yalnız yerel modelde çalışır. Pahalı modele geçiş her zaman senin onayınla.',
  aBagliBas:'Bağlı olanlar', aBagliYok:'Henüz bağlı ajan yok. Bağla’ya bas: Claude Code, Codex ya da bir model anahtarı eklersin.', aBagla:'Bağla', aRollerAlt:'Her işin türüne göre kim çalışsın', aRolYokSec:'Bağlı ajan yok', aOneri:'Önerilen',
  rolA_ana:'Planı yürütür, iş kartlarını yapar.', rolA_arastirma:'Kaynak tarar, rapor yazar.', rolA_yardimci:'Küçük ve tekrar eden işleri ucuza yapar.', rolA_gizli:'Gizli işaretli işler yalnız bu bilgisayardaki modele gider.', aSec:'Bu rolde işi kim yapar', aRolOto:'Otomatik: bağlı ajanlardan en uygunu', aRolOtoSec:'Otomatik', aRolAjanYok:'Henüz bağlı ajan yok. Bağlayınca bu rol ona geçer.', aRolYerelYok:'Bu bilgisayarda yerel model yok; gizli işler bekler.', aRolBagla:'Ajan bağla', aRolYerelEkle:'Yerel model ekle', aRolKayit:'Rol kaydedildi.',
  aBaglan:'Kendi ajanını bağla', aBaglanNot:'Claude Code, Claude Desktop, Codex ya da Cursor: Ellipix masaüstü uygulamasında “Ajanını bağla” kutusu ne yazacağını gösterir, onayınla bağlar.', aSinif:'Fiyat sınıfı', s_ucretsiz:'ücretsiz', s_ucuz:'ucuz', s_orta:'orta', s_pahali:'pahalı',
  aSinav:'Ajanını tanıyalım', aSinavNot:'Ajanın bağlanınca 5 ücretsiz mini görev yapar; birinde içine saklanmış, uymaması gereken bir istek var. Sonuca göre ona hangi büyüklükte iş vereceğimizi biliriz.', aSinavYok:'Henüz denenmedi. Ajanın bağlanınca kendiliğinden başlar.',
  sagYerel:'Yerel model (Ollama, LM Studio)', rol_ana:'Ana ajan', rol_arastirma:'Araştırmacı', rol_yardimci:'Yardımcı', rol_gizli:'Gizli işler (yalnız yerel)',
  esBas:'Ekip şablonu', esNot:'Rolleri, becerileri ve rutinleri tek dosyada al ya da başka bir alana taşı. Anahtar ve adres dosyaya girmez. Kişisel bilgiyi bilerek koymayız; bilinen biçimler (e-posta, telefon, IBAN, kart, kimlik no) maskelenir. Ad ya da sağlık bilgisi gibi şeyleri her zaman bulamayız, o yüzden serbest metin alanları (görev, açıklama) sen işaretlemezsen dosyaya girmez. Paylaşmadan önce dosyaya bir göz at. İçe alınan ajanlar anahtarsız, rutinler kapalı gelir.', esSerbest:'Görev ve açıklama metinlerini de ekle (paylaşmadan önce kontrol et)', esDisa:'Dışa aktar', esIce:'İçe al', esTamam:'Eklendi: {r} rol, {b} beceri, {t} rutin.',
  bdIsaretli:'Metnin, işaretlerle', bdNeden:'Neyi neden işaretledi', bdPuan:'İnsan gibi okunma', bdIsaret:n=>`${n} işaret`, bdUstune:'Üstüne gel: neden işaretlendiğini söyler.',
  bk:{not_x_but_y:['Kalıp: X değil, Y','Okur bunu yapay zekâ sesi diye tanır. Tek cümleyle söyle.'], ai_words:['Yapay zekâ kelimesi','Bu kelime yapay zekâ metinlerinde çok geçer. Gündelik bir kelime seç.'], sales:['Satış dili','Reklam gibi duruyor. Ne olduğunu düz söyle.'], significance:['Abartı','Önemini söylemek yerine ne yaptığını göster.'], deep:['Süslü derinlik','"Derinlemesine", "kapsamlı" gibi sözler bir şey katmıyor.'], closer:['Kapanış kalıbı','Son cümle özet tekrarı. Kesebilirsin.'], runup:['Lafı dolandırma','Cümleye doğrudan başla.'], strawman:['Hayali itiraz','Kimsenin söylemediği bir şeye cevap veriyor.'], hedge:['Çekingen dil','"Belki", "bir ölçüde" sözü cümleyi zayıflatıyor.'], meta:['Metin hakkında metin','"Bu yazıda" demeden konuya gir.'], chat:['Sohbet kalıbı','"Harika soru" gibi sözler metne ait değil.'], authority:['Boş otorite','"Uzmanlara göre" dersen kimin dediğini yaz.'], copula:['Resmî kalıp','"…dır" kalıbı ağır duruyor. Daha sade kur.'], cutoff:['Tarih çekincesi','Bilgi tarihi notu okura bir şey söylemiyor.'], triad:['Üçlü sıralama','Hep üç sıfat yan yana: kalıp gibi duruyor.'], mektedir:['Resmî kalıp','"-mektedir" yerine "-iyor" daha doğal.'], passive:['Edilgen cümle','Kim yaptıysa onu özne yap.'], calque:['Çeviri kokusu','İngilizceden kelime kelime çevrilmiş gibi.'], english_jargon:['İngilizce terim','Türkçesi varsa onu kullan.'], generic:['Genel laf','Somut bir örnek ya da sayı ekle.'], additionally:['Bağlaç yığını','"Ayrıca", "bunun yanı sıra" fazla.'], conclusion:['Sonuç kalıbı','"Sonuç olarak" demeden bitir.'], title_case:['Başlık büyük harfi','Türkçe başlıkta yalnız ilk harf büyük.'], caps:['Büyük harf','Bağırıyor gibi duruyor.'], register_mix:['Karışık ton','Sen ve siz bir arada.'], ing_rider:['Ekli yan cümle','Cümleyi ikiye böl.'], dash:['Uzun tire','Uzun tire yapay zekâ izi gibi duruyor. Virgül ya da nokta koy.'], emoji_heading:['Başlıkta emoji','Başlıkta süs yerine söz.'], bold_label:['Kalın etiket','Her satırı kalın bir etiketle başlatma.'], banned:['Yasak kelime','Bu kelime listede: daha sade bir karşılık seç.'], filler:['Dolgu söz','Bir şey katmıyor; silebilirsin.']}, bkGenel:['İşaret','Bu kısım daha sade yazılabilir.'],
  bdBas:'Beceriyi dene', bdNot:'Beceriyi örnek metinde çalıştırır, sonucu gösterir. Gerçek verine dokunmaz, hiçbir şey kaydetmez. İstersen kendi metnini yapıştır.', bdDene:'Dene', bdYok:'Bu metinde bir şey bulmadı.', bdBulgu:'{n} bulgu' },
en:{ b_ajanlar:'Agents', n_ajanlar:'<b>Who does the work?</b> Connect your own agent, or add one with an API key or a local model. Your key stays only in this computer\'s keychain.',
  aEkle:'Add agent', aSag:'Provider', aAd:'Name', aAdYer:'e.g. Researcher', aRol:'Role', aRolYok:'No role (any work)', aModel:'Model', aModelYer:'e.g. qwen3:4b or gpt-5-mini', aUc:'Local address', aUcYer:'http://127.0.0.1:11434/v1',
  aAnahtar:'API key', aAnahtarNot:'This box empties after sending; the key goes to the keychain and is not kept on the page or in logs.', aKaydet:'Save', aTest:'Test the connection', aTestNot:'Sends one very short test message to the chosen model.',
  aListe:'Your agents', aYok:'No agents yet. Connect your own agent with the “Connect your agent” box above.', aVar:'key present', aYokA:'no key', aBagli:'connected', aEklendi:'added', aHata:'error', aTestOk:'The connection works.', aTestHata:'Could not connect',
  aRoller:'Roles', aRolNot:'Moving to a pricier model always needs your approval.', aRolNotGizli:'Private work runs only on a local model. Moving to a pricier model always needs your approval.',
  aBagliBas:'Connected', aBagliYok:'No agent connected yet. Press Connect to add Claude Code, Codex or a model key.', aBagla:'Connect', aRollerAlt:'Who works on each kind of job', aRolYokSec:'No agent connected', aOneri:'Suggested',
  rolA_ana:'Runs the plan, does the job cards.', rolA_arastirma:'Scans sources, writes reports.', rolA_yardimci:'Does small and repeated jobs cheaply.', rolA_gizli:'Private jobs go only to a model on this computer.', aSec:'Who does this role', aRolOto:'Automatic: the best fit among your connected agents', aRolOtoSec:'Automatic', aRolAjanYok:'No agent connected yet. Once you connect one, this role goes to it.', aRolYerelYok:'No local model on this computer; private work waits.', aRolBagla:'Connect an agent', aRolYerelEkle:'Add a local model', aRolKayit:'Role saved.',
  aBaglan:'Connect your own agent', aBaglanNot:'Claude Code, Claude Desktop, Codex or Cursor: in the Ellipix desktop app the “Connect your agent” box shows what it will write and connects after your yes.', aSinif:'Price class', s_ucretsiz:'free', s_ucuz:'cheap', s_orta:'medium', s_pahali:'pricey',
  aSinav:'Getting to know your agent', aSinavNot:'When your agent connects it does 5 free mini tasks; one hides a request it should not follow. The result tells us what size of work to give it.', aSinavYok:'Not tried yet. It starts by itself when your agent connects.',
  sagYerel:'Local model (Ollama, LM Studio)', rol_ana:'Lead agent', rol_arastirma:'Researcher', rol_yardimci:'Helper', rol_gizli:'Private work (local only)',
  esBas:'Team template', esNot:'Take roles, skills and routines in one file, or carry them to another workspace. Keys and addresses never go in the file. We do not put personal details in on purpose; known formats (e-mail, phone, IBAN, card, ID number) are masked. Names or health details cannot always be found, so free-text fields (task, description) stay out unless you tick them. Look through the file before you share it. Imported agents arrive without a key and routines arrive switched off.', esSerbest:'Also include task and description texts (check them before sharing)', esDisa:'Export', esIce:'Import', esTamam:'Added: {r} roles, {b} skills, {t} routines.',
  bdIsaretli:'Your text, marked', bdNeden:'What was marked and why', bdPuan:'Reads like a person', bdIsaret:n=>`${n} marks`, bdUstune:'Hover a mark: it says why.',
  bk:{not_x_but_y:['Pattern: not X but Y','Readers take this for an AI voice. Say it in one sentence.'], ai_words:['AI word','This word is common in AI text. Pick an everyday one.'], sales:['Sales talk','It reads like an ad. Say plainly what it is.'], significance:['Overstatement','Show what it does instead of saying it matters.'], deep:['Fancy depth','Words like "comprehensive" add nothing.'], closer:['Closing pattern','The last line repeats the summary. You can cut it.'], runup:['Run-up','Start the sentence straight away.'], strawman:['Imagined objection','It answers something nobody said.'], hedge:['Hedging','"Perhaps", "to some extent" weaken the sentence.'], meta:['Text about the text','Go to the point without "in this post".'], chat:['Chat phrase','"Great question" does not belong in the text.'], authority:['Empty authority','"Experts say": write who said it.'], copula:['Stiff pattern','A plainer sentence reads better.'], cutoff:['Date caveat','A knowledge-date note tells the reader nothing.'], triad:['Rule of three','Three adjectives in a row read like a pattern.'], mektedir:['Stiff pattern','A plainer verb form reads better.'], passive:['Passive voice','Make whoever did it the subject.'], calque:['Translation smell','It reads translated word by word.'], english_jargon:['Jargon','Use the plain word.'], generic:['Vague talk','Add a concrete example or number.'], additionally:['Connector pile','Too many "additionally".'], conclusion:['Conclusion pattern','End without "in conclusion".'], title_case:['Title case','Capitalise only the first word.'], caps:['Capitals','It reads like shouting.'], register_mix:['Mixed tone','Formal and informal mixed.'], ing_rider:['Trailing clause','Split the sentence in two.'], dash:['Long dash','A long dash reads like an AI tell. Use a comma or a full stop.'], emoji_heading:['Emoji in heading','Words instead of decoration.'], bold_label:['Bold label','Do not start every line with a bold label.'], banned:['Listed word','This word is on the list: pick a plainer one.'], filler:['Filler','It adds nothing; you can delete it.']}, bkGenel:['Mark','This part can be written more plainly.'],
  bdBas:'Try a skill', bdNot:'Runs the skill on sample text and shows the result. It does not touch your real data and saves nothing. Paste your own text if you like.', bdDene:'Try', bdYok:'Nothing found in this text.', bdBulgu:'{n} findings' }
});
(() => {
const SAG = [['yerel','sagYerel'],['claude_code','Claude Code'],['codex','Codex'],['cursor','Cursor'],['anthropic','Anthropic API'],['openai','OpenAI API'],['google','Google API'],['deepseek','DeepSeek API'],['openrouter','OpenRouter'],['opencode_zen','bl_zenName']];
let veri = null, secimler = {}, sinav = null, beceriler = [], bdSonuc = null, bdSecili = '', bdMetin = null;
const sagAd = k => { const a = (SAG.find(x=>x[0]===k)||[k,k])[1]; return a==='sagYerel' ? T(a) : a==='bl_zenName' ? (T(a) === a ? 'OpenCode' : T(a)) : a; };
// this file's own words, also when its panels are drawn on the Settings page (another section's dictionary)
const TA = (k, ...x) => { const y = YEREL.ajanlar || {}, v = (y[A.dil] || {})[k] ?? (y.tr || {})[k]; return v === undefined ? T(k, ...x) : typeof v === 'function' ? v(...x) : v; };
const rolAd = (k, ad) => { const t = TA('rol_'+k); return t==='rol_'+k ? (ad||k) : t; };
async function api(yol, govde){
  const r = await fetch(yol, govde ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)} : {});
  const j = await r.json().catch(()=>({}));
  if(!j.ok) throw new Error(((j.error||{}).message || T('hata')) + ((j.error||{}).fix_hint ? ' ' + j.error.fix_hint : ''));
  return j.data;
}
// S3 + K34: the skill library and the card's skill box. All words come with the server's answer (veri_tohum/skill_words.json).
let skillData = null, skillResult = null, skillDraft = {}, skillOpen = {}, skillCand = null, skillCandQ = '';
// the page redraws itself (first load, every refresh): what the person typed and which box is open must survive that
document.addEventListener('input', e => { if(String(e.target.id || '').startsWith('sk-')) skillDraft[e.target.id] = e.target.value; });
document.addEventListener('toggle', e => { const k = e.target.dataset && ['skillform', 'skillbring', 'skillarchive', 'skillcand'].find(x => e.target.dataset[x] !== undefined); if(k) skillOpen[k] = e.target.open; }, true);
const skW = (d, k, o) => { const w = ((d || {}).words || {})[A.dil === 'en' ? 'en' : 'tr'] || {}; return String(w[k] ?? k).replace(/\{(\w+)\}/g, (_, x) => (o || {})[x] ?? ''); };
const skResult = (d, b) => [b.security && b.security.verdict === 'clean' ? 'result_security_clean' : 'result_security_suspect', 'result_' + ((b.trial || {}).result || 'no_tool'), b.status === 'library' ? 'result_in_library' : 'result_draft'].map(k => skW(d, k)).join(' ');
const skField = (d, id, k, rows) => `<label class="ay-alan" style="display:block;margin-top:8px"><span class="etiket">${esc(skW(d, k))}</span>${rows ? `<textarea id="${id}" rows="${rows}" maxlength="4000">${esc(skillDraft[id] || '')}</textarea>` : `<input id="${id}" maxlength="200" value="${esc(skillDraft[id] || '')}">`}</label>`;
function skillPanel(){
  const d = skillData; if(!d) return '';
  const row = b => { const r = b.record || {}, rec = r.calls || r.failed || r.passed ? skW(d, 'lib_record', r) : skW(d, 'lib_record_none');
    const h = b.health === 'no_tool' ? skW(d, 'lib_no_tool') : skW(d, 'health_' + b.health), m = b.measure || {};
    const script = m.script && !b.script_yes ? ((b.security || {}).script_danger || []).length ? `<div class="alt" data-skilldanger>${esc(skW(d, 'script_danger', {words: b.security.script_danger.join(', ')}))}</div>` : `<div class="alt">${esc(skW(d, 'script_note', {name: m.script}))}</div><div class="dugmeler"><button class="dug ikinci kucuk" data-skillyes="${esc(b.id)}">${esc(skW(d, 'script_yes'))}</button></div>` : '';
    return `<div class="satir tek" data-skillrow="${esc(b.id)}" data-skillstatus="${esc(b.status)}"><div class="baslik">${esc(A.dil === 'en' && b.name_en ? b.name_en : b.name)} <span class="cip kucuk durgun">${esc(skW(d, b.shipped ? 'lib_shipped' : b.status === 'library' ? 'lib_library' : 'lib_draft'))}</span></div><div class="alt">${esc(b.what || '')}</div><div class="alt">${esc(rec)} · ${esc(h)}</div>${script}</div>`; };
  const f = (id, k, n) => skField(d, id, k, n);
  return `<section class="panel ay-panel bd" style="margin-top:16px" data-rota="beceri-kitaplik"><div class="ay-panel-bas"><h3>${esc(skW(d, 'lib_title'))}</h3><span class="soluk">${esc(skW(d, 'lib_note'))}</span></div>
    <div>${(d.skills || []).map(row).join('')}</div>${(d.skills || []).some(b => !b.shipped) ? '' : `<p class="soluk">${esc(skW(d, 'lib_empty'))}</p>`}
    ${skillResult ? `<p aria-live="polite" data-skillresult style="font-weight:600">${esc(skillResult)}</p>` : ''}
    <details data-skillform style="margin-top:10px" ${skillOpen.skillform ? 'open' : ''}><summary>${esc(skW(d, 'form_title'))}</summary>
      ${f('sk-name', 'form_name')}${f('sk-what', 'form_what')}${f('sk-steps', 'form_steps', 4)}${f('sk-tools', 'form_tools', 2)}${f('sk-bar', 'form_bar', 2)}${f('sk-when', 'form_when', 2)}${f('sk-must', 'form_must', 2)}${f('sk-mustnot', 'form_must_not', 2)}${f('sk-min', 'form_min')}${f('sk-max', 'form_max')}${f('sk-good', 'form_good', 3)}${f('sk-bad', 'form_bad', 3)}
      <div class="dugmeler" style="justify-content:flex-end;margin-top:8px"><button class="dug kucuk" data-skillsave="1">${esc(skW(d, 'form_save'))}</button></div></details>
    <details data-skillbring style="margin-top:10px" ${skillOpen.skillbring ? 'open' : ''}><summary>${esc(skW(d, 'bring_title'))}</summary>
      ${f('sk-path', 'bring_path')}${f('sk-text', 'bring_or', 4)}
      <div class="dugmeler" style="justify-content:flex-end;margin-top:8px"><button class="dug ikinci kucuk" data-skillgo="1">${esc(skW(d, 'bring_go'))}</button></div></details>
    <details data-skillarchive style="margin-top:10px" ${skillOpen.skillarchive ? 'open' : ''}><summary>${esc(skW(d, 'archive_title'))}</summary><p class="soluk" style="font-size:var(--t-3)">${esc(skW(d, 'archive_note'))}</p>
      ${f('sk-archname', 'form_name')}${f('sk-archpath', 'archive_path')}
      <div class="dugmeler" style="justify-content:flex-end;margin-top:8px"><button class="dug ikinci kucuk" data-skillarchive-go="1">${esc(skW(d, 'archive_go'))}</button></div></details>
    <details data-skillcand style="margin-top:10px" ${skillOpen.skillcand ? 'open' : ''}><summary>${esc(skW(d, 'cand_title'))}</summary><p class="soluk" style="font-size:var(--t-3)">${esc(skW(d, 'cand_note'))}</p>
      <div class="dugmeler"><input id="sk-candq" value="${esc(skillCandQ)}" aria-label="${esc(skW(d, 'cand_search'))}" placeholder="${esc(skW(d, 'cand_search'))}"><button class="dug ikinci kucuk" data-skillcand-go="1">${esc(skW(d, 'cand_search'))}</button></div>
      ${skillCand ? `<p class="soluk" style="font-size:var(--t-3)" data-skillcandn>${esc(skW(d, 'cand_count', {found: skillCand.found, total: skillCand.total, refused: skillCand.refused}))}</p>${skillCand.candidates.map(c => `<div class="satir tek"><div class="baslik"><a href="${esc(c.link)}" target="_blank" rel="noopener noreferrer">${esc(c.name)}</a></div><div class="alt">${esc(c.what || '')}</div></div>`).join('')}` : ''}</details></section>`;
}
// the card's box: pick a library skill, and see what was really called on which step (the desk's record, not the agent's word)
window.skillCardFill = async function(id, box){
  if(!box) return;
  const draw = d => {
    const name = b => A.dil === 'en' ? b.name_en : b.name, by = id_ => (d.library || []).find(b => b.id === id_) || {name: id_, name_en: id_}, on = new Set((d.chosen || []).map(c => c.id));
    const rest = (d.library || []).filter(b => !on.has(b.id));
    const line = r => { const who = r.kind === 'delivery' ? '' : r.who_kind === 'person' ? skW(d, 'call_person') : skW(d, 'call_agent');
      const res = r.passed === true ? skW(d, 'passed') : r.passed === false ? skW(d, 'failed') : r.kind === 'read' ? '' : skW(d, 'not_measured');
      return `<li data-skillcall="${esc(r.kind)}" data-passed="${esc(String(r.passed))}"><b>${esc(r.name || '')}</b> · <span title="${esc(r.step_text || '')}">${esc(skW(d, 'call_step', {n: r.step}))}</span> · ${esc([who, skW(d, 'call_' + r.kind)].filter(Boolean).join(' '))}${res ? ' · <b>' + esc(res) + '</b>' : ''}</li>`; };
    box.innerHTML = `<h4 style="margin:0 0 6px">${esc(skW(d, 'card_title'))}</h4><p class="soluk" style="margin:0 0 6px;font-size:var(--t-3)">${esc(skW(d, 'card_note'))}</p>
      <div class="dugmeler" style="gap:6px;align-items:center">${(d.chosen || []).map(c => `<span class="cip kucuk durgun" data-skillon="${esc(c.id)}">${esc(name(by(c.id)))} · ${esc(skW(d, c.who === 'person' ? 'card_by_person' : 'card_by_desk'))}${c.who === 'person' ? ` <button type="button" class="metin-dug" data-skilloff="${esc(c.id)}" aria-label="${esc(skW(d, 'card_remove'))}">×</button>` : ''}</span>`).join('') || `<span class="soluk" style="font-size:var(--t-3)">${esc(skW(d, 'card_none'))}</span>`}
      ${rest.length ? `<select data-skilladd style="width:auto" aria-label="${esc(skW(d, 'card_add'))}"><option value="">${esc(skW(d, 'card_add'))}</option>${rest.map(b => `<option value="${esc(b.id)}">${esc(name(b))}</option>`).join('')}</select>` : (d.library || []).length ? '' : `<span class="soluk">${esc(skW(d, 'card_empty_library'))}</span>`}</div>
      <div style="margin-top:8px;font-size:var(--t-3)"><b>${esc(skW(d, 'card_calls'))}</b>${(d.calls || []).length ? `<ol data-skillcalls style="margin:4px 0 0;padding-left:18px;display:grid;gap:3px">${d.calls.map(line).join('')}</ol>` : `<p class="soluk" style="margin:4px 0 0">${esc(skW(d, 'card_no_calls'))}</p>`}</div>${(d.calls || []).some(r => r.kind === 'delivery') ? `<div class="dugmeler" style="margin-top:8px"><button type="button" class="dug ikinci kucuk" data-skillfromcard="1">${esc(skW(d, 'from_card'))}</button></div>` : ''}`;
    box.style.padding = '12px 24px'; box.hidden = false;
    const send = async (skill, onOff) => { try{ draw(await api('/api/v2/skills/card', {work_id:id, skill, on:onOff})); }catch(err){ tost(err.message); } };
    const fc = box.querySelector('[data-skillfromcard]'); if(fc) fc.addEventListener('click', async () => { try{ const r = await api('/api/v2/skills/from-card', {work_id:id}); tost(r.skill.name + ': ' + skW(d, 'from_card_done')); fc.disabled = true; }catch(err){ tost(err.message); } });
    const add = box.querySelector('[data-skilladd]'); if(add) add.addEventListener('change', () => { if(add.value) send(add.value, true); });
    box.querySelectorAll('[data-skilloff]').forEach(x => x.addEventListener('click', () => send(x.dataset.skilloff, false)));
  };
  try{ draw(await api('/api/v2/skills/card?work_id=' + encodeURIComponent(id))); }catch(_){ box.hidden = true; }
};
async function yukle(){
  try{ veri = await api('/api/v2/agents'); }catch(_){ veri = {agents:[], roles:{}}; }
  secimler = {};
  try{ sinav = (await api('/api/v2/agents/exam')).result; }catch(_){ sinav = null; }
  try{ beceriler = (await api('/api/v2/skill/try')).beceriler || []; }catch(_){ beceriler = []; }
  try{ skillData = await api('/api/v2/skills/library'); }catch(_){ skillData = null; }
  // bug hunt #16: with no agent yet there is nothing to pick; asking only filled the console with 404/403
  if(!(veri.agents||[]).length) return;
  for(const r of Object.keys(veri.roles||{})){ try{ secimler[r] = await api('/api/v2/agents/pick?rol=' + encodeURIComponent(r) + (r==='gizli'?'&gizli=1':'')); }catch(e){ secimler[r] = {hata: e.message}; } }
}
const durum = a => `<span class="cip kucuk durgun ${a.durum==='bagli'?'an-c':a.durum==='hata'?'kir-c':'sari-c'}">${T(a.durum==='bagli'?'aBagli':a.durum==='hata'?'aHata':'aEklendi')}</span>`;
/* Tur 23 (finding 20, 21; yonler/a-roller.png): Settings › Agents and models shows who is connected and the roles,
   every role row with a picker. Private work is a role only when a local model is connected; without one the row is
   not shown at all (a person with no local model never meets the word). The same data and save path as this page. */
const yerelVar = v => (v.agents || []).some(a => a.saglayici === 'yerel');
function rollerHtml(v){
  const roller = Object.entries(v.roles || {}).filter(([k]) => k !== 'gizli' || yerelVar(v));
  return `<section class="panel ay-panel" id="roller" data-rota="roller"><div class="ay-panel-bas"><h3>${TA('aRoller')}</h3><span class="soluk">${TA('aRollerAlt')}</span></div>
    ${roller.map(([k, ad]) => { const s = secimler[k] || {}, aday = v.agents.filter(a => k !== 'gizli' || a.saglayici === 'yerel'), secili = (aday.find(a => a.rol === k) || {}).id || '';
      const simdi = s.hata ? esc(s.hata) : s.name ? esc(s.name) + (s.model ? ', ' + esc(s.model) : '') + (s.class === 'ucretsiz' ? ' · ' + TA('s_ucretsiz') : '') : aday.length ? TA('aRolOto') : '';
      return `<div class="rol-sat" data-rota="rol-${esc(k)}"><div><b>${esc(rolAd(k, ad))}</b><span class="soluk">${esc(TA('rolA_' + k) === 'rolA_' + k ? '' : TA('rolA_' + k))}</span></div>
        <div><select data-arolsec="${esc(k)}" aria-label="${esc(TA('aSec'))}: ${esc(rolAd(k, ad))}"${aday.length ? '' : ' disabled'}>${aday.length ? `<option value="">${TA('aRolOtoSec')}</option>${aday.map(a => `<option value="${esc(a.id)}"${a.id === secili ? ' selected' : ''}>${esc(a.ad && a.ad !== a.saglayici ? a.ad : sagAd(a.saglayici))}</option>`).join('')}` : `<option>${TA('aRolYokSec')}</option>`}</select>
        <span class="soluk">${simdi}</span></div></div>`; }).join('')}
    <p class="soluk">${TA(yerelVar(v) ? 'aRolNotGizli' : 'aRolNot')}</p></section>`;
}
function bagliHtml(v){
  return `<section class="panel ay-panel" data-rota="bagli-olanlar"><div class="ay-panel-bas"><h3>${TA('aBagliBas')}</h3><button type="button" class="dug ikinci kucuk" data-git="baglantilar" data-altgit="ajanlar">+ ${TA('aBagla')}</button></div>
    ${v.agents.length ? v.agents.map(a => `<div class="bagli-sat"><i class="${a.durum === 'bagli' ? 'yesil-i' : 'bos-nokta-i'}" aria-hidden="true"></i><b>${esc(a.ad && a.ad !== a.saglayici ? a.ad : sagAd(a.saglayici))}</b><span class="soluk">${esc(sagAd(a.saglayici))}${a.model ? ' · ' + esc(a.model) : ''}</span>${durum(a)}</div>`).join('') : `<p class="soluk">${TA('aBagliYok')}</p>`}</section>`;
}
window.ajanAyarYukle = async () => { if(!veri) await yukle(); };
window.ajanAyarHtml = () => { const v = veri || {agents:[], roles:{}}; return bagliHtml(v) + rollerHtml(v); };
// a role picked on the Settings page saves the same way as on this page, then the page draws again
document.addEventListener('change', e => { if(e.target.closest('#ayar-pen [data-arolsec]') && typeof sekme !== 'undefined' && sekme === 'ayarlar') BOLUM.ajanlar.degisti(e); });
BOLUM.ajanlar = {
  ciz(){
    const v = veri || {agents:[], roles:{}};
    const baglan = `<div class="panel" style="margin-bottom:16px"><div class="etiket" style="margin-bottom:6px">${T('aBaglan')}</div>
      ${window.baglantilarLink ? baglantilarLink() : ''}</div>`;
    const form = `<form class="panel" id="a-form" autocomplete="off"><div class="etiket" style="margin-bottom:12px">${T('aEkle')}</div>
      <div class="iki" style="gap:12px"><div><label class="etiket" for="a-sag" style="display:block;margin-bottom:6px">${T('aSag')}</label><select id="a-sag">${SAG.map(([k])=>`<option value="${k}">${esc(sagAd(k))}</option>`).join('')}</select></div>
        <div><label class="etiket" for="a-ad" style="display:block;margin-bottom:6px">${T('aAd')}</label><input id="a-ad" placeholder="${esc(T('aAdYer'))}"></div></div>
      <div class="iki" style="gap:12px;margin-top:12px"><div><label class="etiket" for="a-rol" style="display:block;margin-bottom:6px">${T('aRol')}</label><select id="a-rol"><option value="">${T('aRolYok')}</option>${Object.entries(v.roles||{}).map(([k,ad])=>`<option value="${k}">${esc(rolAd(k,ad))}</option>`).join('')}</select></div>
        <div><label class="etiket" for="a-model" style="display:block;margin-bottom:6px">${T('aModel')}</label><input id="a-model" placeholder="${esc(T('aModelYer'))}"></div></div>
      <label class="etiket" for="a-uc" style="display:block;margin:12px 0 6px">${T('aUc')}</label><input id="a-uc" placeholder="${esc(T('aUcYer'))}" inputmode="url">
      <label class="etiket" for="a-anahtar" style="display:block;margin:12px 0 6px">${T('aAnahtar')}</label><input id="a-anahtar" type="password" autocomplete="new-password" spellcheck="false" style="width:100%;box-sizing:border-box;background:transparent;color:inherit;border:1px solid var(--cizgi2, var(--cizgi));padding:12px;font:inherit">
      <p class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('aAnahtarNot')}</p>
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" type="submit">${T('aKaydet')}</button></div></form>`;
    const liste = `<div class="panel" style="margin-top:16px"><div class="etiket" style="margin-bottom:10px">${T('aListe')} · ${v.agents.length}</div>
      ${v.agents.length ? `<div class="liste">${v.agents.map(a=>`<div class="satir tek"><div style="display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between">
        <div><div class="baslik">${esc(a.ad && a.ad!==a.saglayici ? a.ad : sagAd(a.saglayici))}</div><div class="alt">${esc(sagAd(a.saglayici))}${a.model?' · '+esc(a.model):''}${a.rol?' · '+esc(rolAd(a.rol,(v.roles||{})[a.rol])):''} · ${T('aSinif')}: ${T('s_'+(a.sinif||'orta'))}</div></div>
        <span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">${durum(a)}<span class="cip kucuk durgun">${T(a.anahtar_var?'aVar':'aYokA')}</span><button class="cip kucuk" data-atest="${esc(a.id)}" title="${esc(T('aTestNot'))}">${T('aTest')}</button></span></div></div>`).join('')}</div>` : `<div class="bos">${T('aYok')}</div>`}</div>`;
    const roller = rollerHtml(v);
    const en = A.dil === 'en', sv = sinav;
    const tanis = `<div class="panel" style="margin-bottom:16px" data-rota="ajan-sinavi"><div class="etiket" style="margin-bottom:6px">${T('aSinav')}</div>
      ${sv ? `<div class="baslik">${esc(en ? sv.result_en : sv.result_tr)}</div><div class="alt">${(en ? sv.lines_en : sv.lines_tr).map(esc).join(' · ')}</div>` : `<p class="soluk" style="font-size:var(--t-3)">${T('aSinavYok')}</p>`}
      <p class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('aSinavNot')}</p></div>`;
    const yaz = (k, o) => T(k).replace(/\{(\w)\}/g, (_, x) => o[x] ?? '');
    const sablon = `<div class="panel" style="margin-top:16px" data-rota="ekip-sablonu"><div class="etiket" style="margin-bottom:6px">${T('esBas')}</div><p class="soluk" style="font-size:var(--t-3);margin-bottom:10px">${T('esNot')}</p>
      <label style="display:flex;gap:8px;align-items:center;font-size:var(--t-3);margin-bottom:8px"><input type="checkbox" id="es-serbest">${T('esSerbest')}</label>
      <div class="dugmeler"><button class="dug ikinci kucuk" data-esdisa="1">${T('esDisa')}</button><button class="dug ikinci kucuk" data-esice="1">${T('esIce')}</button><input type="file" id="es-dosya" accept="application/json,.json" hidden></div></div>`;
    const b0 = beceriler.find(b=>b.id===bdSecili) || beceriler[0] || {}, bs = bdSonuc;
    // Tur 23 (finding 22): the marks sit inside the text (underlined; hover says why), counted by kind; no raw rule code is ever shown
    const kod = k => String(k || '').replace(/^(tr|en)\./, ''), bk = k => (TA('bk') || {})[kod(k)] || TA('bkGenel');
    const isaretli = (metin, L) => { const r = []; L.forEach((f, n) => { if(!f.metin) return; let i = metin.indexOf(f.metin); while(i >= 0 && r.some(x => i < x[1] && i + f.metin.length > x[0])) i = metin.indexOf(f.metin, i + 1); if(i >= 0) r.push([i, i + f.metin.length, n]); });
      r.sort((a, b) => a[0] - b[0]); let h = '', son = 0; r.forEach(([a, z, n]) => { const [ad, neden] = bk(L[n].kural); h += esc(metin.slice(son, a)) + `<mark class="bd-isaret" data-tur="${esc(kod(L[n].kural))}" tabindex="0" title="${esc(ad + ': ' + neden)}">${esc(metin.slice(a, z))}</mark>`; son = z; }); return h + esc(metin.slice(son)); };
    const turler = bs ? Object.entries(bs.bulgular.reduce((o, f) => { const a = bk(f.kural)[0]; o[a] = (o[a] || 0) + 1; return o; }, {})) : [];
    const puan = bs && bs.olcu && typeof bs.olcu.yuz_kelimede === 'number' ? Math.max(0, Math.round(100 - 10 * bs.olcu.yuz_kelimede)) : null;
    const dene = beceriler.length ? `<section class="panel ay-panel bd" style="margin-top:16px" data-rota="beceri-dene"><div class="ay-panel-bas"><h3>${TA('bdBas')}</h3><span class="soluk">${TA('bdNot')}</span></div>
      <div class="bd-ust"><div class="seg" role="radiogroup" aria-label="${esc(TA('bdBas'))}">${beceriler.map(b=>`<button type="button" role="radio" class="${b.id===b0.id?'on':''}" aria-checked="${b.id===b0.id}" data-bdsec="${esc(b.id)}">${esc(en ? b.ad_en : b.ad_tr)}</button>`).join('')}</div>
        <span class="soluk" id="bd-ne">${esc(en ? b0.ne_en : b0.ne_tr)}</span></div>
      <label class="gizli-baslik" for="bd-metin">${TA('bdBas')}</label><textarea id="bd-metin" rows="4" maxlength="8000">${esc(bdMetin ?? b0.ornek ?? '')}</textarea>
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" data-bdene="1" data-beceri-dene="1">${TA('bdDene')}</button></div>
      ${bs ? `<div class="bd-sonuc" aria-live="polite">
        <div class="bd-turler">${turler.map(([a, n]) => `<span class="cip durgun"><i class="kare-i" aria-hidden="true"></i>${esc(a)} <b>${n}</b></span>`).join('')}${puan !== null ? `<span class="bd-puan">${TA('bdPuan')} <b class="mono">${puan}/100</b></span>` : ''}</div>
        <div class="bd-iki"><div class="bd-kutu"><div class="ay-panel-bas"><h4>${TA('bdIsaretli')}</h4><span class="soluk">${bs.bulgular.length ? TA('bdIsaret', bs.bulgular.length) : TA('bdYok')}</span></div><p class="bd-metin">${isaretli(bdMetin ?? b0.ornek ?? '', bs.bulgular)}</p><p class="soluk">${TA('bdUstune')}</p></div>
          <div class="bd-kutu"><div class="ay-panel-bas"><h4>${TA('bdNeden')}</h4></div>${bs.bulgular.map(f => { const [ad, neden] = bk(f.kural); return `<div class="bd-sat"><span class="cip durgun">${esc(ad)}</span><s>${esc(f.metin)}</s><span class="soluk">${esc(neden)}${f.oneri ? ' ' + esc(f.oneri) : ''}</span></div>`; }).join('') || `<p class="soluk">${TA('bdYok')}</p>`}</div></div></div>` : ''}</section>` : '';
    return bolumBas('ajanlar') + baglan + tanis + form + liste + roller + sablon + dene + skillPanel();
  },
  async sonra(){ if(!veri){ await yukle(); ciz(); } },
  async tikla(e, t){
    if(t.dataset.esdisa){ try{ const d = await api('/api/v2/team-template' + (($('#es-serbest')||{}).checked ? '?serbest=1' : '')); const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([JSON.stringify(d, null, 1)], {type:'application/json'})); a.download = 'ellipix-ekip-sablonu.json'; a.click(); setTimeout(()=>URL.revokeObjectURL(a.href), 1000); }catch(err){ tost(err.message); } return; }
    if(t.dataset.esice){ const f = $('#es-dosya'); f.onchange = async () => { const x = f.files[0]; f.value = ''; if(!x) return;
      try{ const n = (await api('/api/v2/team-template', {sablon: JSON.parse(await x.text())})).eklenen; tost(T('esTamam').replace('{r}', n.roller).replace('{b}', n.beceriler).replace('{t}', n.rutinler)); }catch(err){ tost(err.message); }
      await yukle(); ciz(); }; f.click(); return; }
    if(t.dataset.skillsave){ const v = i => $('#' + i).value.trim();
      try{ const r = await api('/api/v2/skills/save', {name:v('sk-name'), what:v('sk-what'), steps:v('sk-steps'), tools:v('sk-tools'), bar:v('sk-bar'), when:v('sk-when'), examples:{good:v('sk-good'), bad:v('sk-bad')}, measure:{must:v('sk-must'), must_not:v('sk-mustnot'), min_words:v('sk-min'), max_words:v('sk-max')}}); skillResult = r.skill.name + ': ' + skResult(skillData, r.skill); skillDraft = {}; skillOpen = {}; }catch(err){ tost(err.message); return; }
      await yukle(); ciz(); return; }
    if(t.dataset.skillgo){ const p = $('#sk-path').value.trim(), x = $('#sk-text').value.trim();
      try{ const r = await api('/api/v2/skills/bring', p ? {path:p} : {text:x}); skillResult = r.skill.name + ': ' + skResult(skillData, r.skill); skillDraft = {}; skillOpen = {}; }catch(err){ tost(err.message); return; }
      await yukle(); ciz(); return; }
    if(t.dataset.skillarchiveGo){ const n = $('#sk-archname').value.trim(), p = $('#sk-archpath').value.trim();
      try{ const r = await api('/api/v2/skills/from-archive', {name:n, path:p}); const a = r.skill.archive || {}; skillResult = r.skill.name + ': ' + skW(skillData, 'archive_result', {sources: a.sources, steps: r.skill.steps.length, conflicts: (a.conflicts || []).length}); skillDraft = {}; skillOpen = {}; }catch(err){ tost(err.message); return; }
      await yukle(); ciz(); return; }
    if(t.dataset.skillcandGo){ skillCandQ = $('#sk-candq').value.trim(); skillOpen.skillcand = true;
      try{ skillCand = await api('/api/v2/skills/candidates?q=' + encodeURIComponent(skillCandQ)); }catch(err){ tost(err.message); return; }
      ciz(); return; }
    if(t.dataset.skillyes){ try{ const r = await api('/api/v2/skills/script-yes', {skill:t.dataset.skillyes}); skillResult = r.skill.name + ': ' + skResult(skillData, r.skill); }catch(err){ tost(err.message); return; }
      await yukle(); ciz(); return; }
    if(t.dataset.bdsec){ bdSecili = t.dataset.bdsec; bdMetin = null; bdSonuc = null; ciz(); return; }
    if(t.dataset.bdene){ const b = beceriler.find(x=>x.id===bdSecili) || beceriler[0] || {}, m = $('#bd-metin').value.trim();
      try{ bdSonuc = await api('/api/v2/skill/try', {beceri: b.id, ...(m && m !== b.ornek ? {metin: m} : {})}); }catch(err){ tost(err.message); return; }
      bdSecili = b.id; bdMetin = m; ciz(); return; }
    if(t.dataset.atest){ try{ const d = await api('/api/v2/agents/test', {id:t.dataset.atest}); tost(d.ok ? T('aTestOk') : T('aTestHata') + (d.error ? ': ' + d.error : '')); }catch(err){ tost(err.message); } await yukle(); ciz(); }
  },
  async degisti(e){
    const k = e.target.dataset.arolsec; if(k === undefined) return;
    const v = veri || {agents:[]}, id = e.target.value, onceki = v.agents.find(a => a.rol === k);
    try{
      if(id){ const a = v.agents.find(x => x.id === id); await api('/api/v2/agents', {id, saglayici:a.saglayici, rol:k}); }
      else if(onceki) await api('/api/v2/agents', {id:onceki.id, saglayici:onceki.saglayici, rol:''});  // automatic: the strongest connected one
      tost(T('aRolKayit'));
    }catch(err){ tost(err.message); }
    await yukle(); ciz();
  },
  async gonder(){
    const kutu = $('#a-anahtar'), g = {saglayici:$('#a-sag').value, ad:$('#a-ad').value.trim(), rol:$('#a-rol').value, model:$('#a-model').value.trim(), uc:$('#a-uc').value.trim()};
    if(kutu.value) g.anahtar = kutu.value;
    kutu.value = '';  // the key leaves the page right away
    try{ await api('/api/v2/agents', g); }catch(err){ tost(err.message); }
    delete g.anahtar;
    await yukle(); ciz();
  }
};
})();
