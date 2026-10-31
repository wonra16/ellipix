/* Ellipix · #proje/<id> bridge (slice 2, 19 Oct)
   The one project detail page = sayfa(p) in projeler.js (the old desk's controls) + the slice 2 parts (window.pj2: approval card, work flow, assets).
   This file is only an address bridge: Today > approval row git('proje', id) and a direct link (#proje/p-his-film) open the same unified page.
   (The separate page attempt is kept as a backup; 19 Oct slice 2 handover.) */
(() => {
  const P = () => BOLUM.projeler;
  BOLUM.proje = {
    sozluk: 'projeler',  // added by the main session (19 Oct): the words come from projeler.js's space
    async ciz(){
      const id = alt.proje;
      if(!(V.projeler||[]).some(p=>p.id===id)){  // on the project page a press on the "Projects / Work proposals" tab makes the core write the tab name to alt.proje
        window.projeOdak = null; setTimeout(() => git('projeler', id==='oneriler' ? 'oneriler' : 'projeler'));
        return '';
      }
      window.projeOdak = id;
      const html = await P().ciz('projeler');
      return window.studyo ? `<div class="work-layout"><div class="work-main">${html}</div><aside class="work-side" data-work-side aria-label="${esc(YEREL.studyo ? T('st_panel') : '')}"></aside></div>` : html;
    },
    sonra(kok, a){
      const m = document.querySelector('#menu [data-b="projeler"]'); if(m) m.classList.add('on');
      const side = kok && kok.querySelector('[data-work-side]'); if(side) window.studyo.mount(side, alt.proje);
      return P().sonra && P().sonra(kok, a);
    },
    async tikla(e, t){
      if(t.dataset.pgeri){ window.projeOdak = null; return git('projeler', 'projeler'); }  // "<- Projects" goes back to the list
      if(t.dataset.pfiltre || t.dataset.altsekme){ window.projeOdak = null; return git('projeler', 'projeler'); }
      return P().tikla(e, t);
    },
    girdi(e){ return P().girdi && P().girdi(e); }
  };
})();
