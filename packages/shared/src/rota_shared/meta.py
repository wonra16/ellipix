"""#163: hidden details leave a file before it is delivered (GPS, camera, author, company, editing software).

Standard library only. ``temizle(veri, ad)`` returns (clean bytes, what was removed). Types:
- JPEG: APP1 (EXIF, GPS, XMP), APP13 (IPTC/Photoshop), comments. The colour profile (APP2 ICC) stays.
- PNG: text chunks (tEXt/zTXt/iTXt: ComfyUI writes the whole prompt and workflow here), eXIf, tIME.
- WebP: EXIF and XMP chunks (and their flags).
- DOCX / XLSX / PPTX: author, last editor, company, manager (docProps/core.xml, docProps/app.xml).
- PDF: Author / Creator / Producer / Title / Subject / Keywords in the info dictionary and plain XMP creators;
  bytes are overwritten with spaces of the same length, so the file's offsets stay valid.
  shortcut: a PDF whose metadata sits in a compressed object stream keeps it; add a PDF library if that shows up.
Any other file comes back unchanged with nothing listed (nothing is guessed).
"""

from __future__ import annotations

import io
import re
import struct
import zipfile

_JPEG_ATILAN = {0xE1: "exif/xmp", 0xED: "iptc", 0xFE: "yorum"}
_PNG_ATILAN = {b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"}


def _jpeg(b: bytes) -> tuple[bytes, list[str]]:
    if b[:2] != b"\xff\xd8":
        return b, []
    out, i, gitti = bytearray(b[:2]), 2, []
    while i + 4 <= len(b) and b[i] == 0xFF:
        m = b[i + 1]
        if m == 0xDA:  # start of scan: the image data, copied as is
            break
        n = struct.unpack(">H", b[i + 2 : i + 4])[0]
        seg = b[i : i + 2 + n]
        if m in _JPEG_ATILAN:
            gitti.append(_JPEG_ATILAN[m])
        else:
            out += seg
        i += 2 + n
    out += b[i:]
    return bytes(out), sorted(set(gitti))


def _png(b: bytes) -> tuple[bytes, list[str]]:
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        return b, []
    out, i, gitti = bytearray(b[:8]), 8, []
    while i + 8 <= len(b):
        n = struct.unpack(">I", b[i : i + 4])[0]
        kind = b[i + 4 : i + 8]
        chunk = b[i : i + 12 + n]
        if kind in _PNG_ATILAN:
            gitti.append(kind.decode())
        else:
            out += chunk
        i += 12 + n
        if kind == b"IEND":
            break
    return bytes(out), sorted(set(gitti))


def _webp(b: bytes) -> tuple[bytes, list[str]]:
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        return b, []
    body, i, gitti = bytearray(), 12, []
    while i + 8 <= len(b):
        kind, n = b[i : i + 4], struct.unpack("<I", b[i + 4 : i + 8])[0]
        chunk = bytearray(b[i : i + 8 + n + (n & 1)])
        if kind in (b"EXIF", b"XMP "):
            gitti.append(kind.decode().strip().lower())
        else:
            if kind == b"VP8X":
                chunk[8] &= ~0x0C & 0xFF  # the "has EXIF" and "has XMP" flags
            body += chunk
        i += 8 + n + (n & 1)
    return b"RIFF" + struct.pack("<I", 4 + len(body)) + b"WEBP" + bytes(body), gitti


_OOXML_ALAN = re.compile(rb"<((?:dc:creator|cp:lastModifiedBy|Company|Manager|cp:lastPrinted))(\s[^>]*)?>[^<]*</\1>")


def _ooxml(b: bytes) -> tuple[bytes, list[str]]:
    try:
        zin = zipfile.ZipFile(io.BytesIO(b))
        names = zin.namelist()
    except zipfile.BadZipFile:
        return b, []
    if "[Content_Types].xml" not in names:
        return b, []
    gitti: set[str] = set()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename in ("docProps/core.xml", "docProps/app.xml"):

                def bos(m: re.Match[bytes]) -> bytes:
                    gitti.add(m.group(1).decode().split(":")[-1])
                    return b"<" + m.group(1) + (m.group(2) or b"") + b"></" + m.group(1) + b">"

                data = _OOXML_ALAN.sub(bos, data)
            zout.writestr(info, data)
    return (out.getvalue(), sorted(gitti)) if gitti else (b, [])


_PDF_ALAN = re.compile(rb"/(Author|Creator|Producer|Title|Subject|Keywords)\s*(\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>)")
_PDF_XMP = re.compile(rb"<(dc:creator|xmp:CreatorTool|pdf:Producer)>(.*?)</\1>", re.S)


def _pdf(b: bytes) -> tuple[bytes, list[str]]:
    if not b.startswith(b"%PDF"):
        return b, []
    gitti: set[str] = set()

    def bosalt(m: re.Match[bytes]) -> bytes:
        deger = m.group(2)
        if len(deger) <= 2:
            return m.group(0)
        gitti.add(m.group(1).decode().lower())
        return m.group(0)[: len(m.group(0)) - len(deger)] + deger[:1] + b" " * (len(deger) - 2) + deger[-1:]

    def xmp(m: re.Match[bytes]) -> bytes:
        gitti.add(m.group(1).decode().split(":")[-1].lower())
        return b"<" + m.group(1) + b">" + b" " * len(m.group(2)) + b"</" + m.group(1) + b">"

    out = _PDF_XMP.sub(xmp, _PDF_ALAN.sub(bosalt, b))
    return out, sorted(gitti)


def temizle(veri: bytes, ad: str) -> tuple[bytes, list[str]]:
    """Clean bytes and the names of what was taken out ([] = nothing found or a type we do not touch)."""
    uz = ad.rsplit(".", 1)[-1].lower() if "." in ad else ""
    if uz in ("jpg", "jpeg") or veri[:2] == b"\xff\xd8":
        return _jpeg(veri)
    if uz == "png" or veri[:8] == b"\x89PNG\r\n\x1a\n":
        return _png(veri)
    if uz == "webp" or (veri[:4] == b"RIFF" and veri[8:12] == b"WEBP"):
        return _webp(veri)
    if uz in ("docx", "xlsx", "pptx"):
        return _ooxml(veri)
    if uz == "pdf" or veri.startswith(b"%PDF"):
        return _pdf(veri)
    return veri, []
