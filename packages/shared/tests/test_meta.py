"""#163: author, GPS and prompt details leave the file before delivery; the picture itself stays."""

from __future__ import annotations

import io
import struct
import zipfile
import zlib

from rota_shared import meta


def _seg(marker: int, body: bytes) -> bytes:
    return bytes([0xFF, marker]) + struct.pack(">H", len(body) + 2) + body


def test_jpeg_loses_exif_gps_and_comments_keeps_icc_and_image() -> None:
    icc = _seg(0xE2, b"ICC_PROFILE\x00renk")
    src = (
        b"\xff\xd8"
        + _seg(0xE1, b"Exif\x00\x00GPS 41.0N 29.0E Canon")
        + icc
        + _seg(0xFE, b"yazar: wonra")
        + b"\xff\xda\x00\x02GORUNTU\xff\xd9"
    )
    out, gitti = meta.temizle(src, "foto.jpg")
    assert b"GPS" not in out and b"wonra" not in out and icc in out and out.endswith(b"GORUNTU\xff\xd9")
    assert gitti == ["exif/xmp", "yorum"]


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def test_png_loses_prompt_text_chunks() -> None:
    ihdr = _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    src = (
        b"\x89PNG\r\n\x1a\n"
        + ihdr
        + _chunk(b"tEXt", b"prompt\x00gizli istem")
        + _chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00"))
        + _chunk(b"IEND", b"")
    )
    out, gitti = meta.temizle(src, "x.png")
    assert b"gizli istem" not in out and ihdr in out and gitti == ["tEXt"]


def test_webp_loses_exif_and_its_flag() -> None:
    vp8x = b"VP8X" + struct.pack("<I", 10) + bytes([0x0C]) + b"\x00" * 9
    exif = b"EXIF" + struct.pack("<I", 4) + b"GPS!"
    body = vp8x + exif
    src = b"RIFF" + struct.pack("<I", 4 + len(body)) + b"WEBP" + body
    out, gitti = meta.temizle(src, "x.webp")
    assert b"GPS!" not in out and out[20] == 0 and gitti == ["exif"]
    assert struct.unpack("<I", out[4:8])[0] == len(out) - 8


def test_docx_loses_author_and_company() -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("docProps/core.xml", "<cp><dc:creator>Ayşe Yılmaz</dc:creator><dc:title>Teklif</dc:title></cp>")
        z.writestr("docProps/app.xml", "<Properties><Company>Gizli AŞ</Company></Properties>")
        z.writestr("word/document.xml", "<w>metin</w>")
    out, gitti = meta.temizle(buf.getvalue(), "teklif.docx")
    z = zipfile.ZipFile(io.BytesIO(out))
    core, app = z.read("docProps/core.xml").decode(), z.read("docProps/app.xml").decode()
    assert "Ayşe" not in core and "Teklif" in core and "Gizli" not in app
    assert z.read("word/document.xml") == b"<w>metin</w>" and gitti == ["Company", "creator"]


def test_pdf_info_is_blanked_with_same_length() -> None:
    src = b"%PDF-1.7\n1 0 obj << /Author (Ayse Yilmaz) /Producer (Word) /Count 1 >> endobj\n%%EOF"
    out, gitti = meta.temizle(src, "x.pdf")
    assert len(out) == len(src) and b"Ayse" not in out and b"/Count 1" in out
    assert gitti == ["author", "producer"]


def test_other_files_come_back_untouched() -> None:
    assert meta.temizle(b"duz metin", "not.txt") == (b"duz metin", [])
