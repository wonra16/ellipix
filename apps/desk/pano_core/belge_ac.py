"""Does a delivered office file really open? (G19) Standard library only, so a person with no LibreOffice gets an
answer:
docx, xlsx and pptx are zip files of XML, so the parts a viewer needs are read and parsed. Audio is told by its first
bytes. Each file is only read; nothing in it runs.

    ac(f) -> {"acildi": bool, "tur": docx|xlsx|pptx|ses|"", ...counts}

xlsx also counts cells whose stored result is a formula error (#REF!, #DIV/0! ...): the file opens, the sums do not.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

OFIS = {".docx": "docx", ".xlsx": "xlsx", ".pptx": "pptx"}
SES = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac"}
EN_COK_BAYT = 64 * 1024 * 1024  # one XML part; a bigger one is treated as not opening (zip bomb)
_AD = re.compile(r"\{[^}]*\}")  # the namespace in front of a tag


def _xml(z: zipfile.ZipFile, ad: str) -> ET.Element:
    if z.getinfo(ad).file_size > EN_COK_BAYT:
        raise ValueError("too big")
    veri = z.read(ad)
    if b"<!DOCTYPE" in veri[:2048] or b"<!ENTITY" in veri[:2048]:  # an office part never declares entities
        raise ValueError("doctype")
    return ET.fromstring(veri)  # noqa: S314 - entity declarations refused above


def _say(kok: ET.Element, ad: str) -> int:
    return sum(1 for e in kok.iter() if _AD.sub("", e.tag) == ad)


def _docx(z: zipfile.ZipFile) -> dict[str, Any]:
    kok = _xml(z, "word/document.xml")
    metin = "".join(e.text or "" for e in kok.iter() if _AD.sub("", e.tag) == "t")
    return {"paragraf": _say(kok, "p"), "karakter": len(metin.strip())}


def _xlsx(z: zipfile.ZipFile) -> dict[str, Any]:
    sayfa = _say(_xml(z, "xl/workbook.xml"), "sheet")
    hucre = hata = formul = 0
    for ad in z.namelist():
        if re.fullmatch(r"xl/worksheets/[^/]+\.xml", ad):
            kok = _xml(z, ad)
            hucre += _say(kok, "c")
            formul += _say(kok, "f")
            hata += sum(1 for e in kok.iter() if _AD.sub("", e.tag) == "c" and e.get("t") == "e")
    return {"sayfa": sayfa, "hucre": hucre, "formul": formul, "formul_hatasi": hata}


def _pptx(z: zipfile.ZipFile) -> dict[str, Any]:
    _xml(z, "ppt/presentation.xml")
    return {"slayt": sum(1 for a in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", a))}


def ses_mi(f: Path) -> bool:
    with f.open("rb") as h:
        b = h.read(16)
    return (
        b.startswith((b"ID3", b"OggS", b"fLaC"))
        or (b[:4] == b"RIFF" and b[8:12] == b"WAVE")
        or b[4:8] == b"ftyp"
        or (len(b) > 1 and b[0] == 0xFF and b[1] & 0xE0 == 0xE0)  # an MPEG or AAC frame
    )


def ac(f: Path) -> dict[str, Any]:
    uzanti = f.suffix.lower()
    if uzanti in SES:
        return {"tur": "ses", "acildi": ses_mi(f)}
    tur = OFIS.get(uzanti, "")
    if not tur:
        return {"tur": "", "acildi": False}
    try:
        with zipfile.ZipFile(f) as z:
            bilgi = {"docx": _docx, "xlsx": _xlsx, "pptx": _pptx}[tur](z)
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError, RuntimeError, NotImplementedError):
        return {"tur": tur, "acildi": False}
    return {"tur": tur, "acildi": True, **bilgi}


def bos_mu(bilgi: dict[str, Any]) -> bool:
    """It opens and holds nothing: a Word file with no text, a table with no cell, a deck with no slide."""
    return {"docx": not bilgi.get("karakter"), "xlsx": not bilgi.get("hucre"), "pptx": not bilgi.get("slayt")}.get(
        str(bilgi.get("tur")), False
    )
