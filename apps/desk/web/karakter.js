/* Ellipix · TEAM CHARACTERS (ledger #283, "Grok + glow"): the four agent characters come from the colour team's
   mock-up (paylasim/2026-10-22-tasarim/renk/maket.html, kr()): our own shape language, never Grok's eyed blob -
   Assistant = rounded square + star, Researcher = circle + lens, Writer = capsule + pen tip, Editor = box + clapper.
   Every colour is a token (sade.css: --k-<role>, --p-1..6, --yuz, --pembe), so a colour direction is one file.
   API: karakter(rol, boy, durum) -> inline SVG ('' | 'calisiyor' | 'uyuyor' | 'sevinc'); rolBul(text) -> role;
   projeKarakter(id, boy) -> the project's character in its own colour; avatar(kisi, boy) -> the one person-avatar place.
   Opus · Claude · wonra */
(() => {
const ROL = {
  asistan:     { ad:{tr:'Asistan', en:'Assistant'} },
  arastirmaci: { ad:{tr:'Araştırmacı', en:'Researcher'} },
  yazar:       { ad:{tr:'Yazar', en:'Writer'} },
  kurgucu:     { ad:{tr:'Kurgucu', en:'Editor'} },
};
const ESLE = [[/ara[sş]t[iı]rma|research/i, 'arastirmaci'], [/yazar|writer|metin|kapak/i, 'yazar'], [/kurgu|edit[oö]r|editor|montaj/i, 'kurgucu']];
function rolBul(s){ const t = String(s || ''); for(const [r, k] of ESLE) if(r.test(t)) return k; return 'asistan'; }
function govde(rol, c, durum){
  const y = 'var(--yuz,#141414)', sev = durum === 'sevinc', uyu = durum === 'uyuyor';
  const goz = (x, yy) => sev ? `<path d="M${x - 3.6} ${yy + 1.6}Q${x} ${yy - 3.4} ${x + 3.6} ${yy + 1.6}" stroke="${y}" stroke-width="2.6" fill="none" stroke-linecap="round"/>`
    : uyu ? `<path d="M${x - 3.4} ${yy}Q${x} ${yy + 2.6} ${x + 3.4} ${yy}" stroke="${y}" stroke-width="2.4" fill="none" stroke-linecap="round"/>`
    : `<g class="goz"><circle cx="${x}" cy="${yy}" r="3.3" fill="${y}"/><circle cx="${x + 1.1}" cy="${yy - 1.1}" r="1" fill="#fff"/></g>`;
  const agiz = (x, yy, g = 5) => sev ? `<path d="M${x - g} ${yy - 1}Q${x} ${yy + 7} ${x + g} ${yy - 1}Z" fill="${y}"/>` : `<path d="M${x - g + 1} ${yy}Q${x} ${yy + 4} ${x + g - 1} ${yy}" stroke="${y}" stroke-width="2.4" fill="none" stroke-linecap="round"/>`;
  const yanak = (a, b, yy) => `<g class="yanak" fill="var(--pembe,#FF5FA8)" opacity=".45"><ellipse cx="${a}" cy="${yy}" rx="3.6" ry="2.4"/><ellipse cx="${b}" cy="${yy}" rx="3.6" ry="2.4"/></g>`;
  const kol = yy => sev ? `<path d="M11 ${yy}L3 ${yy - 12}M53 ${yy}L61 ${yy - 12}" stroke="${c}" stroke-width="5.5" stroke-linecap="round"/>` : '';
  const parlak = (x, yy, rx, ry) => `<ellipse cx="${x}" cy="${yy}" rx="${rx}" ry="${ry}" fill="#fff" opacity=".35"/>`;
  if(rol === 'arastirmaci') return `${kol(40)}<path d="M45 9a12 12 0 0 1 9 9M46 2.5a19 19 0 0 1 14 14" stroke="${c}" stroke-width="3" fill="none" stroke-linecap="round"/>
    <circle cx="32" cy="37" r="22" fill="${c}"/>${parlak(22, 24, 6.5, 3.2)}
    ${goz(23, 35)}<circle cx="40" cy="34" r="7.5" fill="#fff" fill-opacity=".9" stroke="${y}" stroke-width="2.6"/>${sev ? `<path d="M36.6 35.4Q40 31.2 43.4 35.4" stroke="${y}" stroke-width="2.6" fill="none" stroke-linecap="round"/>` : `<circle cx="40" cy="34" r="3.3" fill="${y}"/>`}
    ${yanak(18, 46, 43)}${agiz(30, 46)}`;
  if(rol === 'yazar') return `${kol(42)}<path d="M19 27L32 3 45 27Z" fill="${c}"/><path d="M29.6 8.5L32 3 34.4 8.5Z" fill="${y}"/>
    <path d="M32 10.5V18" stroke="${y}" stroke-width="2.2" stroke-linecap="round"/><circle cx="32" cy="20" r="2" fill="${y}"/>
    <rect x="15" y="22" width="34" height="38" rx="17" fill="${c}"/>${parlak(24, 29, 4.5, 2.6)}
    ${goz(26.5, 38)}${goz(37.5, 38)}${yanak(21, 43, 46)}${agiz(32, 47, 4.5)}`;
  if(rol === 'kurgucu') return `${kol(42)}<rect x="9" y="24" width="46" height="35" rx="11" fill="${c}"/>
    <g transform="rotate(-13 11 22)"><rect x="9" y="11" width="46" height="10" rx="3.5" fill="${y}"/>
    <path d="M17 11h6l-4 10h-6zM31 11h6l-4 10h-6zM45 11h6l-4 10h-6z" fill="${c}"/></g>${parlak(20, 30, 6, 2.8)}
    ${goz(24, 40)}${goz(40, 40)}${yanak(17, 47, 48)}${agiz(32, 48, 6)}`;
  return `${kol(40)}<path d="M32 17V9" stroke="${c}" stroke-width="3" stroke-linecap="round"/>
    <path fill="${c}" d="M32 0.5L34 5.2 38.6 7 34 8.8 32 13.5 30 8.8 25.4 7 30 5.2Z"/>
    <rect x="10" y="17" width="44" height="40" rx="15" fill="${c}"/>${parlak(22, 24, 7, 3.4)}
    ${goz(25, 35)}${goz(39, 35)}${yanak(19, 45, 43)}${agiz(32, 44)}`;
}
function karakter(rol, boy = 28, durum = '', renk = ''){
  const r = rol in ROL ? rol : 'asistan', c = renk || `var(--k-${r})`;
  return `<svg class="karakter k-${r}${durum ? ' k-' + durum : ''}" style="--rc:${c}" width="${boy}" height="${boy}" viewBox="-2 -2 68 68" aria-hidden="true" focusable="false">${govde(r, c, durum)}</svg>`;
}
// a project: one of the four shapes in one of six project colours, from its id (stable)
const iz = id => { let h = 0; for(const c of String(id || '')) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
const SEKIL = Object.keys(ROL);
function projeKarakter(id, boy = 16){ const h = iz(id), n = (h >>> 3) % 6 + 1; return karakter(SEKIL[h % 4], boy, '', `var(--p-${n})`).replace('class="karakter', 'class="karakter proje-k'); }
// people: ONE place for the person avatar (the colour team's avatar maker plugs in here); today a letter on a soft
// disc with a ring in the person's colour
// (renk/maket.html kisiSvg, ledger #283): a person is a mascot too: shape, hair/accessory, expression, colour, skin;
// a role-coloured ring, an online dot and a role badge. A photo, if the person adds one, sits in the same ring.
const TEN = ['#F7D7BE', '#EDBB95', '#D19A70', '#A06A45', '#6E4630'];
const SAC_R = { koyu:'#2B1D16', kestane:'#6B3A1F', bal:'#B9772F', siyah:'#141414' };
const PARCA = { sekil:['yuvarlak','yumusak','oval','genis'], sac:['kisa','dalgali','topuz','kulaklik','bere','gozluk'], ifade:['gulumse','kahkaha','kirp','sakin'],
  renk:['p-6','p-4','p-7','p-8','p-5','p-2'], ten:[0,1,2,3,4], sacR:['koyu','kestane','bal','siyah'] };
// a person's role never reads like an agent's name (owner 22 Oct: the Editor character is the agent, the person is the human editor role)
const KISI_ROL = { kurgucu:{tr:'Editör', en:'Editor'}, yazar:{tr:'Metin yazarı', en:'Copywriter'}, 'araştırmacı':{tr:'Araştırma', en:'Research'}, arastirmaci:{tr:'Araştırma', en:'Research'}, asistan:{tr:'Yardımcı', en:'Helper'} };
// #302: the ready work-role list (the admin adds more in Settings › Profile)
const ROL_AD = {
  tr:{editor:'Editör', tasarimci:'Tasarımcı', metin:'Metin yazarı', arastirma:'Araştırma', ses:'Ses ve müzik', proje:'Proje yöneticisi', musteri:'Müşteri'},
  en:{editor:'Editor', tasarimci:'Designer', metin:'Copywriter', arastirma:'Research', ses:'Sound and music', proje:'Project manager', musteri:'Client'} };
const HAZIR_ROL = Object.keys(ROL_AD.en);
const kisiRol = (rol, dil) => { const k = String(rol || '').toLocaleLowerCase('tr'); if(ROL_AD.en[k]) return ROL_AD[dil === 'en' ? 'en' : 'tr'][k]; return KISI_ROL[k] ? KISI_ROL[k][dil === 'en' ? 'en' : 'tr'] : String(rol || ''); };
const kac_ = v => String(v == null ? '' : v).replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c]));
let _kid = 0;
function kisiSvg(o, b){
  const c = `var(--${o.renk})`, t = TEN[o.ten] || TEN[1], h = SAC_R[o.sacR] || SAC_R.koyu, g = '#2A1A12', id = 'kc' + (++_kid);
  const kx = { yuvarlak:15, yumusak:15, oval:13, genis:16.5 }[o.sekil] || 15;
  const bas = { yuvarlak:`<circle cx="32" cy="30" r="15" fill="${t}"/>`, yumusak:`<rect x="17" y="15" width="30" height="30" rx="11" fill="${t}"/>`,
    oval:`<ellipse cx="32" cy="30" rx="13" ry="16" fill="${t}"/>`, genis:`<ellipse cx="32" cy="31" rx="16.5" ry="14" fill="${t}"/>` }[o.sekil] || '';
  const kisa = `<path d="M${32 - kx - 1} 29C${32 - kx - 2} 16 23 11.5 32 11.5S${32 + kx + 2} 16 ${32 + kx + 1} 29C${32 + kx - 3} 22.5 39 20 32 20S${32 - kx + 3} 22.5 ${32 - kx - 1} 29Z" fill="${h}"/>`;
  const sac = { kisa, gozluk:kisa,
    dalgali: kisa + [[21,20,5],[26,14.5,5.5],[33,12.5,6],[40,14.5,5.5],[44,20,5]].map(([x,y,r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${h}"/>`).join(''),
    topuz: `<circle cx="32" cy="8.5" r="6.5" fill="${h}"/><rect x="27" y="12.5" width="10" height="3" rx="1.5" fill="${c}"/>` + kisa,
    kulaklik: kisa + `<path d="M${32 - kx - 2.5} 31C${32 - kx - 2.5} 13 24 8 32 8S${32 + kx + 2.5} 13 ${32 + kx + 2.5} 31" stroke="#2B2B2B" stroke-width="3.2" fill="none"/><rect x="${32 - kx - 6}" y="25" width="7" height="12" rx="3.5" fill="${c}" stroke="#2B2B2B" stroke-width="1.6"/><rect x="${32 + kx - 1}" y="25" width="7" height="12" rx="3.5" fill="${c}" stroke="#2B2B2B" stroke-width="1.6"/>`,
    bere: `<path d="M${32 - kx - 1} 27C${32 - kx - 1} 13 23 8.5 32 8.5S${32 + kx + 1} 13 ${32 + kx + 1} 27Z" fill="color-mix(in srgb,${c} 75%,#000)"/><rect x="${32 - kx - 2}" y="21.5" width="${2 * kx + 4}" height="7" rx="3.5" fill="${c}"/><circle cx="32" cy="7" r="4.2" fill="#FFFFFF" fill-opacity=".92"/>` }[o.sac] || kisa;
  const goz = (x, kapali) => kapali ? `<path d="M${x - 2.4} 31Q${x} 28 ${x + 2.4} 31" stroke="${g}" stroke-width="1.9" fill="none" stroke-linecap="round"/>` : `<circle cx="${x}" cy="30.5" r="2" fill="${g}"/><circle cx="${x + .7}" cy="29.8" r=".6" fill="#fff"/>`;
  const yuz = { gulumse: goz(27) + goz(37) + `<path d="M28.3 36.2Q32 39.6 35.7 36.2" stroke="${g}" stroke-width="1.8" fill="none" stroke-linecap="round"/>`,
    kahkaha: goz(27, 1) + goz(37, 1) + `<path d="M27.6 35.4Q32 42 36.4 35.4Z" fill="${g}"/><path d="M29.6 38.6Q32 40.6 34.4 38.6" fill="#E86A7A"/>`,
    kirp: goz(27) + goz(37, 1) + `<path d="M28.6 36.6Q33 39.4 36.2 35.4" stroke="${g}" stroke-width="1.8" fill="none" stroke-linecap="round"/>`,
    sakin: `<path d="M24.8 30.6Q27 32.4 29.2 30.6M34.8 30.6Q37 32.4 39.2 30.6" stroke="${g}" stroke-width="1.8" fill="none" stroke-linecap="round"/><path d="M29.6 36.4Q32 38 34.4 36.4" stroke="${g}" stroke-width="1.8" fill="none" stroke-linecap="round"/>` }[o.ifade] || '';
  const gozluk = o.sac === 'gozluk' ? `<g stroke="#232323" stroke-width="1.7" fill="#FFFFFF" fill-opacity=".22"><circle cx="27" cy="30.5" r="4.6"/><circle cx="37" cy="30.5" r="4.6"/></g><path d="M31.6 30.2h.8" stroke="#232323" stroke-width="1.7"/>` : '';
  return `<svg width="${b}" height="${b}" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><defs><clipPath id="${id}"><circle cx="32" cy="32" r="32"/></clipPath></defs><g clip-path="url(#${id})">
    <rect width="64" height="64" fill="color-mix(in srgb,${c} 26%,var(--lac,#fff))"/><circle cx="10" cy="12" r="2" fill="${c}" opacity=".5"/><circle cx="54" cy="16" r="1.5" fill="${c}" opacity=".5"/>
    <path d="M8 68C10 52 20 47 32 47S54 52 56 68Z" fill="${c}"/><path d="M27.5 47.5L32 53l4.5-5.5" fill="none" stroke="#FFFFFF" stroke-opacity=".65" stroke-width="1.6" stroke-linejoin="round"/>
    <rect x="28.5" y="40" width="7" height="8" rx="3" fill="${t}"/><rect x="28.5" y="44" width="7" height="3" fill="#000" opacity=".08"/>
    <circle cx="${32 - kx}" cy="31" r="3" fill="${t}"/><circle cx="${32 + kx}" cy="31" r="3" fill="${t}"/>
    ${bas}${sac}${yuz}${gozluk}<ellipse cx="23.5" cy="35" rx="2.6" ry="1.6" fill="#FF7FA0" opacity=".45"/><ellipse cx="40.5" cy="35" rx="2.6" ry="1.6" fill="#FF7FA0" opacity=".45"/>
  </g></svg>`;
}
// a stable default look from the name, so nobody starts as a blank circle
function varsayilanGorunum(ad){ const h = iz(ad); return { sekil:PARCA.sekil[h % 4], sac:PARCA.sac[(h >>> 2) % 6], ifade:PARCA.ifade[(h >>> 5) % 4], renk:PARCA.renk[(h >>> 7) % 6], ten:(h >>> 9) % 5, sacR:PARCA.sacR[(h >>> 11) % 4] }; }
function gorunumTemiz(g){ g = g || {}; const d = {}; for(const k of Object.keys(PARCA)) if(PARCA[k].includes(g[k])) d[k] = g[k]; return d; }
const FOTO = /^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/;
function avatar(kisi = {}, boy = 28, ek = {}){
  const ad = String(kisi.ad || '?'), o = { ...varsayilanGorunum(ad), ...gorunumTemiz(kisi.avatar) };
  const ic = FOTO.test(String(kisi.foto || '')) ? `<img src="${kisi.foto}" alt="" width="${boy}" height="${boy}">` : kisiSvg(o, boy);
  const rol = ek.rol ? `<span class="rozet" style="--pc:var(--${o.renk})">${kac_(kisiRol(ek.rol, ek.dil))}</span>` : '';
  return `<span class="avatar kisi-av" style="--rol-renk:var(--${o.renk});width:${boy}px;height:${boy}px" title="${kac_(ad)}">${ic}${ek.cevrimici ? '<i class="cevrimici" aria-hidden="true"></i>' : ''}</span>${rol}`;
}
window.AVATAR_PARCA = PARCA; window.kisiRol = kisiRol; window.HAZIR_ROL = HAZIR_ROL; window.varsayilanGorunum = varsayilanGorunum; window.gorunumTemiz = gorunumTemiz;
window.ROLLER = ROL; window.rolBul = rolBul; window.karakter = karakter; window.projeKarakter = projeKarakter; window.avatar = avatar;
window.projeRenk = id => `var(--p-${(iz(id) >>> 3) % 6 + 1})`;
window.rolAd = (rol, dil) => ((ROL[rol] || ROL.asistan).ad)[dil === 'en' ? 'en' : 'tr'];
window.rolRenk = rol => `var(--k-${rol in ROL ? rol : 'asistan'})`;
})();
