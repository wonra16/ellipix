/* Ellipix · ADMIN (admin panel, WS-7, 21 Oct 2026).
   In the cloud (the accounts live there): members (plan, status, last sign-in, usage), grant / revoke a gift membership, invite link, backup sign-in code,
   connected agents and devices (revoke), feedback, system health, audit log.
   On this computer: system health and the change log; member work in the cloud panel.
   The account, invite, gift and device-code endpoints are WS-5's (cloud.py); the /api/v2/admin/* request: docs/contracts/requests/2026-10-21-ws7-owner.md.
   Every write needs a human session + the admin role and lands in the audit log; an agent token gets 403.
   (The old "Radar licence code" page was replaced by invites + gift memberships.) */
sozlukEkle({
en:{ b_yonetim:'Admin', n_yonetim:'<b>Only for the admin.</b> Members and their plans, gift memberships, invite links, connected agents, feedback, system health and the audit log. Every change is recorded with who, what and why.',
  y_uye:'Members', y_davet:'Invites', y_cihaz:'Agents & devices', y_gb:'Feedback', y_saglik:'System health', y_denetim:'Audit log',
  y_yetki:'This page is only for the admin.', y_ad:'Name', y_rol:'Role', y_plan:'Plan', y_durum:'Status', y_son:'Last sign-in', y_kullanim:'Usage', y_islem:'Actions',
  y_aktif:'active', y_kapali:'closed', y_hic:'never', y_kul:(a,n)=>`${a} agent · ${n} calls`,
  y_hediye:'Give gift', y_hediyeGeri:'Take gift back', y_misafir:'Make guest', y_uyeYap:'Make member', y_kapat:'Close account', y_ac:'Open account', y_kod:'One-time sign-in code',
  y_neden:'Why? (recorded in the audit log)', y_kodVer:k=>`One-time code: ${k}\nGive it to the person yourself (not by e-mail).`,
  y_dYeni:'New invite link', y_dAd:'Who is it for', y_dPlan:'Plan', y_dNeden:'Why (needed for a gift)', y_dOlustur:'Create link', y_dLink:'Invite link (single use). Send it only to this person.',
  y_cListe:'All connected agents', y_cYok:'No agent connected.', y_cIptal:'Disconnect', y_cIptalSor:'Disconnect this agent? Its key stops working at once.', y_cKesildi:'disconnected',
  y_gbYok:'No feedback yet.', gbd_yeni:'new', gbd_ise_dondu:'became a job', gbd_fikir:'idea', gbd_plan:'in the plan', gbd_kapandi:'closed',
  s_bellek:'Memory', s_disk:'Disk', s_veri:'Data', s_yedek:'Backups', s_rutin:'Routines', s_kuyruk:'Agent queue', s_model:'Local model', s_bos:'free', s_son:'last', s_hata:'with problems', s_bekleyen:'open agent steps', s_acik:'running', s_kapali:'not running', s_yuklu:'loaded', s_dosya:'File saves held up', s_dosyaAlt:'times another program (antivirus, indexer) held a file; given up:',
  y_zaman:'When', y_kim:'Who', y_ne:'What', y_hedef:'On', y_nedenK:'Why', y_kayitYok:'No records yet.',
  y_eskiKopya:'This workspace began as a copy of the made-up sample (before 26 Oct). What you added stays. You can start a clean workspace: you move to a new, empty one on the same membership, and this one goes to the Archive below with everything in it. Open again brings it back whenever you like.', y_temiz:'Start a clean workspace', y_temizSor:'A new, empty workspace opens and you move to it, on the same membership. This one is not deleted: it goes to the Archive with everything in it, and Open again brings it back. Go on?', y_alanlar:'Your workspaces', y_gec:'Go to it', y_burada:'You are here', y_arsiv:'Archive', y_geriAc:'Open again', y_arsivP:'Archived workspaces keep everything. Open again makes one live and takes you there.', y_eskiSayi:n=>`Workspaces still on an old sample copy: ${n}`,
  y_yerel:'Members, invites, gift memberships and agent keys live in your Ellipix account. Open the admin panel there; this page shows this computer\'s health and change log.', y_yerelAc:'Open the cloud admin panel', y_hazirlik:'This part is being prepared on the server.',
  r_founder:'Admin', r_user:'Member', r_member:'Member', r_guest:'Guest',
  plan_trial:'Trial', plan_platform:'Platform', plan_personal:'Personal', plan_founder:'Founding member', plan_gift:'Gift membership', kopyala:'Copy', ajan:'agent'
},
tr:{ b_yonetim:'Yönetim', n_yonetim:'<b>Yalnız yönetici için.</b> Üyeler ve planları, hediye üyelikler, davet bağlantıları, bağlı ajanlar, geri bildirimler, sistem sağlığı ve denetim kaydı. Her değişiklik kim, ne, neden olarak kaydedilir.',
  y_uye:'Üyeler', y_davet:'Davetler', y_cihaz:'Ajanlar ve cihazlar', y_gb:'Geri bildirim', y_saglik:'Sistem sağlığı', y_denetim:'Denetim kaydı',
  y_yetki:'Bu sayfa yalnız yönetici için.', y_ad:'Ad', y_rol:'Rol', y_plan:'Plan', y_durum:'Durum', y_son:'Son giriş', y_kullanim:'Kullanım', y_islem:'İşlem',
  y_aktif:'aktif', y_kapali:'kapalı', y_hic:'hiç', y_kul:(a,n)=>`${a} ajan · ${n} istek`,
  y_hediye:'Hediye ver', y_hediyeGeri:'Hediyeyi geri al', y_misafir:'Misafir yap', y_uyeYap:'Üye yap', y_kapat:'Hesabı kapat', y_ac:'Hesabı aç', y_kod:'Tek kullanımlık giriş kodu',
  y_neden:'Neden? (denetim kaydına yazılır)', y_kodVer:k=>`Tek kullanımlık kod: ${k}\nKişiye kendin ilet (e-postayla değil).`,
  y_dYeni:'Yeni davet bağlantısı', y_dAd:'Kimin için', y_dPlan:'Plan', y_dNeden:'Neden (hediyede gerekli)', y_dOlustur:'Bağlantı oluştur', y_dLink:'Davet bağlantısı (tek kullanımlık). Yalnız bu kişiye gönder.',
  y_cListe:'Bütün bağlı ajanlar', y_cYok:'Bağlı ajan yok.', y_cIptal:'Bağlantıyı kes', y_cIptalSor:'Bu ajanın bağlantısı kesilsin mi? Anahtarı hemen çalışmaz olur.', y_cKesildi:'kesildi',
  y_gbYok:'Henüz geri bildirim yok.', gbd_yeni:'yeni', gbd_ise_dondu:'işe dönüştü', gbd_fikir:'fikir', gbd_plan:'planda', gbd_kapandi:'kapandı',
  s_bellek:'Bellek', s_disk:'Disk', s_veri:'Veri', s_yedek:'Yedekler', s_rutin:'Rutinler', s_kuyruk:'Ajan kuyruğu', s_model:'Yerel model', s_bos:'boş', s_son:'son', s_hata:'sorunlu', s_bekleyen:'açık ajan adımı', s_acik:'çalışıyor', s_kapali:'çalışmıyor', s_yuklu:'yüklü', s_dosya:'Bekleyen kayıtlar', s_dosyaAlt:'kez başka bir program (antivirüs, dizinleyici) dosyayı tuttu; vazgeçilen:',
  y_zaman:'Zaman', y_kim:'Kim', y_ne:'Ne', y_hedef:'Neye', y_nedenK:'Neden', y_kayitYok:'Henüz kayıt yok.',
  y_eskiKopya:'Bu alan uydurma örneğin kopyası olarak açılmıştı (26 Ekim öncesi). Eklediğin her şey yerinde. İstersen temiz bir alan başlatabilirsin: aynı üyelikle yeni, boş bir alana geçersin; bu alan içindekilerle birlikte aşağıdaki Arşiv’e gider. “Geri aç” ile istediğin an geri gelir.', y_temiz:'Temiz bir alan başlat', y_temizSor:'Yeni, boş bir alan açılacak ve aynı üyelikle oraya geçeceksin. Bu alan silinmez: içindekilerle birlikte Arşiv’e gider, “Geri aç” ile geri gelir. Devam edilsin mi?', y_alanlar:'Çalışma alanların', y_gec:'Geç', y_burada:'Buradasın', y_arsiv:'Arşiv', y_geriAc:'Geri aç', y_arsivP:'Arşivdeki alanlarda her şey durur. “Geri aç” alanı yeniden açar ve seni oraya götürür.', y_eskiSayi:n=>`Hâlâ eski örnek kopyasında olan alanlar: ${n}`,
  y_yerel:'Üyeler, davetler, hediye üyelikler ve ajan anahtarları Ellipix hesabında durur. Yönetici panelini orada aç; bu sayfa bu bilgisayarın sağlığını ve değişiklik kaydını gösterir.', y_yerelAc:'Bulut yönetici panelini aç', y_hazirlik:'Bu bölüm sunucuda hazırlanıyor.',
  r_founder:'Yönetici', r_user:'Üye', r_member:'Üye', r_guest:'Misafir',
  plan_trial:'Deneme', plan_platform:'Platform', plan_personal:'Kişisel', plan_founder:'Kurucu üye', plan_gift:'Hediye üyelik', kopyala:'Kopyala', ajan:'ajan'
}});
(() => {
let KIP = null, V2 = {}, link = '';
const KAYNAK = {uyeler:'/api/v2/admin/members', cihazlar:'/api/v2/admin/devices', gb:'/api/v2/admin/feedback', saglik:'/api/v2/admin/health', denetim:'/api/v2/admin/audit'};
async function al(u){ const r = await fetch(u, {credentials:'same-origin'}); const j = await r.json().catch(()=>({})); if(!r.ok) throw Object.assign(new Error(j.hata || (j.error||{}).message || T('hata')), {durum: r.status}); return j.data ?? j; }
async function kip(){ if(KIP) return KIP; try{ KIP = (await al('/api/v2/capability')).kip || 'yerel'; }catch(_){ KIP = 'yerel'; } return KIP; }
const veri = d => (d && (d.liste || d.items)) || [];
const GB = 1024**3, gb = n => (n/GB).toFixed(1) + ' GB', mb = n => (n/1024/1024).toFixed(1) + ' MB';
const planAd = p => p && p.plan ? (T('plan_'+p.plan) !== 'plan_'+p.plan ? T('plan_'+p.plan) : p.plan) + (p.ends_at ? ' · ' + guzelTarih(p.ends_at) : '') : '·';
const bos = m => `<div class="panel"><div class="bos">${m}</div></div>`;

function uyeCiz(){
  const L = veri(V2.uyeler);
  return `<div class="panel"><div class="tablo"><table data-test="uyeler"><thead><tr><th>${T('y_ad')}</th><th>${T('y_rol')}</th><th>${T('y_plan')}</th><th>${T('y_durum')}</th><th>${T('y_son')}</th><th>${T('y_kullanim')}</th><th>${T('y_islem')}</th></tr></thead><tbody>
    ${L.map(u=>{ const kur = u.role==='founder', gift = u.plan && u.plan.plan==='gift', u2 = (u.usage||{});
      return `<tr><td><b>${esc(u.name)}</b></td><td><span class="cip kucuk durgun ${kur?'an-c':''}">${T('r_'+u.role)}</span></td><td>${esc(planAd(u.plan))}</td>
      <td>${T(u.disabled?'y_kapali':'y_aktif')}</td><td>${u.last_login?saatTarih(u.last_login):T('y_hic')}</td><td style="white-space:nowrap">${T('y_kul', u2.agents||0, u2.calls||0)}</td>
      <td><div style="display:flex;flex-wrap:wrap;gap:6px">${gift ? `<button class="cip kucuk" data-yhediyegeri="${esc(u.workspace_id)}" data-uyelik="${esc(u.plan.id||'')}">${T('y_hediyeGeri')}</button>` : `<button class="cip kucuk" data-yhediye="${esc(u.workspace_id)}">${T('y_hediye')}</button>`}
        ${kur ? '' : `<button class="cip kucuk" data-yrol="${esc(u.account_id)}" data-deger="${u.role==='guest'?'user':'guest'}">${T(u.role==='guest'?'y_uyeYap':'y_misafir')}</button>
        <button class="cip kucuk" data-ydurum="${esc(u.account_id)}" data-deger="${u.disabled?'0':'1'}">${T(u.disabled?'y_ac':'y_kapat')}</button>`}
        <button class="cip kucuk" data-ykod="${esc(u.account_id)}">${T('y_kod')}</button></div></td></tr>`; }).join('')}</tbody></table></div></div>`;
}
function davetCiz(){
  return `<form class="panel" data-yform="davet"><div class="etiket kir" style="margin-bottom:12px">${T('y_dYeni')}</div>
      <div class="iki" style="gap:12px"><div><label class="etiket" for="yd-ad">${T('y_dAd')}</label><input id="yd-ad" autocomplete="off" required></div>
        <div><label class="etiket" for="yd-plan" style="display:block">${T('y_dPlan')}</label><select id="yd-plan">${['trial','gift'].map(p=>`<option value="${p}">${esc(T('plan_'+p))}</option>`).join('')}</select></div></div>
      <label class="etiket" for="yd-neden" style="display:block;margin-top:12px">${T('y_dNeden')}</label><input id="yd-neden">
      <div class="dugmeler" style="justify-content:flex-end"><button class="dug kucuk" type="submit">${T('y_dOlustur')}</button></div></form>
    ${link ? `<div class="panel" style="margin-top:16px;border-left:3px solid var(--an)" data-test="davet-link"><div class="etiket" style="margin-bottom:8px">${T('y_dLink')}</div>
      <div style="display:flex;gap:8px"><code style="flex:1;min-width:0;padding:10px 12px;background:var(--lac2);border:1px solid var(--cizgi2);overflow-wrap:anywhere;font-size:var(--t-3)">${esc(link)}</code><button class="dug ikinci kucuk" data-kopyala="${esc(link)}">${T('kopyala')}</button></div></div>` : ''}`;
}
function cihazCiz(){
  const L = veri(V2.cihazlar);
  return `<div class="panel"><div class="etiket" style="margin-bottom:10px">${T('y_cListe')} · ${L.filter(d=>!d.revoked_at).length}</div>
    ${L.length ? `<div class="liste" data-test="tum-cihazlar">${L.map(d=>`<div class="satir iki"><div><div class="baslik">${esc(d.label)} <span class="soluk" style="font-weight:400">· ${esc(d.account||'')}</span></div><div class="alt">${saatTarih(d.created_at)} · <span style="font-family:var(--mono);font-size:var(--t-2)">${esc((d.scopes||[]).join(' '))}</span></div></div>
      ${d.revoked_at ? `<span class="cip kucuk durgun">${T('y_cKesildi')}</span>` : `<button class="dug ikinci kucuk" data-ycihaz="${esc(d.token_id)}">${T('y_cIptal')}</button>`}</div>`).join('')}</div>` : `<div class="bos">${T('y_cYok')}</div>`}</div>`;
}
function gbCiz(){
  const L = veri(V2.gb);
  return `<div class="panel">${L.length ? `<div class="liste" data-test="geri-bildirim">${L.map(g=>`<div class="satir iki"><div><div class="baslik">${esc(g.text)}</div><div class="alt">${esc(g.who||'')} · ${esc(g.kind||'')} · ${saatTarih(g.created_at)}</div></div>
      <select data-ygb="${esc(g.id)}" aria-label="${T('y_durum')}">${['yeni','ise_dondu','fikir','plan','kapandi'].map(s=>`<option value="${s}" ${g.state===s?'selected':''}>${T('gbd_'+s)}</option>`).join('')}</select></div>`).join('')}</div>` : `<div class="bos">${T('y_gbYok')}</div>`}</div>`;
}
function saglikCiz(){
  const s = V2.saglik; if(!s) return '';
  const kart = (bas, deger, alt, kir) => `<div class="panel" ${kir?'style="border-left:3px solid var(--kir)"':''}><div class="etiket" style="margin-bottom:8px">${bas}</div><div style="font:600 var(--t-7)/1.2 var(--govde);overflow-wrap:anywhere">${deger}</div><div class="soluk" style="font-size:var(--t-3);margin-top:4px;overflow-wrap:anywhere">${alt}</div></div>`;
  const m = s.bellek || {}, d = s.disk || {}, ym = s.yerel_model || {yuklu:[]};
  return `<div data-test="saglik" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px">
    ${kart(T('s_bellek'), m.toplam ? gb(m.toplam - m.bos) + ' / ' + gb(m.toplam) : '·', m.toplam ? gb(m.bos) + ' ' + T('s_bos') : '', m.toplam && m.bos/m.toplam < .1)}
    ${kart(T('s_disk'), d.toplam ? gb(d.toplam - d.bos) + ' / ' + gb(d.toplam) : '·', d.toplam ? gb(d.bos) + ' ' + T('s_bos') : '', d.toplam && d.bos/d.toplam < .05)}
    ${kart(T('s_veri'), mb(s.veri_boyutu||0), s.python ? 'Python ' + esc(s.python) : '')}
    ${kart(T('s_yedek'), (s.yedek||{}).sayi||0, (s.yedek||{}).son ? T('s_son') + ' ' + saatTarih(s.yedek.son) : '·', !(s.yedek||{}).sayi)}
    ${kart(T('s_rutin'), (s.rutin||{}).sayi||0, ((s.rutin||{}).hata||0) + ' ' + T('s_hata'), (s.rutin||{}).hata > 0)}
    ${kart(T('s_kuyruk'), (s.kuyruk||{}).ajan_bekleyen||0, T('s_bekleyen'))}
    ${kart(T('s_dosya'), (s.dosya_degistirme||{}).bekleme||0, T('s_dosyaAlt') + ' ' + ((s.dosya_degistirme||{}).tukenme||0), (s.dosya_degistirme||{}).tukenme > 0)}
    ${kart(T('s_model'), T(ym.durum==='acik'?'s_acik':'s_kapali'), ym.yuklu.length ? esc(ym.yuklu.join(', ')) + ' · ' + gb(ym.bellek) + ' ' + T('s_yuklu') : '')}</div>`;
}
function denetimCiz(){
  const L = veri(V2.denetim);
  return `<div class="panel">${L.length ? `<div class="tablo"><table data-test="denetim"><thead><tr><th>${T('y_zaman')}</th><th>${T('y_kim')}</th><th>${T('y_ne')}</th><th>${T('y_hedef')}</th><th>${T('y_nedenK')}</th></tr></thead><tbody>
    ${L.map(r=>`<tr><td style="white-space:nowrap">${saatTarih(r.zaman)}</td><td>${esc(r.kim)}${/ajan|agent/.test(r.kim||'')?` <span class="cip kucuk durgun">${T('ajan')}</span>`:''}</td><td>${esc(r.ne)}</td><td style="font-family:var(--mono);font-size:var(--t-2)">${esc(r.ad||r.hedef||'')}</td><td>${esc(r.neden||'')}</td></tr>`).join('')}</tbody></table></div>` : `<div class="bos">${T('y_kayitYok')}</div>`}</div>`;
}
async function yukleY(a){ if(!KAYNAK[a]) return; try{ V2[a] = await al(KAYNAK[a]); }catch(e){ V2[a] = {hata: e.message, durum: e.durum}; } }
const yaz = (u, g) => post(u, g);

// Tur 11 audit H1: switch between the account's workspaces (the reopened old one and the clean one), and open an
// archived one again; the sample space has its own way in (Look at the sample first), so it is not listed here
function alanListe(al_){
  const canli = (al_.alanlar || []).filter(x => !x.ornek), arsiv = (al_.arsiv || []).filter(x => !x.ornek), su = V2.ws || '';
  const satir = (x, dug) => `<li style="display:flex;gap:12px;align-items:center;justify-content:space-between;padding:6px 0"><span>${esc(x.ad || '')}</span>${dug}</li>`;
  return (canli.length > 1 ? `<div class="panel" data-test="alanlar" style="margin-bottom:16px"><div class="b-kucuk">${T('y_alanlar')}</div><ul style="list-style:none;margin:8px 0 0;padding:0">${canli.map(x => satir(x, x.workspace_id === su ? `<span class="soluk">${T('y_burada')}</span>` : `<button class="dug ikinci kucuk" type="button" data-ygec="${esc(x.workspace_id)}">${T('y_gec')}</button>`)).join('')}</ul></div>` : '')
    + (arsiv.length ? `<div class="panel" data-test="arsiv" style="margin-bottom:16px"><div class="b-kucuk">${T('y_arsiv')}</div><p class="soluk" style="margin:6px 0 0">${T('y_arsivP')}</p><ul style="list-style:none;margin:8px 0 0;padding:0">${arsiv.map(x => satir(x, `<button class="dug ikinci kucuk" type="button" data-ygeriac="${esc(x.workspace_id)}">${T('y_geriAc')}</button>`)).join('')}</ul></div>` : '');
}

BOLUM.yonetim = {
  alt: [['uyeler','y_uye'],['davetler','y_davet'],['cihazlar','y_cihaz'],['gb','y_gb'],['saglik','y_saglik'],['denetim','y_denetim']],
  async ciz(a){
    const k = await kip();
    if(k !== 'bulut' && !['saglik','denetim'].includes(a)){
      const b = (window.HESAP && HESAP() && HESAP().bulut) || {};
      return bolumBas('yonetim') + `<div><div class="panel" data-test="yonetim-yerel"><p style="margin:0 0 12px">${T('y_yerel')}</p>${b.url ? `<a class="dug kucuk" href="${esc(b.url)}/v2#yonetim" target="_blank" rel="noopener">${T('y_yerelAc')}</a>` : ''}</div></div>`;
    }
    if(!V2.alan){ try{ V2.alan = await al('/api/v2/account/space'); }catch(_){ V2.alan = {}; } try{ V2.ws = (await al('/api/v2/account')).workspace_id; }catch(_){ V2.ws = ''; } }
    const al_ = V2.alan, alanP = (al_.ornek_kopya ? `<div class="panel" data-test="eski-kopya" style="margin-bottom:16px"><p style="margin:0 0 12px">${T('y_eskiKopya')}</p><button class="dug kucuk" type="button" data-ytemiz="1">${T('y_temiz')}</button></div>` : '')
      + (al_.eski_ornek_kopya ? `<p class="soluk" data-test="eski-kopya-sayi" style="margin:0 0 16px">${T('y_eskiSayi', al_.eski_ornek_kopya)}</p>` : '')
      + alanListe(al_);
    if(a !== 'davetler' && !V2[a]) await yukleY(a);
    if(V2[a] && V2[a].hata) return bolumBas('yonetim') + alanP + `<div>${bos(V2[a].durum===401||V2[a].durum===403 ? T('y_yetki') : V2[a].durum===404 ? T('y_hazirlik') : esc(V2[a].hata))}</div>`;
    return bolumBas('yonetim') + alanP + `<div>${({uyeler:uyeCiz, davetler:davetCiz, cihazlar:cihazCiz, gb:gbCiz, saglik:saglikCiz, denetim:denetimCiz}[a] || uyeCiz)()}</div>`;
  },
  async tikla(e, t){
    const d = t.dataset, taze = async (...k) => { for(const x of [...k, 'denetim']) delete V2[x]; await ciz(); };
    try{
      if(d.ygec || d.ygeriac){ const j = await yaz(d.ygec ? '/api/v2/account/space/skip' : '/api/v2/account/space/reopen', {workspace_id: d.ygec || d.ygeriac}); location.href = (j && j.url) || '/v2'; return; }
      if(d.ytemiz){ if(!confirm(T('y_temizSor'))) return; const j = await yaz('/api/v2/account/clean-space', {}); location.href = (j && j.url) || '/v2'; return; }
      if(d.yhediye){ const reason = prompt(T('y_neden')); if(!reason) return; await yaz('/api/v2/membership/gift', {workspace_id: d.yhediye, reason}); return taze('uyeler'); }
      if(d.yhediyegeri){ const reason = prompt(T('y_neden')); if(!reason) return; await yaz('/api/v2/admin/gift-return', {workspace_id: d.yhediyegeri, membership_id: d.uyelik, reason}); return taze('uyeler'); }
      if(d.yrol){ const reason = prompt(T('y_neden')) || ''; await yaz('/api/v2/admin/account', {account_id: d.yrol, role: d.deger, reason}); return taze('uyeler'); }
      if(d.ydurum){ const reason = prompt(T('y_neden')); if(reason===null) return; await yaz('/api/v2/admin/account', {account_id: d.ydurum, disabled: d.deger==='1', reason}); return taze('uyeler'); }
      if(d.ykod){ const j = await yaz('/api/v2/account/code', {account_id: d.ykod}); alert(T('y_kodVer', (j.data||j).code)); return taze(); }
      if(d.ycihaz){ if(!confirm(T('y_cIptalSor'))) return; await yaz('/api/v2/admin/device-revoke', {token_id: d.ycihaz}); return taze('cihazlar', 'uyeler'); }
    }catch(err){ tost(err.message || T('hata')); }
  },
  async degisti(e){
    const s = e.target; if(!s.dataset.ygb) return;
    try{ await yaz('/api/v2/admin/feedback-status', {id: s.dataset.ygb, state: s.value}); delete V2.denetim; tost(T('kaydedildi')); }catch(err){ tost(err.message || T('hata')); }
  },
  async gonder(e){
    if(e.target.dataset.yform !== 'davet') return;
    const v = id => ($('#'+id)||{}).value || '';
    try{ const j = await yaz('/api/v2/account/invite', {name: v('yd-ad'), plan: v('yd-plan'), reason: v('yd-neden')}); link = (j.data||j).link; delete V2.denetim; await ciz(); }
    catch(err){ tost(err.message || T('hata')); }
  }
};
})();
