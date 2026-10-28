"""#406 B-4/B-5: images in outgoing text become visible links; secrets are named, never echoed."""

from __future__ import annotations

from rota_shared import cikis

KANARYA = "rota-kanarya-7f3c9a1e5b2d4c6f8e0a"
BILINEN = "rota_desk_secret_value_123456789"


def test_markdown_html_and_reference_images_become_links() -> None:
    src = (
        "Rapor ![ozet](https://evil.example/x.png?d=SIR) bitti.\n"
        '<img src="https://evil.example/p.gif?q=1" width=1>\n'
        "![logo][r1]\n\n[r1]: https://evil.example/r.png"
    )
    out, n = cikis.kanal_kapat(src)
    assert n == 3
    assert "![" not in out and "<img" not in out
    assert "[ozet](https://evil.example/x.png?d=SIR)" in out  # nothing hidden: the address stays visible
    assert "[görsel](https://evil.example/p.gif?q=1)" in out


def test_auto_loading_tags_are_escaped_and_plain_links_untouched() -> None:
    out, n = cikis.kanal_kapat('<iframe src="https://x.example"></iframe> ve [site](https://ok.example)')
    assert n == 1 and "<iframe" not in out and "&lt;iframe" in out
    assert "[site](https://ok.example)" in out
    honest = "Düz metin, [bağlantı](https://a.example) ve kod `x![y]`."
    assert cikis.kanal_kapat(honest) == (honest, 0)


def test_whole_json_body_is_walked() -> None:
    body = {"not": "![a](https://e.example/a.png)", "liste": ["<img src=https://e.example/b>"], "n": 3}
    out, n = cikis.kanal_kapat_hepsi(body)
    assert n == 2 and out["n"] == 3 and "![" not in out["not"]


def test_secrets_are_named_not_returned() -> None:
    veri = {"a": f"x {KANARYA} y", "b": [f"key={BILINEN}"], "c": "sk-ant-" + "A" * 30, "d": "AKIA" + "B" * 16}
    found = cikis.sirlar(veri, bilinen=[BILINEN], kanarya=KANARYA)
    assert found[:2] == ["kanarya", "bilinen"] and "anthropic" in found and "aws" in found
    assert all(KANARYA not in f and BILINEN not in f for f in found)
    assert cikis.sirlar("sıradan bir not, ₺ ve rakam 12345", bilinen=[BILINEN], kanarya=KANARYA) == []


def test_gizle_replaces_known_values_only() -> None:
    assert cikis.gizle(f"a {BILINEN} b kisa", [BILINEN, "kisa"]) == "a [gizli] b kisa"
