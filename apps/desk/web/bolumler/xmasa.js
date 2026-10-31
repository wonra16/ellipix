/* Ellipix · X DESK (#457, Tur 14 arm 5): the Radar › X desk tab, a 6-step setup wizard (Connections › Apps
   and the tab itself), a Today row. Data: V.radar_xmasa (apps/radar/xmasa.py view). Collecting and counting are code; a model only
   writes drafts. Nothing is shared: "Open in X" only fills X's compose page, the person presses the share button. */
sozlukEkle({
en:{ rd_xmasa:'X desk', xm_icerik:'Make content with this',
  xm_kaynaklar:'Sources', xm_kaynaklarAlt:'Everything worth sharing lands on this one desk, whatever platform it came from.', xm_kaynakAcik:'On', xm_kaynakKur:'Not set up yet', xm_yok_bagli:'Not connected yet',
  xm_kaynakAd:{x:'X', reels:'Instagram Reels', tiktok:'TikTok', youtube:'YouTube'}, xm_kaynakNe:{reels:'Needs: reading Reels with your own Instagram session. This version has no such reader.', tiktok:'Needs: reading TikTok with your own session. This version has no such reader.', youtube:'Needs: a YouTube reader with your own Google key. This version has no such reader.'},
  xm_bugun:g=>`Today · ${g}`, xm_skor:'X Score', xm_hedef:(a,b)=>`${a}/${b} hits`, xm_bitti:'DONE', xm_bitmedi:'NOT DONE', xm_saat:t=>`collected ${t}`,
  xm_maliyet:y=>`collection 0 TL${y === null ? ' · writing: your own key' : ` · writing ${y} TL`}`, xm_hazirla:'Prepare now', xm_hazirlaniyor:'Preparing…', xm_hazirlaGitti:'The desk is being prepared. It shows here when done.',
  xm_rapor:'Day report', xm_pdf:'Save as PDF', xm_pdfTamam:p=>`PDF saved: ${p}`, xm_pdfYok:'No Chrome or Edge found for the PDF; use Print › Save as PDF on the report page.', xm_kur:'Set up', xm_duzenle:'Settings',
  xm_rutinAcik:t=>`Morning routine: on, ${t}`, xm_rutinKapali:'Morning routine: off', xm_rutinAc:'Turn on', xm_rutinKapa:'Turn off',
  xm_oturum:{bagli:'X session: connected', bagli_degil:'X session: not connected', bilinmiyor:'X session: not tried yet', kullanilmiyor:'Outside posts: off (watch list only)'},
  xm_oturumYok:'Your X session is not connected, so the desk works from your watch list only today. Log in again (step 3).',
  xm_b:{taslaklar:'Drafts', izlenen:'Your watch list', disaridan:'From outside', cevher:'Hidden gems', anahtar:'Keywords', senin:'Your posts', haftalik:'Weekly'},
  xm_h:{trend:'trend', gorsel:'visual', kitle:'audience', diger:'chance', '':'—'}, xm_hAlt:'Why it hit: trend = patterns shared with other authors, visual = video or image, audience = a big account, chance = none of these.',
  xm_d:{bekliyor:'waiting to be written', yeniden:'to be rewritten', hazir:'ready', elle_bak:'look yourself', yazilamadi:'could not be written'},
  xm_yok:'Today\'s desk is not ready yet.', xm_bakilamadi:'Could not look today: neither FxTwitter nor your X session answered. Yesterday is not shown as today.', xm_paketYok:'The X content desk package is not in this install.',
  xm_okunamadi:l=>`Could not read: ${l}`, xm_izlenme:'views', xm_iscilik:n=>`craft ${n}/5`, xm_sinyal:{yontem:'method shared', adim:'step by step', acik_kaynak:'open source', isabet:'author often hits'}, xm_cevherAlt:'Under your view floor, but the method is new or the work is well made: sorted by craft, not by views.', xm_cevir:'Translate', xm_orijinal:'Original', xm_gor:'Open on X',
  xm_kaynak:'Source', xm_kopya:(g,r)=>`copy ${g}% · ${r} words in a row`, xm_cop:{kalip_cumle:'stock phrase', etiket_yigini:'too many hashtags', emoji_yigini:'too many emoji', aynilik:'same as another draft', '4gram':'too close to the source', art_arda:'copies 7+ words', uydurma_sayi:'a number not in the source', bos:'empty', dolgu:'filler words', sohbet:'chat leftovers', odunc_otorite:'borrowed authority', uclu:'too many lists of three'},
  xm_sn:n=>`${n} s video`, xm_ne:'What they did', xm_neKim:{model:'one sentence by the writer', kod:'counted by code', '':''},
  xm_bc:{tek:'single post', zincir:'thread', alinti:'quote', yanit:'reply'}, xm_md:{video:'video', gorsel:'image', gif:'gif', baglanti:'link card', yok:'text only', metin:'text only'},
  xm_kc:{soru:'question', sayi:'number', liste:'list', iddia:'claim'}, xm_yp:{demo:'made a thing', repo_arac:'tool or repo', ekran_kaydi:'screen recording', once_sonra:'before/after', sablon:'template', haber:'news', yorum:'comment'},
  xm_isleyen:n=>`What is working this week (${n} top posts)`, xm_isB:{bicim:'Format', medya:'Media', kanca:'First line', yapim:'What it showed'},
  xm_isYapilan:(k,n)=>`${k} of ${n} showed a thing they made`, xm_isSaat:h=>`most reach was posted ~${h}:00 audience time`,
  xm_plan:'Share suggestion', xm_planAlt:'A suggestion from what worked; you decide, you post.',
  xm_pBicim:(b,n)=>b === 'zincir' ? `thread of ${n}` : 'single post', xm_pMedya:(m,k,n)=>`${m} · ${k} of the week's ${n} top posts had it too`,
  xm_pSaat:(h,y)=>`best hour ~${h}:00 audience time (≈${y}:00 for you)`, xm_pKaynak:{senin:'from your own measured posts', hafta:'from what worked this week', '':''}, xm_pSaatYok:'no best hour yet: too few timed posts',
  xm_pIlk:'First line', xm_pKanca:(t,h)=>`it opens with a ${t}; this week ${h} openings worked more`, xm_pCevap:'First reply (optional): the source link',
  xm_pSenin:b=>`Your way so far: ${b}`, xm_neden:'Why I chose this',
  xm_karsi:'Suggested vs posted', xm_kBicim:ok=>ok ? 'format as suggested' : 'different format', xm_kMedya:ok=>ok ? 'media as suggested' : 'different media',
  xm_kSaat:f=>f === 0 ? 'at the suggested hour' : `${f} h off the suggested hour`, xm_yapilan:'You posted',
  xm_ses:n=>`Your voice: ${n} of your own posts go to the writer as examples.`,
  xm_uyari:{tr_gundemde:'already talked about in Turkey today', uzun_cumle:'a long sentence', ayni_baslangic:'sentences start the same way'}, xm_kapiGecti:'Gates: passed', xm_kapiKaldi:'Gates: refused', xm_deneme:n=>`written ${n}×`,
  xm_gorsel:'Visual plan', xm_gt:{gorsel:'image', video:'video', metin:'text only'}, xm_istem:'Prompt', xm_yol:{elle:'By hand on a free site (Gemini, Bing Image Creator)', yerel:'On your computer (ComfyUI, needs a graphics card)', bulut:'Paid cloud service you connected'},
  xm_yolFiyat:tl=>tl === null ? 'price of the service you connected' : `${tl} TL`, xm_onerilen:'suggested',
  xm_kopyala:'Copy', xm_xteAc:'Open in X', xm_xteAcAlt:'Fills X\'s compose page with this text. You press Post yourself.', xm_paylastim:'I posted it', xm_adres:'Your post\'s address on X', xm_kaydet:'Save',
  xm_paylasildi:'Saved: measured at 48 hours and 7 days, a card is in your X content project.', xm_paylasildiEtiket:'posted',
  xm_bekliyorAjan:'Your agent writes these: in Claude Code (or your agent) say "write the drafts on my X desk". It reads them with x_desk_drafts and sends them back with x_desk_prepare.',
  xm_bekliyorAnahtar:'Your own key is not set on this computer yet (ROTA_MODEL_ANAHTAR); until it is, your agent writes the drafts.',
  xm_cita:(m,o,k)=>`Today's bar: ${m} of the best 5 posts carry a visual · opening: ${o} · ~${k} words`, xm_acilis:{soru:'a question', sayi:'a number', kisa_baslik:'a short headline', cumle:'a sentence', '':'—'},
  xm_fikir:'6 ideas', xm_fikirSatir:(k,n)=>`${k} · ${n} accounts`, xm_kalip:'Pattern', xm_24:'Last 24 h', xm_onceki:'The 24 h before', xm_nis:'the niche\'s own word',
  xm_seninYok:'Nothing measured yet. Post a draft, press "I posted it" and paste the address: it is measured at 48 hours and 7 days against your own median.',
  xm_olcum:(k,v,x)=>`${k}: ${v} views${x === null ? '' : ` · ×${x}`}`, xm_oh:{tuttu:'hit', tutmadi:'did not hit', ortada:'average', yetersiz:'too little data', '':''}, xm_beklemede:'waiting',
  xm_egilim:(h,x,n)=>`What works best for you so far: ${h} (×${x}, ${n} posts). Tomorrow's drafts lean that way.`,
  xm_hafta:(a,b)=>`Week ${a} – ${b}`, xm_haftaNeden:'Why the week\'s posts hit', xm_haftaKalip:'Patterns of the week', xm_haftaDene:h=>`Try this week: ${h}`, xm_yaramayan:l=>`These accounts did not help you once this week: ${l}`,
  xm_bugunSatir:(h,t,a,b)=>`X desk ready: ${h} hits, ${t} drafts. Target ${a}/${b}.`, xm_bugunBak:'Could not look at X today.', xm_bugunGir:'Log in to X again', xm_git:'X desk',
  xm_bildirim:t=>`X desk: ${t}`,
  // wizard
  xm_sihirbaz:'Set up X as a source', xm_sihirbazAlt:'Six steps. We never type a password at any step.', xm_adimN:(a,n)=>`Step ${a} of ${n}`,
  xm_a:{hedef:'Your goal', liste:'Watch list', oturum:'X session (once)', kendi:'Your account', model:'Writing model', saat:'Time'},
  xm_nasil:'How do I do it?', xm_ileri:'Save and continue', xm_geri:'Back', xm_bitir:'Finish: open the desk', xm_kaydedildi:'Saved.',
  xm_konu:'What do you write about?', xm_konuPh:'e.g. AI tools for video', xm_kitle:'For whom?', xm_kitlePh:'e.g. Turkish content creators', xm_diller:'Languages you post in', xm_dilTr:'Turkish', xm_dilEn:'English',
  xm_hedefNasil:'The watch list is suggested from this answer. Each language gets its own drafts written in that language, not translations.',
  xm_listeAlt:'10-20 accounts. One per line: @name and, after a space, why you watch it.', xm_listePh:'@account why I watch it', xm_oneri:'Suggestions (outside authors whose posts hit)', xm_oneriYok:'Suggestions come after the first collection.', xm_ekle:'Add',
  xm_listeNasil:'Pick accounts that post in your field. A list built by guess fills the top 10 with posts of no use to you; the weekly card tells you which account did not help.',
  xm_oturumAlt:'Outside posts and search are read with your own X session through Agent Reach, on this computer. Without it the desk works from your watch list and says so.',
  xm_komut:'Command', xm_sorgu:'Search for outside posts', xm_sorguPh:'e.g. (seedance OR kling) min_faves:200', xm_pencere:'How far back an outside post may be (hours, 1 to 720)',
  xm_oturumNasil:'<ol><li>Open a terminal on this computer and run the command above.</li><li>A browser opens: log in to X there yourself. Ellipix never sees or types your password.</li><li>Close it, come back and press Save. The light turns green after the next collection.</li></ol>',
  xm_kendiAlt:'Only your public profile is read, to measure your posts. No login.', xm_kendiPh:'@youraccount', xm_kendiNasil:'Your handle is the part after x.com/ in your profile address.',
  xm_mAjan:'My own agent (Claude Code and others, through the Ellipix tools)', xm_mAnahtar:'My own key (OpenRouter-compatible)', xm_mYerel:'A model on this computer (Ollama, LM Studio)',
  xm_mAjanNe:'Your subscription writes; no cost from us. Your agent reads the jobs and hands drafts back; the gates check them.', xm_mAnahtarNe:'Add the key in Connections › Agents. Writing with your key opens when the model layer is connected; until then your agent writes.',
  xm_mYerelNe:'Free and private: nothing leaves your computer.', xm_uc:'Address', xm_modelAd:'Model name', xm_modelOneri:'Cheapest that is enough: a model on this computer (0 TL) or your agent (your subscription).',
  xm_modelNasil:'For your agent: open the "x" tool set in your agent\'s Ellipix connection, then say "write the drafts on my X desk". For a local model: in Ollama run "ollama serve"; the address is usually http://127.0.0.1:11434/v1.',
  xm_saatAlt:'The desk collects at this time each morning (your computer\'s time) while Ellipix is open.', xm_rutin:'Morning routine on', xm_saatNasil:'You can turn it off any time on the X desk; while it is off nothing runs.',
  xm_kart:'X content desk', xm_kartNe:'Each morning: what hit in your field, why it hit, and drafts in your languages. Collection is free; a model only writes; you post.', xm_kartKurulu:'Set up', xm_kartKur:'Set up'
},
tr:{ rd_xmasa:'X masası', xm_icerik:'Bununla içerik yap',
  xm_kaynaklar:'Kaynaklar', xm_kaynaklarAlt:'Paylaşmaya değer ne varsa hangi platformdan gelirse gelsin bu tek masada toplanır.', xm_kaynakAcik:'Açık', xm_kaynakKur:'Henüz kurulmadı', xm_yok_bagli:'Henüz bağlı değil',
  xm_kaynakAd:{x:'X', reels:'Instagram Reels', tiktok:'TikTok', youtube:'YouTube'}, xm_kaynakNe:{reels:'Gereken: Reels’i kendi Instagram oturumunla okuyan bir okuyucu. Bu sürümde yok.', tiktok:'Gereken: TikTok’u kendi oturumunla okuyan bir okuyucu. Bu sürümde yok.', youtube:'Gereken: kendi Google anahtarınla çalışan bir YouTube okuyucusu. Bu sürümde yok.'},
  xm_bugun:g=>`Bugün · ${g}`, xm_skor:'X Skoru', xm_hedef:(a,b)=>`${a}/${b} hit`, xm_bitti:'BİTTİ', xm_bitmedi:'BİTMEDİ', xm_saat:t=>`toplama ${t}`,
  xm_maliyet:y=>`toplama 0 ₺${y === null ? ' · yazım: kendi anahtarın' : ` · yazım ${y} ₺`}`, xm_hazirla:'Şimdi hazırla', xm_hazirlaniyor:'Hazırlanıyor…', xm_hazirlaGitti:'Masa hazırlanıyor. Bitince burada görünür.',
  xm_rapor:'Günün raporu', xm_pdf:'PDF olarak kaydet', xm_pdfTamam:p=>`PDF kaydedildi: ${p}`, xm_pdfYok:'PDF için Chrome ya da Edge bulunamadı; rapor sayfasında Yazdır › PDF olarak kaydet.', xm_kur:'Kur', xm_duzenle:'Ayarlar',
  xm_rutinAcik:t=>`Sabah rutini: açık, ${t}`, xm_rutinKapali:'Sabah rutini: kapalı', xm_rutinAc:'Aç', xm_rutinKapa:'Kapat',
  xm_oturum:{bagli:'X oturumu: bağlı', bagli_degil:'X oturumu: bağlı değil', bilinmiyor:'X oturumu: henüz denenmedi', kullanilmiyor:'Dış gönderiler: kapalı (yalnız izleme listesi)'},
  xm_oturumYok:'X oturumun bağlı değil; masa bugün yalnız izleme listenle çalışıyor. X\'e yeniden gir (3. adım).',
  xm_b:{taslaklar:'Taslaklar', izlenen:'İzlediklerin', disaridan:'Dışarıdan', cevher:'Gizli cevher', anahtar:'Anahtar kelimeler', senin:'Senin gönderilerin', haftalik:'Haftalık'},
  xm_h:{trend:'trend', gorsel:'görsel', kitle:'kitle', diger:'tesadüf', '':'—'}, xm_hAlt:'Neden tuttu: trend = başka yazarlarla ortak kalıp, görsel = video ya da resim, kitle = büyük hesap, tesadüf = hiçbiri.',
  xm_d:{bekliyor:'yazılmayı bekliyor', yeniden:'yeniden yazılacak', hazir:'hazır', elle_bak:'elle bak', yazilamadi:'yazılamadı'},
  xm_yok:'Bugünün masası henüz hazır değil.', xm_bakilamadi:'Bugün bakılamadı: ne FxTwitter ne X oturumun cevap verdi. Dünkü gün bugünmüş gibi gösterilmez.', xm_paketYok:'X içerik masası paketi bu kurulumda yok.',
  xm_okunamadi:l=>`Okunamayan: ${l}`, xm_izlenme:'izlenme', xm_iscilik:n=>`işçilik ${n}/5`, xm_sinyal:{yontem:'yöntem paylaşılmış', adim:'adım adım', acik_kaynak:'açık kaynak', isabet:'yazarı çok tutturur'}, xm_cevherAlt:'İzlenme eşiğinin altında ama yöntemi yeni ya da işçiliği üstün: izlenmeye göre değil, işçiliğe göre sıralı.', xm_cevir:'Çevir', xm_orijinal:'Orijinal', xm_gor:'X\'te gör',
  xm_kaynak:'Kaynak', xm_kopya:(g,r)=>`kopya %${g} · art arda ${r} kelime`, xm_cop:{kalip_cumle:'kalıp cümle', etiket_yigini:'çok etiket', emoji_yigini:'çok emoji', aynilik:'başka bir taslakla aynı', '4gram':'kaynağa fazla yakın', art_arda:'7+ kelime kopya', uydurma_sayi:'kaynakta olmayan sayı', bos:'boş', dolgu:'dolgu söz', sohbet:'sohbet artığı', odunc_otorite:'ödünç otorite', uclu:'fazla üçlü sıralama'},
  xm_sn:n=>`${n} sn video`, xm_ne:'Ne yaptı', xm_neKim:{model:'yazıcının tek cümlesi', kod:'kodla sayıldı', '':''},
  xm_bc:{tek:'tek gönderi', zincir:'zincir', alinti:'alıntı', yanit:'yanıt'}, xm_md:{video:'video', gorsel:'görsel', gif:'gif', baglanti:'bağlantı kartı', yok:'yalnız metin', metin:'yalnız metin'},
  xm_kc:{soru:'soru', sayi:'sayı', liste:'liste', iddia:'iddia'}, xm_yp:{demo:'yaptığını gösterdi', repo_arac:'araç ya da depo', ekran_kaydi:'ekran kaydı', once_sonra:'önce/sonra', sablon:'şablon', haber:'haber', yorum:'yorum'},
  xm_isleyen:n=>`Bu hafta işleyen (${n} en iyi gönderi)`, xm_isB:{bicim:'Biçim', medya:'Medya', kanca:'İlk satır', yapim:'Ne gösterdi'},
  xm_isYapilan:(k,n)=>`${n} gönderinin ${k} tanesi yaptığı bir şeyi gösterdi`, xm_isSaat:h=>`erişimin çoğu izleyici saatiyle ~${h}:00'da paylaşılandan geldi`,
  xm_plan:'Paylaşım önerisi', xm_planAlt:'İşleyenden çıkan bir öneri; kararı sen verirsin, paylaşan sensin.',
  xm_pBicim:(b,n)=>b === 'zincir' ? `${n} parçalık zincir` : 'tek gönderi', xm_pMedya:(m,k,n)=>`${m} · haftanın en iyi ${n} gönderisinin ${k} tanesinde de vardı`,
  xm_pSaat:(h,y)=>`en iyi saat izleyici saatiyle ~${h}:00 (senin saatinle ≈${y}:00)`, xm_pKaynak:{senin:'kendi ölçülen gönderilerinden', hafta:'bu hafta işleyenden', '':''}, xm_pSaatYok:'henüz en iyi saat yok: saatli gönderi az',
  xm_pIlk:'İlk satır', xm_pKanca:(t,h)=>`${t} ile açılıyor; bu hafta ${h} ile açılanlar daha çok işledi`, xm_pCevap:'İlk yanıt (isteğe bağlı): kaynağın bağlantısı',
  xm_pSenin:b=>`Sende şimdiye kadar işleyen: ${b}`, xm_neden:'Neden bunu seçtim',
  xm_karsi:'Öneri ve paylaştığın', xm_kBicim:ok=>ok ? 'biçim öneriyle aynı' : 'farklı biçim', xm_kMedya:ok=>ok ? 'medya öneriyle aynı' : 'farklı medya',
  xm_kSaat:f=>f === 0 ? 'önerilen saatte' : `önerilen saatten ${f} sa farklı`, xm_yapilan:'Paylaştığın',
  xm_ses:n=>`Senin sesin: kendi ${n} gönderin yazıcıya örnek olarak gider.`,
  xm_uyari:{tr_gundemde:'Türkiye\'de bugün zaten konuşuluyor', uzun_cumle:'uzun cümle', ayni_baslangic:'cümleler aynı başlıyor'}, xm_kapiGecti:'Kapılar: geçti', xm_kapiKaldi:'Kapılar: düştü', xm_deneme:n=>`${n} kez yazıldı`,
  xm_gorsel:'Görsel planı', xm_gt:{gorsel:'görsel', video:'video', metin:'yalnız metin'}, xm_istem:'İstem', xm_yol:{elle:'Elle, ücretsiz sitede (Gemini, Bing Image Creator)', yerel:'Bilgisayarında (ComfyUI, ekran kartı ister)', bulut:'Bağladığın ücretli bulut hizmeti'},
  xm_yolFiyat:tl=>tl === null ? 'bağladığın hizmetin fiyatı' : `${tl} ₺`, xm_onerilen:'önerilen',
  xm_kopyala:'Kopyala', xm_xteAc:'X\'te aç', xm_xteAcAlt:'X\'in yazma sayfasını bu metinle doldurur. Paylaş düğmesine sen basarsın.', xm_paylastim:'Paylaştım', xm_adres:'Gönderinin X adresi', xm_kaydet:'Kaydet',
  xm_paylasildi:'Kaydedildi: 48 saat ve 7 gün sonra ölçülür, X içerik projende bir kart açıldı.', xm_paylasildiEtiket:'paylaşıldı',
  xm_bekliyorAjan:'Bunları ajanın yazar: Claude Code\'da (ya da kendi ajanında) "X masamdaki taslakları yaz" de. Ajanın x_desk_drafts ile okur, x_desk_prepare ile geri verir.',
  xm_bekliyorAnahtar:'Kendi anahtarın bu bilgisayarda henüz tanımlı değil (ROTA_MODEL_ANAHTAR); tanımlanana kadar taslakları ajanın yazar.',
  xm_cita:(m,o,k)=>`Günün çıtası: en iyi 5 gönderinin ${m} tanesi görselli · açılış: ${o} · ~${k} kelime`, xm_acilis:{soru:'soru', sayi:'sayı', kisa_baslik:'kısa başlık', cumle:'cümle', '':'—'},
  xm_fikir:'6 fikir', xm_fikirSatir:(k,n)=>`${k} · ${n} hesap`, xm_kalip:'Kalıp', xm_24:'Son 24 sa', xm_onceki:'Önceki 24 sa', xm_nis:'nişin kendi sözcüğü',
  xm_seninYok:'Henüz ölçülen yok. Bir taslağı paylaş, "Paylaştım"a basıp adresi yapıştır: 48 saat ve 7 gün sonra kendi ortancana göre ölçülür.',
  xm_olcum:(k,v,x)=>`${k}: ${v} izlenme${x === null ? '' : ` · ×${x}`}`, xm_oh:{tuttu:'tuttu', tutmadi:'tutmadı', ortada:'ortada', yetersiz:'veri az', '':''}, xm_beklemede:'bekliyor',
  xm_egilim:(h,x,n)=>`Sende şimdiye kadar en iyi çalışan: ${h} (×${x}, ${n} gönderi). Yarının taslakları buna eğilir.`,
  xm_hafta:(a,b)=>`Hafta ${a} – ${b}`, xm_haftaNeden:'Haftanın gönderileri neden tuttu', xm_haftaKalip:'Haftanın kalıpları', xm_haftaDene:h=>`Bu hafta dene: ${h}`, xm_yaramayan:l=>`Bu hesaplar bu hafta sana hiç yaramadı: ${l}`,
  xm_bugunSatir:(h,t,a,b)=>`X masası hazır: ${h} hit, ${t} taslak. Hedef ${a}/${b}.`, xm_bugunBak:'X\'e bugün bakılamadı.', xm_bugunGir:'X\'e yeniden gir', xm_git:'X masası',
  xm_bildirim:t=>`X masası: ${t}`,
  xm_sihirbaz:'X kaynağını kur', xm_sihirbazAlt:'Altı adım. Hiçbir adımda şifreni biz girmeyiz.', xm_adimN:(a,n)=>`${n} adımın ${a}. adımı`,
  xm_a:{hedef:'Hedefin', liste:'İzleme listesi', oturum:'X oturumu (bir kez)', kendi:'Kendi hesabın', model:'Yazacak model', saat:'Saat'},
  xm_nasil:'Nasıl yaparım?', xm_ileri:'Kaydet ve ilerle', xm_geri:'Geri', xm_bitir:'Bitir: masayı aç', xm_kaydedildi:'Kaydedildi.',
  xm_konu:'Hangi konuda yazıyorsun?', xm_konuPh:'ör. video için yapay zekâ araçları', xm_kitle:'Kime yazıyorsun?', xm_kitlePh:'ör. Türk içerik üreticileri', xm_diller:'Paylaştığın diller', xm_dilTr:'Türkçe', xm_dilEn:'İngilizce',
  xm_hedefNasil:'İzleme listesi önerisi bu cevaba göre gelir. Her dil için taslak ayrı yazılır, o dilin kalıbıyla; çeviri değil.',
  xm_listeAlt:'10-20 hesap. Her satıra bir tane: @ad ve bir boşluktan sonra neden izlediğin.', xm_listePh:'@hesap neden izliyorum', xm_oneri:'Öneriler (gönderisi tutan dış yazarlar)', xm_oneriYok:'Öneriler ilk toplamadan sonra gelir.', xm_ekle:'Ekle',
  xm_listeNasil:'Kendi alanında paylaşan hesapları seç. Tahminle kurulan liste ilk 10\'u işine yaramayan gönderiyle doldurur; haftalık kart hangi hesabın yaramadığını söyler.',
  xm_oturumAlt:'Dış gönderiler ve arama, bu bilgisayarda Agent Reach ile kendi X oturumunla okunur. Oturum yoksa masa yalnız izleme listenle çalışır ve bunu söyler.',
  xm_komut:'Komut', xm_sorgu:'Dış gönderiler için arama', xm_sorguPh:'ör. (seedance OR kling) min_faves:200', xm_pencere:'Dış gönderi en fazla kaç saatlik olsun (1 ile 720 saat)',
  xm_oturumNasil:'<ol><li>Bu bilgisayarda bir terminal aç ve yukarıdaki komutu çalıştır.</li><li>Bir tarayıcı açılır: X\'e orada kendin gir. Ellipix şifreni görmez, yazmaz.</li><li>Kapat, buraya dön ve Kaydet\'e bas. Işık bir sonraki toplamadan sonra yeşile döner.</li></ol>',
  xm_kendiAlt:'Gönderilerini ölçmek için yalnız açık profilin okunur. Giriş istemez.', xm_kendiPh:'@hesabin', xm_kendiNasil:'Kullanıcı adın, profil adresinde x.com/ sonrasındaki kısımdır.',
  xm_mAjan:'Kendi ajanım (Claude Code ve diğerleri, Ellipix araçlarıyla)', xm_mAnahtar:'Kendi anahtarım (OpenRouter uyumlu)', xm_mYerel:'Bilgisayarımdaki model (Ollama, LM Studio)',
  xm_mAjanNe:'Senin aboneliğin yazar; bizden ücret yok. Ajanın işleri okur, taslakları geri verir; kapılar denetler.', xm_mAnahtarNe:'Anahtarı Bağlantılar › Ajanlar\'da ekle. Anahtarınla yazım, model katmanı bağlanınca açılır; o zamana kadar ajanın yazar.',
  xm_mYerelNe:'Ücretsiz ve gizli: hiçbir şey bilgisayarından çıkmaz.', xm_uc:'Adres', xm_modelAd:'Model adı', xm_modelOneri:'En ucuz yeterli yol: bilgisayarındaki model (0 ₺) ya da ajanın (aboneliğin).',
  xm_modelNasil:'Ajanın için: ajanının Ellipix bağlantısında "x" araç setini aç, sonra "X masamdaki taslakları yaz" de. Yerel model için: Ollama\'da "ollama serve" çalıştır; adres çoğunlukla http://127.0.0.1:11434/v1 olur.',
  xm_saatAlt:'Masa her sabah bu saatte toplar (bilgisayarının saati), Ellipix açıkken.', xm_rutin:'Sabah rutini açık', xm_saatNasil:'X masasından istediğin an kapatabilirsin; kapalıyken hiçbir şey çalışmaz.',
  xm_kart:'X içerik masası', xm_kartNe:'Her sabah: alanında ne tuttu, neden tuttu ve paylaştığın dillerde taslaklar. Toplama ücretsiz; model yalnız yazar; paylaşan sensin.', xm_kartKurulu:'Kurulu', xm_kartKur:'Kur'
}});
(() => {
const X = () => V.radar_xmasa || {};
const ADIM = ['hedef','liste','oturum','kendi','model','saat'];
let bolum = 'taslaklar', adim = 0, sihirbazAcik = false, cevrilen = {}, paylas = {}, hazirlaniyor = false;
const sayi = n => Number(n||0).toLocaleString(A.dil === 'en' ? 'en-GB' : 'tr-TR');
const isik = ok => `<span aria-hidden="true" style="display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:var(${ok ? '--an' : '--kir'})"></span>`;
const yardim = m => `<details style="margin-top:8px"><summary class="etiket">${T('xm_nasil')}</summary><div style="font-size:var(--t-3);margin-top:4px">${m}</div></details>`;
const niyet = u => 'https://x.com/intent/post?text=' + encodeURIComponent(u || '');
const hCip = h => `<span class="cip kucuk durgun" title="${esc(T('xm_hAlt'))}" data-xmhukum="${esc(h||'')}">${esc((T('xm_h')||{})[h||''] || h || '')}</span>`;

const etk = (sozluk, k) => esc((T(sozluk)||{})[k] || k || '');
function analizCip(o){
  if(!o) return '';
  const b = o.bicim||{}, m = o.medya||{};
  const med = m.tur === 'video' && m.sn ? esc(T('xm_sn', m.sn)) : m.tur === 'gorsel' && m.adet > 1 ? `${m.adet} × ${etk('xm_md','gorsel')}` : etk('xm_md', m.tur);
  return [etk('xm_yp', o.yapim), med, b.tur === 'zincir' && b.parca ? `${etk('xm_bc','zincir')} ${b.parca}` : etk('xm_bc', b.tur), etk('xm_kc', (o.kanca||{}).tur), o.saat ? `~${o.saat.saat}:00` : '', (o.yazar||{}).medyan_kat ? `×${o.yazar.medyan_kat}` : '']
    .filter(Boolean).map(x => `<span class="cip kucuk durgun">${x}</span>`).join('');
}
function neYapti(p){
  if(!p.ne_yapti) return '';
  return `<div class="sol-cizgi" style="font-size:var(--t-3);margin-top:6px" data-xmneyapti="${esc(p.id)}" data-kim="${esc(p.ne_kim||'')}"><b>${T('xm_ne')}:</b> <span dir="auto">${esc(p.ne_yapti)}</span> <span class="etiket">· ${etk('xm_neKim', p.ne_kim||'')}</span>
    <div class="dugmeler" style="margin:4px 0 0;gap:4px">${analizCip(p.analiz)}</div></div>`;
}

const icerikDug = p => `<button class="dug kucuk" data-xmicerik="${esc(JSON.stringify({kaynak:{tur:'x', id:p.id, handle:p.handle, url:p.url, metin:String(p.text||'').slice(0,2500)}}))}">${T('xm_icerik')}</button>`;
/* One desk (#509): X is the only source with a reader today, so there is nothing to filter yet; when a second reader comes its row becomes a filter button. Others say what they need, no data of theirs is shown. */
function kaynaklar(v){
  const sat = (k, durum, ne, on) => `<div class="alt" data-kaynak="${k}" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:6px"><b>${esc(T('xm_kaynakAd')[k])}</b><span class="cip kucuk durgun ${on ? 'on' : ''}">${esc(durum)}</span>${ne ? `<span class="soluk">${esc(ne)}</span>` : ''}</div>`;
  return `<div class="panel" data-xmkaynaklar style="margin-bottom:10px"><div class="b-kucuk">${T('xm_kaynaklar')}</div><div class="soluk" style="font-size:var(--t-3);margin-top:2px">${T('xm_kaynaklarAlt')}</div>
    ${sat('x', v.kurulu ? T('xm_kaynakAcik') : T('xm_kaynakKur'), '', v.kurulu)}${['reels','tiktok','youtube'].map(k => sat(k, T('xm_yok_bagli'), T('xm_kaynakNe')[k], false)).join('')}</div>`;
}
function gonderi(p){
  const cev = cevrilen[p.id] && p.ceviri;
  return `<div class="satir" style="display:block" data-xmgonderi="${esc(p.id)}">
    <div class="alt" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><b>${esc(p.handle)}</b><span>${sayi(p.views)} ${T('xm_izlenme')}</span>${p.iscilik ? `<span class="cip kucuk" title="${esc((p.iscilik.sinyal||[]).map(x => (T('xm_sinyal')||{})[x] || x).join(', '))}">${esc(T('xm_iscilik', p.iscilik.not))}</span>` : ''}${hCip(p.hukum)}${(p.kaliplar||[]).map(k=>`<span class="cip kucuk durgun">${esc(k)}</span>`).join('')}<span class="etiket">${esc(p.media||'')}</span></div>
    <p dir="auto" lang="${esc(cev ? A.dil : (p.lang||''))}" style="margin:6px 0 0;white-space:pre-line;font-size:var(--t-4)">${esc(kisalt(cev ? p.ceviri : p.text, 420))}</p>
    ${neYapti(p)}
    <div class="dugmeler" style="margin:6px 0 0;gap:6px">${icerikDug(p)}${p.ceviri ? `<button class="cip kucuk" data-xmcevir="${esc(p.id)}" aria-pressed="${cev?'true':'false'}">${cev ? T('xm_orijinal') : T('xm_cevir')}</button>` : ''}${p.url ? `<a class="cip kucuk" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer">${T('xm_gor')} ↗</a>` : ''}</div></div>`;
}

function kapiSatir(k){
  if(!k) return '';
  const c = k.kopya || {}, neden = (k.neden||[]).map(n => (T('xm_cop')||{})[n] || n), uy = (k.uyari||[]).map(n => (T('xm_uyari')||{})[n] || n);
  const bul = (k.yazi||[]).map(f => `“${f.metin}”`).join(' ');
  return `<div class="alt" style="margin-top:4px" data-xmkapi="${k.red ? 'kaldi' : 'gecti'}">${k.red ? `<b style="color:var(--kir)">${T('xm_kapiKaldi')}</b>: ${esc(neden.join(', '))}` : T('xm_kapiGecti')} · ${T('xm_kopya', Math.round((c.g4||0)*100), c.run||0)}${uy.length ? ` · <span class="sari-c">⚠ ${esc(uy.join(', '))}</span>` : ''}${bul ? ` <span class="soluk" dir="auto">${esc(bul)}</span>` : ''}</div>`;
}

function paylasimPlani(d){
  const p = d.plan; if(!p) return '';
  const med = p.medya === 'metin' ? etk('xm_md','metin') : T('xm_pMedya', etk('xm_md', p.medya), (p.destek||{}).ayni_medya||0, (p.destek||{}).n||0);
  const saat = p.saat == null ? T('xm_pSaatYok') : `${T('xm_pSaat', p.saat, p.yerel_saat)} · ${etk('xm_pKaynak', p.saat_kaynak||'')}`;
  return `<details style="margin-top:6px" data-xmplan="${esc(d.id)}" open><summary class="etiket">${T('xm_plan')} · ${esc(T('xm_pBicim', p.bicim, p.parca))}</summary>
    <ul style="margin:6px 0 0;padding-left:18px;font-size:var(--t-3)">
      <li>${esc(T('xm_pBicim', p.bicim, p.parca))} · ${esc(med)}</li>
      <li>${esc(saat)}</li>
      <li>${T('xm_pIlk')}: <span dir="auto">“${esc(p.ilk_satir||'')}”</span>${p.kanca_uyar ? ` <span class="sari-c">⚠ ${esc(T('xm_pKanca', etk('xm_kc', p.ilk_tur), etk('xm_kc', p.hafta_kanca)))}</span>` : ''}</li>
      ${p.ilk_cevap ? `<li>${T('xm_pCevap')}: <a href="${esc(p.ilk_cevap)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(p.ilk_cevap.replace(/^https:\/\//,''), 60))}</a> <button class="cip kucuk" data-xmkopya="${esc(p.ilk_cevap)}">${T('xm_kopyala')}</button></li>` : ''}
      ${p.senin_bicim ? `<li>${esc(T('xm_pSenin', p.senin_bicim.split('+').map(x => (T('xm_bc')||{})[x] || (T('xm_md')||{})[x] || x).join(' + ')))}</li>` : ''}
    </ul><div class="etiket" style="margin-top:4px">${T('xm_planAlt')}</div></details>`;
}

function gorselPlan(g){
  if(!g || g.tur === 'metin') return g ? `<div class="alt soluk">${T('xm_gorsel')}: ${T('xm_gt').metin}</div>` : '';
  return `<details style="margin-top:6px" data-xmgorsel><summary class="etiket">${T('xm_gorsel')}: ${esc(T('xm_gt')[g.tur]||g.tur)}</summary>
    ${g.istem ? `<div style="margin-top:6px;font-size:var(--t-3)"><b>${T('xm_istem')}:</b> <span lang="en">${esc(g.istem)}</span> <button class="cip kucuk" data-xmkopya="${esc(g.istem)}">${T('xm_kopyala')}</button></div>` : ''}
    <ul style="margin:6px 0 0;padding-left:18px;font-size:var(--t-3)">${(g.yollar||[]).map(y=>`<li data-xmyol="${esc(y.yol)}">${esc(T('xm_yol')[y.yol]||y.yol)} · ${esc(T('xm_yolFiyat', y.tl))}${y.yol === g.onerilen ? ` <span class="cip kucuk">${T('xm_onerilen')}</span>` : ''}</li>`).join('')}</ul></details>`;
}

function taslak(d){
  const k = d.kaynak || {}, id = esc(d.id), yazili = ['hazir','elle_bak'].includes(d.durum);
  return `<div class="satir" style="display:block" data-xmtaslak="${id}" data-durum="${esc(d.durum)}">
    <div class="alt" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><span class="cip kucuk">${esc(String(d.dil).toUpperCase())}</span><span class="cip kucuk ${d.durum==='hazir'?'':'durgun'} ${d.durum==='elle_bak'?'sari-c':''}">${esc(T('xm_d')[d.durum]||d.durum)}</span>${hCip(d.hukum)}<span class="etiket">${T('xm_kaynak')}: ${esc(k.handle||'')} · ${sayi(k.views)} ${T('xm_izlenme')}</span>${d.deneme > 1 ? `<span class="etiket">${T('xm_deneme', d.deneme)}</span>` : ''}${d.paylasildi ? `<span class="cip kucuk">✓ ${T('xm_paylasildiEtiket')}</span>` : ''}</div>
    <p class="soluk" dir="auto" style="margin:6px 0 0;font-size:var(--t-3)">${esc(kisalt(k.text||'', 160))}${k.url ? ` <a href="${esc(k.url)}" target="_blank" rel="noopener noreferrer">↗</a>` : ''}</p>${k.id ? `<div class="dugmeler" style="margin:6px 0 0">${icerikDug(k)}</div>` : ''}
    ${neYapti(k)}${d.neden_sec ? `<div class="alt" style="margin-top:4px" data-xmneden="${id}">${esc(d.neden_sec)}</div>` : ''}
    ${yazili ? `<textarea id="xm-t-${id}" data-xmmetin="${id}" lang="${esc(d.dil)}" rows="4" style="width:100%;box-sizing:border-box;margin-top:6px" aria-label="${esc(T('xm_b').taslaklar)} ${esc(d.dil)}">${esc(d.taslak)}</textarea>${kapiSatir(d.kapi)}${paylasimPlani(d)}${gorselPlan(d.gorsel)}
      <div class="dugmeler" style="margin:8px 0 0;gap:6px"><button class="dug ikinci kucuk" data-xmkopyaid="${id}">${T('xm_kopyala')}</button><a class="dug ikinci kucuk" data-xmac="${id}" href="${esc(niyet(d.taslak))}" target="_blank" rel="noopener noreferrer" title="${esc(T('xm_xteAcAlt'))}">${T('xm_xteAc')} ↗</a>${d.paylasildi ? '' : `<button class="dug ikinci kucuk" data-xmpaylas="${id}" aria-expanded="${paylas[d.id]?'true':'false'}">${T('xm_paylastim')}</button>`}</div>
      ${paylas[d.id] ? `<div class="mini-form" style="margin-top:6px"><label class="etiket" for="xm-u-${id}">${T('xm_adres')}</label><input id="xm-u-${id}" type="url" inputmode="url" placeholder="https://x.com/…/status/…" style="flex:1;min-width:220px"><button class="dug kucuk" data-xmpaylaskaydet="${id}">${T('xm_kaydet')}</button></div>` : ''}` : ''}</div>`;
}

function taslaklar(v){
  const L = v.taslaklar || [], c = v.cita || {}, bekleyen = L.filter(d => ['bekliyor','yeniden'].includes(d.durum)).length;
  const m = Object.entries(c.medya||{}).filter(([k]) => k !== 'text').reduce((a,[,n]) => a+n, 0);
  return `${c.ornek ? `<div class="sol-cizgi" style="font-size:var(--t-3);margin-bottom:10px" data-xmcita>${esc(T('xm_cita', m, (T('xm_acilis')||{})[c.acilis||''] || c.acilis, c.kelime))}</div>` : ''}
    ${bekleyen ? `<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin-bottom:10px">${T(v.yazim === 'anahtar_bekliyor' ? 'xm_bekliyorAnahtar' : 'xm_bekliyorAjan')}</div>` : ''}
    ${v.egilim ? `<div class="soluk" style="font-size:var(--t-3);margin-bottom:8px">${egilimSatir(v)}</div>` : ''}
    ${isleyenBlok(v.isleyen)}
    <div class="liste">${L.map(taslak).join('')}</div>
    ${(v.fikirler||[]).length ? `<div class="panel" style="margin-top:14px"><div class="b-kucuk">${T('xm_fikir')}</div><div class="dugmeler" style="margin-top:6px;gap:6px">${v.fikirler.map(f=>`<span class="cip kucuk durgun" data-xmfikir>${esc(T('xm_fikirSatir', f.kalip, f.yazar))}</span>`).join('')}</div></div>` : ''}`;
}

function isleyenBlok(w){
  if(!w || !w.n) return '';
  const sat = (k, sz) => `<li><b>${T('xm_isB')[k]}:</b> ${Object.entries(w[k]||{}).map(([a,n]) => `${etk(sz, a)} ${n}`).join(' · ')}</li>`;
  return `<div class="panel" style="margin-bottom:10px;font-size:var(--t-3)" data-xmisleyen><div class="b-kucuk">${esc(T('xm_isleyen', w.n))}</div>
    <ul style="margin:6px 0 0;padding-left:18px">${sat('yapim','xm_yp')}${sat('medya','xm_md')}${sat('bicim','xm_bc')}${sat('kanca','xm_kc')}
    <li>${esc(T('xm_isYapilan', w.yapilan||0, w.n))}${w.saat == null ? '' : ` · ${esc(T('xm_isSaat', w.saat))}`}</li></ul></div>`;
}

function egilimSatir(v){
  const o = (v.ogrenme||{}).hukum||{}, e = v.egilim || (v.ogrenme||{}).egilim;
  return e && o[e] ? T('xm_egilim', (T('xm_h')||{})[e]||e, o[e].medyan_x, o[e].n) : '';
}

function anahtar(v){
  const L = v.anahtar || [];
  return L.length ? `<div class="panel"><div style="overflow-x:auto"><table class="tablo" style="width:100%;font-size:var(--t-3)" data-xmanahtar><thead><tr><th scope="col" style="text-align:left">${T('xm_kalip')}</th><th scope="col">${T('xm_24')}</th><th scope="col">${T('xm_onceki')}</th></tr></thead>
    <tbody>${L.map(r=>`<tr><td>${esc(r.kalip)}${r.nis ? ` <span class="etiket">· ${T('xm_nis')}</span>` : ''}</td><td style="text-align:center">×${esc(r.bugun)}</td><td style="text-align:center">×${esc(r.dun)}</td></tr>`).join('')}</tbody></table></div></div>` : `<div class="bos">—</div>`;
}

function karsiSatir(r){
  const y = r.yapilan, k = r.karsi; if(!y) return '';
  const ne = `${T('xm_yapilan')}: ${analizCip(y)}`;
  const kar = k ? [T('xm_kBicim', k.bicim), T('xm_kMedya', k.medya), k.saat_fark == null ? '' : T('xm_kSaat', k.saat_fark)].filter(Boolean).map(esc).join(' · ') : '';
  return `<div class="alt" style="margin-top:6px" data-xmkarsi>${ne}${kar ? `<div style="margin-top:4px">${T('xm_karsi')}: ${kar}</div>` : ''}</div>`;
}

function senin(v){
  const L = (v.paylasilan || []).slice().reverse();
  const olc = r => [['48sa','48 sa'],['7g','7 g']].map(([k,ad]) => { const o = (r.olcum||{})[k]; return o && o.views != null ? `<span class="cip kucuk durgun">${esc(T('xm_olcum', ad, sayi(o.views), o.x))} · ${esc((T('xm_oh')||{})[o.hukum]||'')}</span>` : `<span class="etiket">${ad}: ${T('xm_beklemede')}</span>`; }).join(' ');
  return `${egilimSatir(v) ? `<div class="sol-cizgi" style="font-size:var(--t-3);margin-bottom:10px">${egilimSatir(v)}</div>` : ''}
    ${v.ses ? `<div class="soluk" style="font-size:var(--t-3);margin-bottom:8px" data-xmses>${esc(T('xm_ses', v.ses))}</div>` : ''}
    ${L.length ? `<div class="liste">${L.map(r=>`<div class="satir" style="display:block" data-xmpaylasilan="${esc(r.id)}"><div class="alt" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(r.url.replace(/^https:\/\//,''), 60))} ↗</a>${hCip(r.hukum)}${r.dil ? `<span class="cip kucuk">${esc(r.dil.toUpperCase())}</span>` : ''}</div><div class="dugmeler" style="margin:6px 0 0;gap:6px">${olc(r)}</div>${karsiSatir(r)}</div>`).join('')}</div>` : `<div class="bos">${T('xm_seninYok')}</div>`}`;
}

function haftalik(v){
  const h = v.haftalik || {}; if(!h.hafta) return `<div class="bos">—</div>`;
  const n = Object.entries(h.neden||{}).filter(([,x])=>x).map(([k,x]) => `${(T('xm_h')||{})[k]||k} ${x}`).join(' · ');
  return `<div class="panel" data-xmhafta><div class="b-kucuk">${esc(T('xm_hafta', guzelTarih(h.hafta[0]), guzelTarih(h.hafta[1])))}</div>
    ${n ? `<p style="margin:6px 0 0"><b>${T('xm_haftaNeden')}:</b> ${esc(n)}</p>` : ''}
    ${(h.kaliplar||[]).length ? `<p style="margin:6px 0 0"><b>${T('xm_haftaKalip')}:</b> ${h.kaliplar.map(([k,x])=>`${esc(k)} ×${esc(x)}`).join(' · ')}</p>` : ''}
    ${h.dene ? `<p style="margin:6px 0 0">${esc(T('xm_haftaDene', (T('xm_h')||{})[h.dene]||h.dene))}</p>` : ''}
    ${(h.yaramayan||[]).length ? `<p class="soluk" style="margin:6px 0 0">${esc(T('xm_yaramayan', h.yaramayan.map(x=>'@'+x).join(', ')))}</p>` : ''}</div>`;
}

function ust(v){
  const h = v.hedef || {}, bitti = h.durum === 'bitti', saat = String(v.saat||'').slice(11,16);
  return `<div class="panel" data-xmust style="display:flex;flex-wrap:wrap;gap:14px 22px;align-items:center">
    <div><div class="etiket">${esc(T('xm_bugun', guzelTarih(v.gun)))}</div><div style="font-size:var(--t-7);font-weight:700;line-height:1.1" data-xmskor>${esc(v.skor ?? '—')}</div><div class="etiket">${T('xm_skor')}</div></div>
    ${h.hedef ? `<div><span class="cip ${bitti ? '' : 'sari-c'}" data-xmhedef="${esc(h.durum)}">${bitti ? T('xm_bitti') : T('xm_bitmedi')} · ${esc(T('xm_hedef', h.tamam, h.hedef))}</span></div>` : ''}
    <div style="font-size:var(--t-3);display:grid;gap:2px">${saat ? `<span>${esc(T('xm_saat', saat))}</span>` : ''}<span data-xmmaliyet>${esc(T('xm_maliyet', (v.maliyet||{}).yazim ?? null))}</span>
      <span>${isik(v.oturum === 'bagli' || v.oturum === 'kullanilmiyor')}${esc((T('xm_oturum')||{})[v.oturum]||v.oturum)}</span>
      <span>${esc(v.rutin ? T('xm_rutinAcik', (v.ayar||{}).saat||'') : T('xm_rutinKapali'))} <button class="metin-dug alti-cizili" data-xmrutin="${v.rutin ? '0' : '1'}">${v.rutin ? T('xm_rutinKapa') : T('xm_rutinAc')}</button></span></div>
    <div class="dugmeler" style="margin:0 0 0 auto;gap:6px"><button class="dug ikinci kucuk" data-xmhazirla="1" ${v.durum === 'calisiyor' || hazirlaniyor ? 'disabled' : ''}>${v.durum === 'calisiyor' || hazirlaniyor ? T('xm_hazirlaniyor') : T('xm_hazirla')}</button>${v.durum === 'hazir' ? `<button class="dug ikinci kucuk" data-xmrapor="1">${T('xm_rapor')}</button><button class="dug ikinci kucuk" data-xmrapor="pdf">${T('xm_pdf')}</button>` : ''}<button class="dug ikinci kucuk" data-xmsihirbaz="1">${T('xm_duzenle')}</button></div></div>`;
}

function masa(){
  const v = X();
  if(v.paket === false) return `<div class="bos">${T('xm_paketYok')}</div>`;
  if(!v.kurulu || sihirbazAcik) return kaynaklar(v) + sihirbaz();
  const oturumUyari = v.oturum === 'bagli_degil' ? `<div class="sol-cizgi sari-c" style="font-size:var(--t-3);margin:10px 0">${T('xm_oturumYok')} <button class="metin-dug alti-cizili" data-xmadim="2">${T('xm_a').oturum}</button></div>` : '';
  const govde = v.durum === 'bakilamadi' ? `<div class="bos" data-xmbakilamadi>${T('xm_bakilamadi')}</div>`
    : v.durum !== 'hazir' ? `<div class="bos">${v.durum === 'calisiyor' ? T('xm_hazirlaGitti') : T('xm_yok')}</div>`
    : `<div class="dugmeler" role="tablist" style="margin:12px 0;gap:6px">${Object.keys(T('xm_b')).map(k=>`<button class="cip ${bolum===k?'on':''}" role="tab" aria-selected="${bolum===k}" data-xmbolum="${k}">${esc(T('xm_b')[k])}${k==='taslaklar' ? ` · ${(v.taslaklar||[]).length}` : k==='izlenen' ? ` · ${(v.izlenen||[]).length}` : k==='disaridan' ? ` · ${(v.disaridan||[]).length}` : k==='cevher' ? ` · ${(v.cevher||[]).length}` : ''}</button>`).join('')}</div>
      ${(v.okunamadi||[]).length ? `<div class="soluk" style="font-size:var(--t-3);margin-bottom:8px">${esc(T('xm_okunamadi', v.okunamadi.join(', ')))}</div>` : ''}
      <div role="tabpanel">${bolum === 'izlenen' ? `<div class="liste">${(v.izlenen||[]).map(gonderi).join('') || `<div class="bos">—</div>`}</div>`
        : bolum === 'disaridan' ? `<div class="liste">${(v.disaridan||[]).map(gonderi).join('') || `<div class="bos">—</div>`}</div>`
        : bolum === 'cevher' ? `<p class="soluk" style="font-size:var(--t-3)">${esc(T('xm_cevherAlt'))}</p><div class="liste">${(v.cevher||[]).map(gonderi).join('') || `<div class="bos">—</div>`}</div>`
        : bolum === 'anahtar' ? anahtar(v) : bolum === 'senin' ? senin(v) : bolum === 'haftalik' ? haftalik(v) : taslaklar(v)}</div>`;
  return `<div data-xmasa>${kaynaklar(v)}${ust(v)}${oturumUyari}${govde}</div>`;
}

/* ---------------- 6-step wizard (design 4): every step has its "How do I do it?" box; no password at any step */
function sihirbaz(){
  const v = X(), a = v.ayar || {}, st = Object.fromEntries((v.adimlar||[]).map(s=>[s.id, s])), k = ADIM[adim];
  const nav = `<ol class="dugmeler" style="list-style:none;padding:0;margin:10px 0;gap:6px" aria-label="${esc(T('xm_sihirbaz'))}">${ADIM.map((s,i)=>`<li><button class="cip kucuk ${i===adim?'on':''}" data-xmadim="${i}" aria-current="${i===adim?'step':'false'}">${isik((st[s]||{}).tamam)}${i+1}. ${esc(T('xm_a')[s])}</button></li>`).join('')}</ol>`;
  const h = a.hedef || {}, m = a.model || {}, dil = h.diller || [];
  const alan = (id, lbl, deger, ph, tur) => `<label class="etiket" for="${id}" style="display:block;margin:8px 0 4px">${lbl}</label><input id="${id}" ${tur ? `type="${tur}"` : ''} value="${esc(deger||'')}" placeholder="${esc(ph||'')}" style="width:100%;box-sizing:border-box">`;
  let ic = '';
  if(k === 'hedef') ic = alan('xm-konu', T('xm_konu'), h.konu, T('xm_konuPh')) + alan('xm-kitle', T('xm_kitle'), h.kitle, T('xm_kitlePh'))
    + `<fieldset style="border:0;padding:0;margin:10px 0 0"><legend class="etiket">${T('xm_diller')}</legend>${[['tr','xm_dilTr'],['en','xm_dilEn']].map(([d,l])=>`<label style="margin-right:14px"><input type="checkbox" data-xmdil="${d}" ${dil.includes(d)?'checked':''}> ${T(l)}</label>`).join('')}</fieldset>` + yardim(T('xm_hedefNasil'));
  else if(k === 'liste') ic = `<p class="soluk" style="margin:0 0 6px">${T('xm_listeAlt')}</p><textarea id="xm-liste" rows="8" style="width:100%;box-sizing:border-box" placeholder="${esc(T('xm_listePh'))}" aria-label="${esc(T('xm_a').liste)}">${esc((a.hesaplar||[]).map(r=>'@'+r.handle+(r.neden?' '+r.neden:'')).join('\n'))}</textarea>
    <div class="etiket" style="margin-top:8px">${T('xm_oneri')}</div>${(v.oneri||[]).length ? `<div class="dugmeler" style="margin-top:4px;gap:6px">${v.oneri.map(o=>`<button class="cip kucuk" data-xmoneri="${esc(o.handle)}">+ @${esc(o.handle)} · ${sayi(o.views)}</button>`).join('')}</div>` : `<div class="soluk" style="font-size:var(--t-3)">${T('xm_oneriYok')}</div>`}` + yardim(T('xm_listeNasil'));
  else if(k === 'oturum') ic = `<p class="soluk" style="margin:0 0 6px">${T('xm_oturumAlt')}</p><div>${isik(v.oturum === 'bagli')}<span data-xmoturum="${esc(v.oturum)}">${esc((T('xm_oturum')||{})[v.oturum]||v.oturum)}</span></div>
    <div class="etiket" style="margin-top:8px">${T('xm_komut')}</div><div class="mini-form"><code style="padding:6px 8px;border:1px solid var(--cizgi)">agent-reach login twitter</code><button class="cip kucuk" data-xmkopya="agent-reach login twitter">${T('xm_kopyala')}</button></div>`
    + alan('xm-sorgu', T('xm_sorgu'), a.dis_sorgu, T('xm_sorguPh')) + alan('xm-pencere', T('xm_pencere'), String(a.dis_pencere_saat || 48), '', 'number') + yardim(T('xm_oturumNasil'));
  else if(k === 'kendi') ic = `<p class="soluk" style="margin:0 0 6px">${T('xm_kendiAlt')}</p>` + alan('xm-kendi', T('xm_a').kendi, a.kendi ? '@'+a.kendi : '', T('xm_kendiPh')) + yardim(T('xm_kendiNasil'));
  else if(k === 'model') ic = `<fieldset style="border:0;padding:0;margin:0"><legend class="etiket">${T('xm_a').model}</legend>${[['ajan','xm_mAjan','xm_mAjanNe'],['yerel','xm_mYerel','xm_mYerelNe'],['anahtar','xm_mAnahtar','xm_mAnahtarNe']].map(([y,l,n])=>`<label style="display:block;margin:6px 0"><input type="radio" name="xm-model" value="${y}" ${(m.yol||'ajan')===y?'checked':''}> <b>${T(l)}</b><span class="soluk" style="display:block;font-size:var(--t-3);margin-left:22px">${T(n)}</span></label>`).join('')}</fieldset>
    ${alan('xm-uc', T('xm_uc'), m.uc || 'http://127.0.0.1:11434/v1', '', 'url')}${alan('xm-mad', T('xm_modelAd'), m.ad, 'gemma3')}<p class="soluk" style="font-size:var(--t-3)">${T('xm_modelOneri')}</p>` + yardim(T('xm_modelNasil'));
  else ic = `<p class="soluk" style="margin:0 0 6px">${T('xm_saatAlt')}</p>${alan('xm-saat', T('xm_a').saat, a.saat || '08:00', '', 'time')}<label style="display:block;margin-top:8px"><input type="checkbox" id="xm-rutin" ${a.rutin !== false ? 'checked' : ''}> ${T('xm_rutin')}</label>` + yardim(T('xm_saatNasil'));
  return `<div class="panel" data-xmsihirbaz-govde><div class="b-kucuk">${T('xm_sihirbaz')}</div><p class="soluk" style="margin:4px 0 0">${T('xm_sihirbazAlt')}</p>${nav}
    <div class="etiket">${esc(T('xm_adimN', adim+1, ADIM.length))}</div><h3 style="margin:4px 0 8px" data-xmadimbas="${k}">${esc(T('xm_a')[k])}</h3>${ic}
    <div class="dugmeler" style="margin-top:12px;gap:6px">${adim ? `<button class="dug ikinci kucuk" data-xmgeri="1">${T('xm_geri')}</button>` : ''}<button class="dug kucuk" data-xmileri="${k}">${adim === ADIM.length-1 ? T('xm_bitir') : T('xm_ileri')}</button></div></div>`;
}

function adimVerisi(k){
  const d = id => (document.getElementById(id) || {}).value || '';
  if(k === 'hedef') return {hedef:{konu:d('xm-konu'), kitle:d('xm-kitle'), diller:[...document.querySelectorAll('[data-xmdil]:checked')].map(i=>i.dataset.xmdil)}};
  if(k === 'liste') return {hesaplar:d('xm-liste').split('\n').map(s=>s.trim()).filter(Boolean).map(s=>{ const [h, ...n] = s.split(/\s+/); return {handle:h, neden:n.join(' ')}; })};
  if(k === 'oturum') return {dis_sorgu:d('xm-sorgu'), dis_pencere_saat:Number(d('xm-pencere')) || 48};
  if(k === 'kendi') return {kendi:d('xm-kendi').trim()};
  if(k === 'model'){ const y = (document.querySelector('input[name=xm-model]:checked')||{}).value || 'ajan'; return {model:{yol:y, uc:y==='yerel' ? d('xm-uc') : '', ad:d('xm-mad')}}; }
  return {saat:d('xm-saat'), rutin:!!(document.getElementById('xm-rutin')||{}).checked};
}

async function ayarla(govde){
  const r = await post('/api/v2/radar/x-desk/settings', govde);
  if(r.xmasa) V.radar_xmasa = r.xmasa;
  return r;
}

function raporAc(j){
  const w = window.open('', '_blank');
  if(w){ w.document.open(); w.document.write(j.sayfa || ''); w.document.close(); }
}

window.xMasaCiz = masa;
window.xMasaSihirbaz = sihirbaz;
/* Today: one line in the morning (design 1), or the one step when the X session dropped (design 8) */
window.xMasaBugun = () => {
  const v = X(); if(!v.kurulu) return '';
  const h = v.hedef || {}, bugun = v.gun === v.bugun;
  const satir = v.oturum === 'bagli_degil' ? `${T('xm_bugunGir')}` : bugun && v.durum === 'bakilamadi' ? T('xm_bugunBak')
    : bugun && v.durum === 'hazir' ? T('xm_bugunSatir', (v.izlenen||[]).length, (v.taslaklar||[]).length, h.tamam, h.hedef) : '';
  return satir ? `<div class="b-kucuk">${T('xm_git')}</div><p style="margin:6px 0 0" data-xmbugun>${esc(satir)}</p><div class="dugmeler"><button class="metin-dug" data-git="radar" data-altgit="xmasa">${T('xm_git')} →</button></div>` : '';
};
/* Connections › Apps: the card that opens the same wizard */
window.xMasaKart = () => {
  const v = X();
  return `<div class="satir" data-blxmasa style="display:block"><div class="baslik">${esc(T('xm_kart'))}${v.kurulu ? ` <span class="cip kucuk">${T('xm_kartKurulu')}</span>` : ''}</div><div class="soluk" style="font-size:var(--t-3);margin-top:2px">${T('xm_kartNe')}</div>
    ${sihirbazAcik ? sihirbaz() : `<div class="dugmeler" style="margin-top:6px"><button class="dug ikinci kucuk" data-xmsihirbaz="1">${v.kurulu ? T('xm_duzenle') : T('xm_kartKur')}</button></div>`}</div>`;
};
window.xMasaGirdi = e => {  // the draft's "Open in X" link follows the edited text
  const m = e.target.closest && e.target.closest('[data-xmmetin]'); if(!m) return;
  const a = document.querySelector(`[data-xmac="${CSS.escape(m.dataset.xmmetin)}"]`); if(a) a.href = niyet(m.value);
};
document.addEventListener('input', window.xMasaGirdi);
window.xMasaTikla = async (e, t) => {
  const d = t.dataset;
  if(d.xmbolum){ bolum = d.xmbolum; await ciz(); return true; }
  if(d.xmcevir){ cevrilen[d.xmcevir] = !cevrilen[d.xmcevir]; await ciz(); return true; }
  if(d.xmkopya !== undefined){ kopyala(d.xmkopya); return true; }
  if(d.xmkopyaid){ kopyala((document.getElementById('xm-t-' + d.xmkopyaid) || {}).value || ''); return true; }
  if(d.xmpaylas){ paylas[d.xmpaylas] = !paylas[d.xmpaylas]; await ciz(); const i = document.getElementById('xm-u-' + d.xmpaylas); if(i) i.focus(); return true; }
  if(d.xmpaylaskaydet){
    const url = ((document.getElementById('xm-u-' + d.xmpaylaskaydet) || {}).value || '').trim();
    t.disabled = true;
    try{ await post('/api/v2/radar/x-desk/shared', {url, taslak:d.xmpaylaskaydet, gun:X().gun, dil:A.dil}); paylas[d.xmpaylaskaydet] = false; tost(T('xm_paylasildi')); await tazele(true); }
    catch(err){ tost(err.message || T('hata')); t.disabled = false; }
    return true;
  }
  if(d.xmsihirbaz){ sihirbazAcik = !sihirbazAcik || !X().kurulu; adim = 0; await ciz(); return true; }
  if(d.xmadim !== undefined){ sihirbazAcik = true; adim = +d.xmadim; await ciz(); const h = document.querySelector('[data-xmadimbas]'); if(h) h.focus && h.setAttribute('tabindex','-1'), h.focus(); return true; }
  if(d.xmgeri){ adim = Math.max(0, adim - 1); await ciz(); return true; }
  if(d.xmoneri){ const l = document.getElementById('xm-liste'); if(l && !l.value.toLowerCase().includes('@' + d.xmoneri.toLowerCase())) l.value = (l.value.trim() ? l.value.trim() + '\n' : '') + '@' + d.xmoneri; return true; }
  if(d.xmileri){
    t.disabled = true;
    try{ await ayarla(adimVerisi(d.xmileri)); tost(T('xm_kaydedildi'));
      if(adim < ADIM.length - 1){ adim++; sihirbazAcik = true; } else { sihirbazAcik = false; bolum = 'taslaklar'; if(sekme !== 'radar') return git('radar', 'xmasa'), true; }
      await ciz(); }
    catch(err){ tost(err.message || T('hata')); t.disabled = false; }
    return true;
  }
  if(d.xmrutin !== undefined){ try{ await ayarla({rutin: d.xmrutin === '1'}); await ciz(); }catch(err){ tost(err.message || T('hata')); } return true; }
  if(d.xmhazirla){
    hazirlaniyor = true; await ciz();
    try{ const r = await post('/api/v2/radar/x-desk/prepare', {}); tost(r.ok ? T('xm_hazirlaGitti') : (r.hata || T('hata'))); await tazele(true); }
    catch(err){ tost(err.message || T('hata')); }
    hazirlaniyor = false; await ciz(); return true;
  }
  if(d.xmrapor){
    const pdf = d.xmrapor === 'pdf', w = pdf ? null : window.open('', '_blank');  // opened inside the click: no pop-up blocker
    t.disabled = true;
    try{ const j = await post('/api/v2/radar/x-desk/report', {gun:X().gun, pdf, dil:A.dil});
      if(pdf) tost(j.pdf ? T('xm_pdfTamam', j.pdf) : T('xm_pdfYok'));
      else if(w){ w.document.open(); w.document.write(j.sayfa || ''); w.document.close(); } else raporAc(j); }
    catch(err){ if(w) w.close(); tost(err.message || T('hata')); }
    t.disabled = false; return true;
  }
  return false;
};
})();
