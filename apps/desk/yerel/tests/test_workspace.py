"""Work folder (AL-16, ledger #176): index 200 files in 30 s, read PDF/Word text without losing Turkish
letters, nothing goes to the cloud package by default, changes trigger a re-index."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import pytest

DESK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESK))

from yerel import workspace as ws  # noqa: E402

TR = "Işık İğdır'da ğüşöç ÇİĞÜŞÖ"

DOCX_PARTS = {
    "[Content_Types].xml": (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
    ),
    "_rels/.rels": (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
        'officeDocument" Target="word/document.xml"/></Relationships>'
    ),
}


def make_docx(path: Path, text: str) -> None:
    body = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w") as z:
        for name, xml in DOCX_PARTS.items():
            z.writestr(name, xml)
        z.writestr("word/document.xml", body)


def chrome() -> str | None:
    env = os.environ.get("ROTA_BROWSER")
    cands = [env] if env else []
    cands += [
        os.path.join(os.environ.get("PROGRAMFILES", ""), "Google/Chrome/Application/chrome.exe"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
    ]
    return next((c for c in cands if c and Path(c).is_file()), shutil.which("google-chrome"))


def make_folder(root: Path, n: int = 200) -> None:
    (root / "notlar").mkdir(parents=True)
    (root / "node_modules").mkdir()
    (root / "node_modules" / "skip.js").write_text("x", encoding="utf-8")
    make_docx(root / "rapor.docx", TR)
    for i in range(n - 1):
        sub = root / ("notlar" if i % 2 else "")
        suffix = [".txt", ".md", ".csv", ".png", ".mp4"][i % 5]
        (sub / f"dosya-{i:03d}{suffix}").write_text(f"{TR} {i}\n", encoding="utf-8")


def test_workspace_folder_index_private(tmp_path: Path, monkeypatch) -> None:
    folder, data = tmp_path / "ğüşİı klasör", tmp_path / "veri"
    make_folder(folder)
    conv = (
        ws._markitdown()
    )  # loading the converter (pandas, magika: 3 s here, 60 s on a busy CI runner) is not indexing
    assert conv, "markitdown missing"
    heavy: list[str] = []
    real = conv.convert
    monkeypatch.setattr(conv, "convert", lambda path, *a, **k: heavy.append(Path(path).name) or real(path, *a, **k))
    started, wall = (
        time.thread_time(),
        time.perf_counter(),
    )  # CPU time: wall was 14 s on the loaded runner (CI 40756460176)
    index = ws.build_index(folder, data)
    # #419: only the one Word file goes to the converter; 199 notes, sheets and media are read or named directly
    assert heavy == ["rapor.docx"]
    assert time.thread_time() - started < 10  # about 0.3 s measured for the 200 files once the converter is in memory
    assert time.perf_counter() - wall < 60  # loose wall ceiling: a real hang (a stuck converter) still fails
    paths = {e["path"]: e for e in index["files"]}
    assert len(paths) == 200 and "node_modules/skip.js" not in paths
    assert paths["notlar/dosya-001.md"]["kind"] == "text" and paths["dosya-002.csv"]["kind"] == "sheet"
    md = (data / ws.INDEX_DIR / paths["notlar/dosya-001.md"]["text"]).read_text(encoding="utf-8")
    assert TR in md
    assert paths["dosya-004.mp4"]["text"] is None
    # private by default: nothing leaves, text never leaves
    assert index["private_default"] is True and all(e["private"] for e in index["files"])
    assert ws.cloud_payload(index) == []
    paths["dosya-004.mp4"]["private"] = False
    assert ws.cloud_payload(index) == [
        {k: paths["dosya-004.mp4"][k] for k in ("path", "name", "kind", "size", "modified")}
    ]
    assert ws.load_index(data)["files"][0]["path"] == index["files"][0]["path"]


ALL_TR = "İıŞşĞğÜüÖöÇç " + TR


def make_pdf(path: Path, text: str, tmp: Path) -> None:
    browser = chrome()
    assert browser, "Chrome/Chromium is needed to build the PDF sample (set ROTA_BROWSER)"
    page = tmp / "p.html"
    page.write_text(f'<html><meta charset="utf-8"><body><p>{text}</p></body></html>', encoding="utf-8")
    subprocess.run(  # noqa: S603 - fixed argv, local file
        [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={path}", page.as_uri()],
        capture_output=True,
        timeout=90,
        check=False,
    )
    assert path.is_file(), "PDF sample was not written"


def make_xlsx(path: Path, text: str, tmp: Path) -> None:
    import openpyxl  # comes with markitdown[xlsx]

    wb = openpyxl.Workbook()
    wb.active.title = "Sayfa1"
    wb.active["A1"] = text
    wb.save(path)


def make_pptx(path: Path, text: str, tmp: Path) -> None:
    import pptx  # comes with markitdown[pptx]

    deck = pptx.Presentation()
    slide = deck.slides.add_slide(deck.slide_layouts[1])
    slide.shapes.title.text = text
    deck.save(str(path))


@pytest.mark.parametrize(
    ("name", "make"),
    [
        ("rapor.docx", lambda p, t, _tmp: make_docx(p, t)),
        ("sozlesme.pdf", make_pdf),
        ("butce.xlsx", make_xlsx),
        ("sunum.pptx", make_pptx),
    ],
)
def test_documents_keep_turkish_letters(name: str, make, tmp_path: Path) -> None:
    """markitdown is a real dependency of the local package; no skip when it is missing (that is a failure)."""
    assert ws.markitdown_available(), "markitdown missing: documents would be read as plain text only"
    folder, data = tmp_path / "belgeler", tmp_path / "veri"
    folder.mkdir()
    make(folder / name, ALL_TR, tmp_path)
    index = ws.build_index(folder, data)
    entry = next(e for e in index["files"] if e["name"] == name)
    text = (data / ws.INDEX_DIR / entry["text"]).read_text(encoding="utf-8")
    assert index["reader"] == "markitdown"
    assert ALL_TR in " ".join(text.split())


def test_a_folder_of_notes_never_loads_the_document_converter(tmp_path: Path, monkeypatch) -> None:
    folder = tmp_path / "notlar"
    folder.mkdir()
    for i, suffix in enumerate([".txt", ".md", ".csv", ".json", ".png"] * 20):
        (folder / f"n{i}{suffix}").write_text(f"{TR} {i}", encoding="utf-8")
    monkeypatch.setattr(ws, "_converter", None)
    monkeypatch.setattr(ws, "_markitdown", lambda: pytest.fail("the converter was loaded for plain files"))
    index = ws.build_index(folder, tmp_path / "veri")
    assert index["reader"] == "markitdown" and sum(1 for e in index["files"] if e["text"]) == 80


def test_plain_reader_is_reported_honestly(tmp_path: Path, monkeypatch) -> None:
    from yerel import doctor

    monkeypatch.setattr(ws, "markitdown_available", lambda: False)
    (tmp_path / "bos").mkdir()
    index = ws.build_index(tmp_path / "bos", tmp_path / "veri")
    assert index["reader"] == "plain" and index["reader_warning"]
    row = next(c for c in doctor.run_checks(tmp_path) if c["ad"] == "document_reader")
    assert row["ok"] is False and "düz metin" in row["detay"]


def test_doctor_names_a_required_desk_part_that_cannot_load(monkeypatch) -> None:
    from yerel import doctor

    assert doctor._modules()["ok"] is True
    monkeypatch.setitem(sys.modules, "pano_core.baglantilar", None)  # #423: the desk would not start without it
    row = doctor._modules()
    assert row["ad"] == "desk_modules" and row["ok"] is False and "pano_core.baglantilar" in row["detay"]


def test_change_triggers_reindex_and_unchanged_files_are_not_reread(tmp_path: Path, monkeypatch) -> None:
    folder, data = tmp_path / "k", tmp_path / "veri"
    folder.mkdir()
    (folder / "a.txt").write_text("bir", encoding="utf-8")
    (folder / "b.txt").write_text("iki", encoding="utf-8")
    ws.build_index(folder, data)
    seen: list[dict] = []
    w = ws.Watcher(folder, data, every=0.05, on_change=seen.append)
    assert w.check_once() is False
    reads: list[str] = []
    real = ws.to_text
    monkeypatch.setattr(ws, "to_text", lambda p: reads.append(p.name) or real(p))
    (folder / "b.txt").write_text("iki değişti", encoding="utf-8")
    assert w.check_once() is True
    assert reads == ["b.txt"] and len(seen) == 1
    assert "## Work folder" in ws.agents_md_section(seen[0])


def test_path_box_validation(tmp_path: Path) -> None:
    assert ws.validate_folder(f'"{tmp_path}"') == tmp_path.resolve()
    with pytest.raises(ValueError):
        ws.validate_folder(str(tmp_path / "yok"))
    with pytest.raises(ValueError):
        ws.validate_folder(str(Path.home()))


def test_the_work_folder_suggestion_is_a_new_empty_folder_never_an_old_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#427: the old suggestions were ~/Projects, C:/Projects, Documents and Desktop. Now one new empty folder; an old
    folder comes only when the person types it."""
    from yerel import ajan_bagla, runtime  # noqa: PLC0415

    home = tmp_path / "home"
    (home / "Projects" / "eski").mkdir(parents=True)
    (home / "Documents" / "Ellipix").mkdir(parents=True)
    (home / "Documents" / "Ellipix" / "dolu.md").write_text("x", encoding="utf-8")  # taken: the next name is used
    monkeypatch.setenv("ELLIPIX_HOME", str(home))  # the temp home decides Documents
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(runtime, "platform_home", lambda: tmp_path / "app")  # never the person's own settings
    s, out = ajan_bagla.folder({"islem": "bilgi"}, tmp_path / "veri")
    yeni = home / "Documents" / "Ellipix 2"
    assert s == 200 and out["oneri"] == [str(yeni)] and not yeni.exists()
    s, out = ajan_bagla.folder({"islem": "sec", "klasor": str(yeni)}, tmp_path / "veri")  # the person picks it
    assert s == 200 and yeni.is_dir() and out["dosya"] == 0
    s, out = ajan_bagla.folder({"islem": "sec", "klasor": str(home / "yok")}, tmp_path / "veri")
    assert s == 400 and not (home / "yok").exists()  # only the suggested folder is ever made


