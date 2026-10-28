/* Ellipix · SES KÜTÜPHANESİ · mevcut /ses sayfası (dinle, yıldız, not, akıllı arama) gömülü çalışır; veri aynı (ses_yildiz). */
sozlukEkle({
en:{ b_ses:'Sound library', n_ses:'<b>Every sound effect we have, searchable in plain words.</b> Listen, star the good ones, leave a note; the agent learns your taste.', yeniSekme:'Open in a new tab ↗' },
tr:{ b_ses:'Sesler', n_ses:'<b>Elimizdeki bütün ses efektleri, sade sözle aranabilir.</b> Dinle, iyileri yıldızla, not bırak; ajan zevkini öğrenir.', yeniSekme:'Yeni sekmede aç ↗' }
});
// 20 Eki: ürün paketinde klasik /ses ve /toplanti sayfaları yok -> boş 404 çerçevesi yerine kısa not (A.klasik === false)
sozlukEkle({ en:{ betadaYok:'Not part of this beta yet. It will come in a later version.' }, tr:{ betadaYok:'Bu betada henüz yok; sonraki sürümlerde gelecek.' } });
BOLUM.ses = { ciz(){ if(A.klasik === false) return bolumBas('ses') + `<div class="panel">${T('betadaYok')}</div>`; return bolumBas('ses',`<a class="cip" href="/ses" target="_blank" rel="noopener">${T('yeniSekme')}</a>`) + `<iframe class="gomulu" src="/ses" title="${esc(T('b_ses'))}"></iframe>`; } };
