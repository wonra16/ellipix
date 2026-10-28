/* Ellipix · YENİ İŞ: the first screen (Tur 23, BILGI-MIMARISI.md › İlk ekran, yonler/a-ilk.png).
   One sentence → the Assistant proposes where it goes → up to 3 questions → a plan → your approval → the cards.
   It sits on the Tur 22 path: the sentence goes to window.asistanOner (cekirdek.js), the plan card is plan.js's own
   (window.planKart), so answering, approving and opening the cards work exactly as before, on this one screen.
   "Yeni iş" in the rail, N, "+", an empty project and the command palette all land here. */
sozlukEkle({
en:{ b_yeni:'New job', n_yeni:'Write what you want in one sentence. Ellipix asks up to 3 questions, makes a plan, and starts only after your yes.',
  yn_kas:'You start it, Ellipix carries it to delivery', yn_bas:'What shall we do today?',
  yn_adim:['Sentence','Questions','Plan','Approval','Job cards'],
  yn_ph:'Write what you want in one sentence. e.g. A 60-second trailer edit for Nosferatu.',
  yn_gonder:'Start', yn_senin:'Your sentence', yn_bekle:'The Assistant is proposing where this goes. Pick one in the panel on the right.',
  yn_kucuk:'Only a note, a link or a file?', yn_tur:{not:'Note', is:'Job', proje:'Empty project', link:'Web address', dosya:'File', ogret:'Teach a skill'},
  yn_taslak:'Plan outline · your answers shape it', yn_ajan:'agent’s work', yn_sen:'your approval',
  yn_iskelet:[['Intent','What you want, in one sentence'],['Questions','Up to 3, with ready choices'],['Plan','Steps, who does each, how we judge it'],['Cards','One card per job on the canvas'],['Production','The agent does the work'],['Check','The result against the measure'],['Delivery','You approve what goes out'],['Result','Did it work? One lesson kept']],
  yn_hazir:'Or start from an example', yn_ornek:[['Short video','From script to shoot','A 30-second opening film for my cafe that makes people feel at home'],['Research report','From a question to a report','Compare the 5 best free subtitle tools for Turkish and write a one-page report'],['Product page','From an offer to a page','A one-page site for my handmade candles with prices and an order form']] },
tr:{ b_yeni:'Yeni iş', n_yeni:'Ne istediğini bir cümleyle yaz. Ellipix en çok 3 soru sorar, plan çıkarır, senin onayınla başlar.',
  yn_kas:'Sen başlatırsın, Ellipix teslime götürür', yn_bas:'Bugün ne yapalım?',
  yn_adim:['Cümle','Sorular','Plan','Onay','İş kartları'],
  yn_ph:'Ne yapmak istediğini bir cümleyle yaz. Örnek: Nosferatu için 60 saniyelik bir fragman kurgusu.',
  yn_gonder:'Başla', yn_senin:'Senin cümlen', yn_bekle:'Asistan bu işin nereye gideceğini öneriyor. Sağdaki panelden birini seç.',
  yn_kucuk:'Yalnız bir not, bağlantı ya da dosya mı?', yn_tur:{not:'Not', is:'İş', proje:'Boş proje', link:'Web adresi', dosya:'Dosya', ogret:'Beceri öğret'},
  yn_taslak:'Plan taslağı · cevaplarınla netleşir', yn_ajan:'ajanın işi', yn_sen:'senin onayın',
  yn_iskelet:[['Niyet','Ne istediğin, bir cümleyle'],['Sorular','En çok 3, hazır seçenekli'],['Plan','Adımlar, kimin yapacağı, nasıl ölçüleceği'],['Kartlar','Her iş tuvalde bir kart'],['Üretim','İşi ajan yapar'],['Kontrol','Sonuç ölçüye göre bakılır'],['Teslim','Dışarı çıkanı sen onaylarsın'],['Sonuç','İşe yaradı mı? Bir ders kalır']],
  yn_hazir:'Ya da hazır bir başlangıç', yn_ornek:[['Kısa video','Senaryodan çekime','Kafemin açılışı için insanlara kendini evinde hissettiren 30 saniyelik bir film'],['Araştırma raporu','Sorudan rapora','Türkçe için en iyi 5 ücretsiz altyazı aracını karşılaştır, tek sayfalık rapor yaz'],['Ürün sayfası','Tekliften sayfaya','El yapımı mumlarım için fiyatları ve sipariş formu olan tek sayfalık bir site']] }
});
(() => {
"use strict";
// Tur 23 UC-BOYUT moment 1: the plan settles step by step the first time it is drawn on this page, then it stays still
let ynOlustu = false; const ynIlkKez = () => !ynOlustu && (ynOlustu = true);
const Y = (k, ...x) => { const S0 = (YEREL.yeni || {}), v = (S0[A.dil] || S0.tr || {})[k] ?? (S0.tr || {})[k]; return typeof v === 'function' ? v(...x) : v; };
// who does each of the 8 steps: the agent (amber square) or you (ink dot)
const KIM = ['sen', 'sen', 'ajan', 'ajan', 'ajan', 'ajan', 'sen', 'sen'];
function plan(){ const id = window.yeniPlan; return id ? (V.planlar || []).find(x => x.id === id) : null; }
function adim(p){ if(!window.yeniCumle && !p) return 0; if(!p) return 1; if(/hazirlaniyor|soru/.test(p.durum)) return 1; if(p.durum === 'hazir') return 3; if(p.durum === 'acildi') return 4; return 2; }
const isaret = k => `<i class="${k === 'ajan' ? 'kare-i' : 'nokta-i'}" aria-hidden="true"></i>`;
BOLUM.yeni = {
  tip: 'calisma',
  ciz(){
    const p = plan(), n = adim(p), cumle = (p && p.hayal) || window.yeniCumle || '';
    const adimlar = `<ol class="yn-adimlar" aria-label="${esc(Y('yn_bas'))}">${Y('yn_adim').map((a, i) => `<li class="${i < n ? 'bitti' : i === n ? 'simdi' : ''}"${i === n ? ' aria-current="step"' : ''}><span class="yn-no">${i < n ? '✓' : i + 1}</span>${esc(a)}</li>`).join('')}</ol>`;
    const yaz = `<div class="yn-yaz panel"><label class="gizli-baslik" for="ekle-cumle">${esc(Y('yn_bas'))}</label>
      <textarea id="ekle-cumle" rows="3" placeholder="${esc(Y('yn_ph'))}"></textarea>
      <div class="yn-yaz-alt"><div class="yn-turler"><span class="soluk">${esc(Y('yn_kucuk'))}</span>${Object.entries(Y('yn_tur')).map(([k, t]) => `<button type="button" class="metin-dug" data-ekletur="${k}">${esc(t)}</button>`).join('')}</div>
        <button type="button" class="dug" id="ekle-cumle-dug">${esc(Y('yn_gonder'))}</button></div></div>`;
    const sol = (cumle ? `<blockquote class="yn-cumle"><div class="etiket">${esc(Y('yn_senin'))}</div><p>${esc(cumle)}</p></blockquote>` : '')
      + (p && window.planKart ? window.planKart(p) : cumle ? `<p class="yn-bekle panel" role="status">${esc(Y('yn_bekle'))}</p>` : '')
      + (p && p.durum !== 'acildi' ? '' : yaz);
    const sag = `<section class="yn-taslak" aria-labelledby="yn-taslak-bas"><div class="etiket" id="yn-taslak-bas">${esc(Y('yn_taslak'))}</div>
      <ol class="yn-iskelet${ynIlkKez() ? ' olusuyor' : ''}">${Y('yn_iskelet').map(([a, b], i) => `<li class="${i < 2 * n ? 'bitti' : ''}"><span class="yn-no mono">${String(i + 1).padStart(2, '0')}</span><span class="yn-ne"><b>${esc(a)}</b><span>${esc(b)}</span></span>${isaret(KIM[i])}</li>`).join('')}</ol>
      <div class="yn-anahtar soluk">${isaret('ajan')} ${esc(Y('yn_ajan'))} ${isaret('sen')} ${esc(Y('yn_sen'))}</div></section>
      ${p ? '' : `<section class="yn-hazir" aria-labelledby="yn-hazir-bas"><div class="etiket" id="yn-hazir-bas">${esc(Y('yn_hazir'))}</div><div class="yn-ornekler">${Y('yn_ornek').map(([a, b, c], i) => `<button type="button" class="yn-ornek" data-ynornek="${i}"><b>${esc(a)}</b><span>${esc(b)}</span></button>`).join('')}</div></section>`}`;
    return `<div class="yn-ekran"><div class="yn-sol"><div class="sayfa-kas">${isaret('ajan')} ${esc(Y('yn_kas'))}</div><h1 class="b-dev yn-h1" tabindex="-1">${esc(Y('yn_bas'))}</h1>${adimlar}${sol}</div><aside class="yn-sag">${sag}</aside></div>`;
  },
  sonra(kok){
    kok.querySelectorAll('[data-ynornek]').forEach(b => { b.onclick = () => { const i = document.getElementById('ekle-cumle'); if(!i) return; i.value = Y('yn_ornek')[+b.dataset.ynornek][2]; i.focus(); i.select(); }; });
  }
};
})();
