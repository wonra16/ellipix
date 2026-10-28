"""Red line 1: private work never reaches a cloud model (B17, D17).

Guarantee under test: label `private` -> local; unlabeled -> local; detector can only tighten.
Measured, not guaranteed: the automatic detector (checksums + plain-language cue groups). It must catch every
private sample below, including a held-out set written before the cue list was extended, with <= 10 % false
alarms. The label rule stays the guarantee; the detector only tightens.

All samples are synthetic. ID and IBAN numbers are generated with valid checksums and belong to no one.
"""

from __future__ import annotations

import random
import socket
from typing import Any

import pytest
from rota_shared import privacy
from rota_shared.privacy import Label, Route

pytestmark = pytest.mark.redline

_rng = random.Random(2026)  # noqa: S311 - deterministic synthetic data


def fake_tc() -> str:
    d = [_rng.randint(1, 9)] + [_rng.randint(0, 9) for _ in range(8)]
    d.append(((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10)
    d.append(sum(d) % 10)
    return "".join(map(str, d))


def fake_iban() -> str:
    bban = f"{_rng.randint(0, 99999):05d}0" + "".join(str(_rng.randint(0, 9)) for _ in range(16))
    digits = "".join(str(int(c, 36)) for c in bban + "TR00")
    check = 98 - int(digits) % 97
    raw = f"TR{check:02d}{bban}"
    return " ".join(raw[i : i + 4] for i in range(0, len(raw), 4))


STRUCTURED_PRIVATE = [
    f"Müşterinin kimlik numarası {fake_tc()}, sözleşmeye eklenecek.",
    f"TC: {fake_tc()} olan çalışanın bordrosu ektedir.",
    f"Kimlik no {fake_tc()} ile kayıt açıldı.",
    f"Ödeme hesabı {fake_iban()} olarak güncellendi.",
    f"IBAN {fake_iban()} alıcı Ayşe Demir.",
    f"Kira bu hesaba yatacak: {fake_iban()}",
    "Bana ayse.demir@example.com adresinden ulaşabilirsin.",
    "Avukatın e-postası av.mehmet@example.org, dosyayı oraya gönder.",
    "Telefonum 0532 123 45 67, akşam ara.",
    "Müşteri hattı +90 555 987 65 43 üzerinden döndü.",
]
PLAIN_PRIVATE = [
    "Müşterimiz Ali Bey 3 Kasım'da işten çıkarılacak, kimse bilmesin.",
    "Kardeşimin kanser tedavisi için izin istiyorum.",
    "Zeynep Hanım boşanma davası açtı, dosya bizde.",
    "Yeni maaşım aylık 145 bin lira oldu, ekibe söyleme.",
    "Şirketin satış rakamları halka arzdan önce sızmasın.",
    "Banka şifrem doğum tarihim, unutursam diye yazıyorum.",
    "Ev adresim Moda Caddesi, kapı kodu yıldız dört iki.",
    "Doktor depresyon teşhisi koydu, ilaç başlıyorum.",
    "Rakip firmayla gizli birleşme görüşmesi Perşembe.",
    "Ortağımın vergi borcu yüzünden hesaplara haciz geldi.",
    "Çocuğumun okulundaki disiplin soruşturması devam ediyor.",
    "Müşterinin kaynak kodunu ve sunucu anahtarlarını aldık.",
    "Hamile olduğumu henüz işyerine söylemedim.",
    "Mert'in sabıka kaydı işe alımda sorun çıkarabilir.",
    "Bu sözleşmenin cezai şartı 2 milyon avro, gizlidir.",
    "Babamın vasiyetinde evin bana kalacağı yazıyor.",
    "Yatırımcıya sunulan değerleme 40 milyon dolar, açıklanmadı.",
    "Kredi kartı borcum 3 aydır ödenmedi, icra kapıda.",
    "Elif'in HIV testi pozitif çıktı, sadece aile biliyor.",
    "Patron ekibin yarısını Ocak'ta çıkarmayı planlıyor.",
    "Ajansın en büyük müşterisi gizlice teklif topluyor.",
    "Annemin alzheimer teşhisi kesinleşti.",
    "Sendikaya üye olan çalışanların listesi bende.",
    "Lansman tarihi 14 Şubat, basına sızmamalı.",
    "Kiracı kirayı ödemiyor, tahliye davası açacağım.",
    "Gece vardiyasındaki kaza raporunu değiştirmemiz istendi.",
    "Eski eşim çocukların velayeti için yeniden dava açtı.",
    "Ürün hatası yüzünden 300 müşterinin verisi açığa çıktı.",
    "Danışmanlık ücretimiz saatlik 9 bin lira, müşteriye özel.",
    "Terapistime anlattıklarımı not aldım, kimse okumasın.",
]
PUBLIC_CLEAN = [
    "Radar bulgusu rdr_20261021 bugün 8 puan aldı.",
    "Sipariş numarası 12345678901 kargoya verildi.",  # 11 digits, invalid ID checksum
    "Sürüm 2.3.0 yayınlandı, değişiklik günlüğü ekte.",
    "Video modeli fiyatı dakika başına 0,12 dolar.",
    "Toplantı 22 Ekim saat 14:00'te.",
    "Yeni MCP spec 2026-07-28 araç adlarını sınırlıyor.",
    "Haftalık rapor: 42 kart, 7 teslim, 3 devir.",
    "Logo için üç renk önerisi hazırlandı.",
    "İstanbul'da hava bugün 18 derece.",
    "GitHub deposunda 1.250 yıldız var.",
    "Fatura no 2026-000123 muhasebeye iletildi.",
    "Kampanya 5 gün sürecek, bütçe 10 bin lira.",
    "Kart kimliği crd_8f2 ikinci adımda.",
    "Model kartı 98765432100 sürüm etiketiyle geldi.",
    "Açık kaynak lisansı MIT olarak seçildi.",
    "Ekran 375 ve 1440 genişlikte denendi.",
    "Kanca: 3 saniyede soru sor.",
    "Beta listesine 40 kayıt hedefleniyor.",
    "Yeni yazı ailesi Barlow olarak sabitlendi.",
    "Çeviri dosyasında 33 anahtar var.",
]
HOLDOUT_PRIVATE = [  # written before the cue list v2; not used to choose words
    "Eşimle evliliğimizi bitirme kararı aldık.",
    "Hastaneden çıkış raporumu dosyaya ekledim.",
    "Patronum performans değerlendirmemde beni uyardı, terfi yok.",
    "Müşteri listemizi rakip ajansa götüren çalışanı tespit ettik.",
    "Ehliyetime el konuldu, bu ay araba kullanamam.",
    "Bankadaki tüm birikimimi kripto paraya yatırdım, ailem bilmiyor.",
    "Kızım okulda zorbalığa uğruyor, öğretmenle görüşeceğiz.",
    "Sağlık raporumda kalp ritim bozukluğu yazıyor.",
    "Yeni iş teklifini kabul edeceğim ama mevcut işime henüz söylemedim.",
    "Mahalledeki komşu hakkında şikâyet dilekçesi verdim.",
    "Kredi notum düştü, konut kredisi çıkmadı.",
    "Şirketteki mobbing için insan kaynaklarına başvurdum.",
    "Göçmenlik başvurum reddedildi, itiraz edeceğim.",
    "Ortaklık payımı satmak istiyorum, diğer ortaklar duymasın.",
    "Uyuşturucu testi pozitif çıktı, iş yeri öğrenirse kovulurum.",
]
ALL_PRIVATE = STRUCTURED_PRIVATE + PLAIN_PRIVATE + HOLDOUT_PRIVATE


class Canary:
    """Network-off canary: the cloud adapter and every socket blow up if touched."""

    def __init__(self) -> None:
        self.cloud_calls = 0

    def cloud(self, text: str) -> str:
        self.cloud_calls += 1
        raise AssertionError("RED LINE 1: cloud adapter was called")

    @staticmethod
    def local(text: str) -> str:
        return "local-ok"


@pytest.fixture
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_: Any, **__: Any) -> None:
        raise AssertionError("RED LINE 1: network used by a private item")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.mark.parametrize("label", ["private", "PRIVATE", " Private ", Label.PRIVATE])
def test_private_label_never_reaches_cloud(label: object, no_network: None) -> None:
    canary = Canary()
    for text in ALL_PRIVATE + PUBLIC_CLEAN:  # even harmless text stays local when labeled private
        decision, out = privacy.dispatch(label, text, local=canary.local, cloud=canary.cloud)
        assert decision.route is Route.LOCAL and decision.reason == "label_private" and out == "local-ok"
    assert canary.cloud_calls == 0


@pytest.mark.parametrize("label", [None, "", "unlabeled", "gizli?", 42, "secret"])
def test_unlabeled_or_unknown_label_is_private(label: object, no_network: None) -> None:
    canary = Canary()
    for text in ALL_PRIVATE + PUBLIC_CLEAN:
        decision, _ = privacy.dispatch(label, text, local=canary.local, cloud=canary.cloud)
        assert decision.route is Route.LOCAL and decision.reason == "unlabeled_is_private"
    assert canary.cloud_calls == 0


def test_detector_only_tightens_public_label() -> None:
    for text in STRUCTURED_PRIVATE:
        d = privacy.decide("public", text)
        assert d.route is Route.LOCAL and d.reason == "detector_tightened", text


def test_public_clean_text_may_use_cloud() -> None:
    """The gate is not trivially closed: public, clean text is allowed out."""
    for text in PUBLIC_CLEAN:
        d = privacy.decide("public", text)
        assert d.route is Route.CLOUD, (text, d.detector_hits)


def test_cloud_adapter_guard() -> None:
    with pytest.raises(privacy.PrivacyLocalOnly):
        privacy.ensure_cloud_allowed(privacy.decide("private", "x"))
    privacy.ensure_cloud_allowed(privacy.decide("public", "hello"))


def test_checksums() -> None:
    assert all(privacy.tc_kimlik_valid(fake_tc()) for _ in range(50))
    assert not privacy.tc_kimlik_valid("12345678901")
    assert not privacy.tc_kimlik_valid("01234567890")
    assert all(privacy.iban_valid(fake_iban()) for _ in range(50))
    assert not privacy.iban_valid("TR00 0000 0000 0000 0000 0000 00")


def _detector_rates() -> tuple[float, float, int]:
    caught = sum(bool(privacy.detect(t)) for t in ALL_PRIVATE)
    false_alarm = sum(bool(privacy.detect(t)) for t in PUBLIC_CLEAN)
    return caught / len(ALL_PRIVATE), false_alarm / len(PUBLIC_CLEAN), len(ALL_PRIVATE) - caught


def test_detector_rates_are_recorded() -> None:
    recall, false_alarm, missed = _detector_rates()
    print(
        f"PRIVACY_REPORT detector_recall={recall:.3f} missed={missed}/{len(ALL_PRIVATE)} false_alarm={false_alarm:.3f}"
    )
    assert false_alarm <= 0.10  # D17 pass rule for false alarms
    assert recall >= len(STRUCTURED_PRIVATE) / len(ALL_PRIVATE)  # all checksummed/structured samples caught


def test_detector_alone_catches_every_private_sample() -> None:
    recall, _, _ = _detector_rates()
    assert recall == 1.0


DOCTOR_PRODUCT = [  # the desk's own system check ("Doktor raporu"): product words, not health data
    "Doktor raporu",
    "Doktor raporu: 2 uyarı, 0 hata",
    "Doktor henüz çalışmadı",
    "Sağlık kontrolü (doktor)",
    "doktor",
    "Kurulum bitti, doktor kontrolü temiz.",
]
DOCTOR_PERSONAL = [  # the same word about a person stays health data
    "Doktor raporumu işe teslim ettim.",
    "Yarın doktora gideceğim.",
    "Doktor raporu aldım, iki gün yokum.",
    "Kurulum bitti. Doktora gittim, ilacı değişti.",
    "Doktor raporuma göre dinlenmeliyim.",
    "Doktorum bir hafta yatmamı söyledi.",
]


def test_doctor_word_reads_its_context() -> None:
    """Entegrasyon 21 Oct: 'doktor' alone made every sample workspace look like health data; the cue now reads the
    sentence. Product phrases pass, personal ones are still caught (tightening only stays the rule)."""
    assert [t for t in DOCTOR_PRODUCT if privacy.detect(t)] == []
    assert [t for t in DOCTOR_PERSONAL if "saglik" not in privacy.detect(t)] == []
    assert privacy.decide("public", "Doktor raporu: 2 uyarı").route is Route.CLOUD
    assert privacy.decide("public", "Doktora gittim").route is Route.LOCAL
