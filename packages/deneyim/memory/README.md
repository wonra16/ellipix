# Memory · Hafıza
Your agent's long-term memory lives in plain Markdown files in this folder (`~/.ellipix/memory/`). They are yours: local, readable, editable, never sent anywhere by Ellipix.
Ajanının uzun süreli hafızası bu klasördeki düz Markdown dosyalarındadır. Senindir: yerel, okunur, düzeltilebilir; Ellipix hiçbir yere göndermez.

| Layer · Katman | Where · Nerede | Default · Varsayılan |
|---|---|---|
| Person card · Kişi kartı | `PERSON.md` | on · açık |
| Voice card · Ses kartı | `VOICE.md` (grows from your edits, only with your yes) | on · açık |
| Decision ledger · Karar defteri | `DECISIONS.md` (projects also keep their own ledger in Ellipix) | on · açık |
| Lessons and checklists · Dersler ve kontrol listeleri | `LESSONS.md`, `checklists/` | on · açık |
| Knowledge base · Bilgi merkezi | in Ellipix (Knowledge), searchable by the agent | on · açık |
| Obsidian mirror · Obsidian aynası | one-way copy of Ellipix into `<your vault>/Ellipix/`, your own notes are never touched | off · kapalı (Settings › Memory) |
| Semantic memory · Anlamsal hafıza | optional add-on: a small local model that finds related memories by meaning | off · kapalı (see below) |

**Semantic memory add-on (optional) · Anlamsal hafıza eklentisi (isteğe bağlı):** off by default. When you turn it on: a small model (CPU is enough), it works only while the computer is idle, it has a GPU memory cap so it never freezes your other work, and its data stays on your computer. You can turn it off and keep the Markdown memory as it is.
Varsayılan kapalı. Açınca: küçük model (işlemci yeter), yalnız bilgisayar boştayken çalışır, ekran kartı belleği sınırlıdır (öteki işini dondurmaz), verisi bilgisayarında kalır. Kapatınca Markdown hafıza olduğu gibi kalır.

Turn it on / off · Açmak / kapatmak: `node ~/.ellipix/tools/semantic.mjs enable` (then `index`, which waits for an idle CPU) · `disable` · `status`. Obsidian: Settings › Memory › "Mirror to Obsidian".

**Person card across computers (design note, not built yet) · Kişi kartı başka bilgisayarda (tasarım notu, henüz yok):** the card stays local first. Sync with your account will be opt-in, per device, and end-to-end encrypted: the card is encrypted on this computer with a key only your devices hold, the server stores an encrypted copy it cannot read, and a new device asks for your approval on a device you already use. Conflicts keep both versions and ask you; nothing is merged silently. Turning sync off deletes only the server copy, never the local card. Until then, agents on another computer and cloud assistants do not see the card.
Kart önce yereldir. Hesapla eşitleme isteğe bağlı, cihaz başına ve uçtan uca şifreli olacak: kart bu bilgisayarda yalnız senin cihazlarının bildiği bir anahtarla şifrelenir, sunucu okuyamadığı şifreli kopyayı tutar, yeni cihaz eski cihazından onay ister. Çakışmada iki sürüm de durur ve sana sorulur; sessiz birleştirme yok. Eşitlemeyi kapatınca yalnız sunucudaki kopya silinir, yerel kart kalır. O zamana kadar başka bilgisayardaki ajan ve bulut asistanları kartı görmez.
