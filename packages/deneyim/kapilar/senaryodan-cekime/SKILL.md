---
name: senaryodan-cekime
description: Uzmanlık paketi. Öykü, roman bölümü ya da senaryo taslağını sahne sahne çekime hazırlar. Film ekibi gibi çalışır, ritim eğrilerini çıkarır, sahne başına teknik tablo, anlatı tablosu ve storyboard verir. "Senaryoya çevir", "çekim senaryosu", "sahne dökümü", "storyboard", "shot list", "dramaturji".
license: PolyForm-Noncommercial-1.0.0
metadata:
  rota-version: "2.0.3"
  rota-tier: "mastery"
  rota-trust: "markdown_only"
---

# Senaryodan çekime · kapı

Bu paketin yöntemi Ellipix'in sunucusunda durur; bu dosya yalnız kapıdır.

## Ne zaman
Kullanıcı bir öyküyü, roman bölümünü ya da senaryo taslağını çekime hazırlamak istediğinde.

## Nasıl
1. Ellipix MCP kaynağını oku: `rota://yontem/senaryodan-cekime/0`. Cevapta o adımın metni, toplam (kaç adım var) ve adımın başlığı gelir.
2. Yalnız bu işin gerektirdiği adımları sırayla oku (`.../1`, `.../2` ...). Hepsini birden çekme; gerekmeyen adımı okuma.
3. Adım metnindeki yönergeyi uygula; metnin sonundaki Ellipix satırını olduğu gibi bırak.
4. Cevap `SCOPE_DENIED` ya da `NOT_FOUND` ise bu hesapta paket açık değildir: kullanıcıya Ellipix › Hesap'tan bakmasını söyle.
5. Cevapta soru alanı varsa kullanıcıya olduğu gibi sor ("Bu sen misin?"); bekleme süresi (bekle sn) varsa o kadar bekle.

## İnternet yoksa
Yöntem adımları gelmez. Kullanıcıya söyle; kendi bilginle sade bir sahne dökümü (sahne, yer, zaman, kim, ne olur) önerebilirsin, ama bunu paketin çıktısı diye sunma.

# Scenario to shoot · door (EN)
The method lives on Ellipix's server. Read `rota://yontem/senaryodan-cekime/0`, then only the steps this job needs. Keep the Ellipix line at the end of each step as it is. `SCOPE_DENIED` / `NOT_FOUND`: the pack is not open for this account. Offline: say so; a plain scene list is fine, but do not present it as the pack's work.