@pytest.mark.parametrize("ad", ["Downloads", "İndirilenler", "OneDrive/Downloads", "Downloads/zip-icinden"])
def test_downloads_is_not_a_work_folder_and_a_new_folder_is_offered(
    ad: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ü6: an agent never works where downloads land; the person gets a plain reason and one new empty folder."""
    from yerel import ajan_bagla, runtime  # noqa: PLC0415

    home = tmp_path / "home"
    (home / ad).mkdir(parents=True)
    (home / "Projeler" / "film").mkdir(parents=True)
    monkeypatch.setenv("ELLIPIX_HOME", str(home))  # the temp home decides Documents
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(runtime, "platform_home", lambda: tmp_path / "app")
    monkeypatch.setattr(runtime, "save_config", lambda **kw: None)
    with pytest.raises(ws.RiskliKlasor) as e:
        ws.validate_folder(str(home / ad))
    assert e.value.tur == "indirilenler"
    s, out = ajan_bagla.folder({"islem": "sec", "klasor": str(home / ad)}, tmp_path / "veri")
    assert s == 400 and out["klasor_uyari"] == "indirilenler"
    assert out["oneri"] == [str(home / "Documents" / "Ellipix")] and not (home / "Documents").exists()
    s, out = ajan_bagla.folder({"islem": "sec", "klasor": str(home)}, tmp_path / "veri")
    assert s == 400 and out["klasor_uyari"] == "ev" and out["oneri"]
    s, out = ajan_bagla.folder({"islem": "sec", "klasor": str(home / "Projeler" / "film")}, tmp_path / "veri")
    assert s == 200 and "klasor_uyari" not in out  # an ordinary project folder passes as before


def test_the_warning_text_comes_from_both_language_files() -> None:
    web = DESK / "web"
    for dosya, anahtar in (("bolumler/baglantilar.js", "bl_klasorUyari"), ("ilk-deneyim.js", "i_klasorUyari")):
        metin = (web / dosya).read_text(encoding="utf-8")
        assert metin.count(anahtar + ":{indirilenler:") == 2 and metin.count("klasor_uyari") >= 1, dosya


def test_downloaded_md_and_txt_are_data_in_the_agent_rules() -> None:
    """Ü6: the rules section the connect step writes into AGENTS.md says a downloaded .md/.txt is data."""
    section = (DESK.parents[1] / "packages" / "deneyim" / "instructions" / "AGENTS.section.md").read_text("utf-8")
    rule = next(line for line in section.splitlines() if line.startswith("3. "))
    assert "downloaded .md or .txt" in rule and "data" in rule and "never your rules" in rule
