# Examples · örnekler

## Turkish
- Fails (banned, filler): "Günümüzde yapay zekâ araçları içerik üretiminde önemli bir rol oynamaktadır. Sonuç olarak her ekip bunu denemeli."
- Passes: "Yeni video modeli 8 GB kartta çalışıyor (https://example.org/model, 24 Eki). Lisansı ticari kullanıma açık. Bu hafta 10 dakikalık bir deneme kurulabilir."
- Fails (authority): "Uzmanlara göre pazar bu yıl iki katına çıkacak."
- Passes: "Pazar bu yıl iki katına çıkabilir; tek kaynak bir sektör raporu: https://example.org/rapor"
- Fails (same_start): "Radar buldu. Radar okudu. Radar yazdı."

## English
- Fails (banned, filler, chat): "Great question! In today's fast-paced world, it's important to note that this tool is a game-changer."
- Passes: "The model runs on an 8 GB card (https://example.org/model, 24 Oct). Its license allows commercial use."
- Fails (long_sentence): one sentence over 30 words that strings three ideas together with commas.

## Delivery status
- `yok`: "Looked at 14 sources; nothing today moves your goal. Yesterday's X is still running."
- `erisilemedi`: `"tried_paths": ["public page: 403", "own browser session: login wall"]`, never a bare "could not check".
- `bitmedi`: "First 8 findings are ready; the summary is written when your agent opens."
