/* Ellipix · #proje/<id> köprüsü (dilim 2, 19 Eki)
   Tek proje ayrıntı sayfası = projeler.js'teki sayfa(p) (eski Ellipix kontrolleri) + dilim 2 parçaları (window.pj2: onay kartı, iş akışı, varlıklar).
   Bu dosya yalnız adres köprüsü: Bugün > onay satırı git('proje', id) ve doğrudan bağlantı (#proje/p-his-film) aynı birleşik sayfayı açar.
   (Ayrı sayfa denemesi yedekte duruyor; 19 Eki dilim 2 devri.) */
(() => {
  const P = () => BOLUM.projeler;
  BOLUM.proje = {
    sozluk: 'projeler',  // ana oturum ekledi (19 Eki): kelimeler projeler.js'in alanından gelsin
    async ciz(){
      const id = alt.proje;
      if(!(V.projeler||[]).some(p=>p.id===id)){  // proje sayfasında "Projeler / İş önerileri" sekmesine basılınca çekirdek alt.proje'ye sekme adını yazar
        window.projeOdak = null; setTimeout(() => git('projeler', id==='oneriler' ? 'oneriler' : 'projeler'));
        return '';
      }
      window.projeOdak = id;
      return P().ciz('projeler');
    },
    sonra(kok, a){
      const m = document.querySelector('#menu [data-b="projeler"]'); if(m) m.classList.add('on');
      return P().sonra && P().sonra(kok, a);
    },
    async tikla(e, t){
      if(t.dataset.pgeri){ window.projeOdak = null; return git('projeler', 'projeler'); }  // "← Projeler" listeye döner
      if(t.dataset.pfiltre || t.dataset.altsekme){ window.projeOdak = null; return git('projeler', 'projeler'); }
      return P().tikla(e, t);
    },
    girdi(e){ return P().girdi && P().girdi(e); }
  };
})();
