/* Ellipix · AYARLAR (sade masa, defter #280): one menu item for everything that is set once and rarely touched.
   Each row opens the section that already does the job (nothing moved its code, nothing was lost): Agents, Rules,
   Automation (Control), Setup and roadmap, Admin (founder view), Account, Language and setup wizard, Feedback, Shortcuts.
   Moving table: paylasim/2026-10-22-tasarim/sade/SECENEKLER.md §7. */
sozlukEkle({
en:{ b_ayarlar:'Settings', n_ayarlar:'Set once, change any time.',
  ay_tanima:'How I know you', ay_tanimaA:'Your person card: what your agents learned about you, and proposals that need your yes.',
  ay_ajanlar:'Agents',
  ay_kurallar:'Rules', ay_kurallarA:'Your rules, areas and lessons the agents follow.',
  ay_otomasyon:'Requests and routines', ay_otomasyonA:'Requests, work ideas and routines.',
  ay_kurulum:'Help and feedback', ay_kurulumA:'Install, connections, your data, roadmap and licences.',
  ay_yonetim:'Admin', ay_yonetimA:'Admin tools: members, licences, health.',
  ay_hesap:'Account', ay_hesapA:'Sign in, membership and deleting your account.',
  ay_sihirbaz:'Language, agent name and sections', ay_sihirbazA:'Opens the first-run steps again so you can change these. Your work stays as it is.',
  ay_geri:'Feedback', ay_geriA:'An idea to make Ellipix better goes to the ideas box.',
  ay_kisayol:'Keyboard shortcuts', ay_kisayolA:'Ctrl K, numbers, Esc, F.', ay_ac:'Open',
  ay_masaustu:'App components', ay_masaustuA:'What the desktop app set up: agent bridge, sample, Chrome extension, start at login.' },
tr:{ b_ayarlar:'Ayarlar', n_ayarlar:'Bir kez kur, istediğin zaman değiştir.',
  ay_tanima:'Seni nasıl tanıyorum', ay_tanimaA:'Kişi kartın: ajanların seni nasıl tanıdı, senin onayını bekleyen öneriler.',
  ay_ajanlar:'Ajanlar',
  ay_kurallar:'Kurallar', ay_kurallarA:'Ajanların uyduğu kuralların, alanlar ve dersler.',
  ay_otomasyon:'İstekler ve rutinler', ay_otomasyonA:'İstekler, iş fikirleri ve rutinler.',
  ay_kurulum:'Yardım ve geri bildirim', ay_kurulumA:'Kurulum, bağlantılar, verin, yol haritası ve lisanslar.',
  ay_yonetim:'Yönetim', ay_yonetimA:'Yönetici araçları: üyeler, lisanslar, sağlık.',
  ay_hesap:'Hesap', ay_hesapA:'Giriş, üyelik ve hesabını silme.',
  ay_sihirbaz:'Dil, ajan adı ve bölümler', ay_sihirbazA:'İlk açılıştaki adımları yeniden açar, bunları değiştirirsin. İşlerin olduğu gibi kalır.',
  ay_geri:'Geri bildirim', ay_geriA:'Ellipix\'i iyileştirecek fikrin fikir kutusuna gider.',
  ay_kisayol:'Klavye kısayolları', ay_kisayolA:'Ctrl K, rakamlar, Esc, F.', ay_ac:'Aç',
  ay_masaustu:'Uygulama bileşenleri', ay_masaustuA:'Masaüstü uygulamasının kurdukları: ajan köprüsü, örnek, Chrome eklentisi, açılışta başlat.' }
});
(() => {
/* Tur 23 (BILGI-MIMARISI.md › Ayarlar, yonler/a-roller.png): one shell, a fixed left menu of 10 headings, only the right
   column changes. Settings parts (#ayarlar/<part>, filled by sade.js ayarDoldur) and set-once sections (#kurallar …,
   drawn inside the shell by cekirdek.js through ayarKabuk) share the menu. A part that is not a heading of its own
   (Profile, Usage, Updates, …) keeps its address and opens under its heading, which shows it as a row of choices:
   nothing is behind a "More" menu and nothing was lost. */
const MENU = [['genel','sd_ayGenel'], ['gorunum','sd_ayGorunum'], ['ajan','sd_ayAjan'], ['radar','sd_ayRadar'], ['>baglantilar','b_baglantilar'],
  ['>kurallar','ay_kurallar'], ['veri','sd_ayVeri'], ['gizlilik','sd_ayGizlilik'], ['>hesap','ay_hesap'], ['>kurulum','ay_kurulum']];
// what opens under which heading (a '>' is a section with its own address)
const ALT = { genel:[['genel','sd_ayGenel'], ['profil','sd_ayProfil'], ['kullanim','sd_ayKullanim'], ['guncel','sd_ayGuncel'], ['deneysel','sd_ayDeneysel']],
  ajan:[['ajan','sd_ayAjan'], ['>ajanlar','sd_ajanListe'], ['ozen','sd_ayOzen']],
  kurallar:[['>kurallar','ay_kurallar'], ['>kontrol','ay_otomasyon'], ['>tanima','ay_tanima']],
  hesap:[['>hesap','ay_hesap'], ['>yonetim','ay_yonetim']] };
const UST = {}; Object.entries(ALT).forEach(([u, L]) => L.forEach(([k]) => { UST[k.replace('>', '')] = u; }));
const ICINDE = ['ajanlar', 'kurallar', 'kontrol', 'kurulum', 'yonetim', 'hesap', 'tanima'];  // 28 Oct owner: Connections is its own place, not inside the Settings frame
const var_ = h => !!(BOLUM[h] && bolumAcik(h));
const gor = k => k[0] !== '>' || var_(k.slice(1));
window.ayarAilesi = s => ICINDE.includes(s) && var_(s);
window.ayarUst = s => UST[s] || s;
const dug = ([k, t], sec, rol) => { const h = k.replace('>', ''), on = h === sec;
  return `<button ${rol} ${k[0] === '>' ? `data-ayargit="${h}"` : `data-aybolum="${h}"`} aria-selected="${on}"${on ? ' aria-current="page"' : ''}>${esc(T(t))}</button>`; };
const menu = sec => `<nav class="ay-sol" role="tablist" aria-label="${esc(T('b_ayarlar'))}">${MENU.filter(([k]) => gor(k)).map(x => dug(x, window.ayarUst(sec), 'role="tab"')).join('')}</nav>`;
// the choices under a heading, at the top of the right column (none when the heading has one page)
window.ayarAltSec = sec => { const L = (ALT[window.ayarUst(sec)] || []).filter(([k]) => gor(k));
  // the row has its own attribute (data-aysec), so a menu heading and its row never answer the same selector
  return L.length > 1 ? `<nav class="gorunum-sec ay-alt-sec" aria-label="${esc(T('b_ayarlar'))}">${L.map(([k, t]) => { const h = k.replace('>', ''), on = h === sec;
    return `<button type="button" class="cip" data-aysec="${h}"${k[0] === '>' ? ' data-aysecbolum="1"' : ''} aria-pressed="${on}"${on ? ' aria-current="page"' : ''}>${esc(T(t))}</button>`; }).join('')}</nav>` : ''; };
document.addEventListener('click', e => { const t = e.target.closest('#ayar-pen [data-aysec]'); if(!t) return; if(t.dataset.aysecbolum) git(t.dataset.aysec); else ayarAc(t.dataset.aysec); });
const bas = () => `<div class="ay-ust-sat"><div class="sayfa-bas gizli-baslik"><h1>${esc(T('b_ayarlar'))}</h1></div><button class="metin-dug" data-aygeri="1">← ${T('pl_geri')}</button></div>`;
// a section drawn inside the shell: its own header steps down to h2 (the page has one h1, the shell's)
window.ayarKabuk = (s, html) => `<div id="ayar-pen" class="ayar-sayfa" data-rota="ayarlar" data-ayic="${esc(s)}">${bas()}
  <div class="ay-govde">${menu(s === 'ajanlar' ? 'ajan' : s)}<section class="ay-ic ay-gomulu" role="tabpanel">${window.ayarAltSec(s)}${String(html).replace(/<h1 class="b-sayfa"([^>]*)>([\s\S]*?)<\/h1>/, '<h2 class="b-sayfa"$1>$2</h2>')}</section></div></div>`;
document.addEventListener('click', e => { const t = e.target.closest('#ayar-pen [data-ayargit]'); if(t) git(t.dataset.ayargit); });
BOLUM.ayarlar = {
  // Tur 3 PR 5 (§3.9): a settings page, one address per part (#ayarlar/genel ...); the right column is filled by sade.js (ayarDoldur)
  tip: 'ayar',
  alt: [['genel','sd_ayGenel'], ['gorunum','sd_ayGorunum'], ['ajan','sd_ayAjan'], ['radar','sd_ayRadar'], ['veri','sd_ayVeri'], ['gizlilik','sd_ayGizlilik'],
    ['ozen','sd_ayOzen'], ['profil','sd_ayProfil'], ['kullanim','sd_ayKullanim'], ['guncel','sd_ayGuncel'], ['deneysel','sd_ayDeneysel']],
  ciz(a){
    // the old "Scans and agents" part is now Radar: its address still opens there
    if(alt.ayarlar === 'tarama'){ alt.ayarlar = a = 'radar'; history.replaceState(null, '', '#ayarlar/radar'); }
    return `<div id="ayar-pen" class="ayar-sayfa" data-rota="ayarlar">${bas()}
      <div class="ay-govde">${menu(a)}<section class="ay-ic" role="tabpanel"><div class="bos" style="border:0">…</div></section></div></div>`;
  },
  sonra(kok, a){ if(window.ayarDoldur) return window.ayarDoldur(altSecili('ayarlar')); }
};
})();
