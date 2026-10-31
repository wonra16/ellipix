"""One Production Job contract for voice, image and video services (#386 sec. 2.4, #384 shared door).

start -> wait / poll (progress 0-100) -> result file under <workspace>/ciktilar/uretim/ -> card evidence item and a
trace line. Every service is an adapter with the same three calls (tahmin, baslat, durum); the first two are
ElevenLabs (text to speech, answers at once) and ComfyUI (queue a workflow, poll its history), then Gemini, OpenAI,
an OpenAI-compatible address and fal. Tomorrow's service is one more adapter; the card and the canvas do not change.

An agent may name a slot (image, video, ...) instead of a service: the person's chain decides who runs it, and a broken
service hands the same request to the next one (uretici_yuvalari.py, #500).

Rules on our own door, never the agent's word:
- the connection's permission profile must allow it: a paid service needs "harca", a free one "yaz";
- a card with a draft step (taslak_kapisi, U3) runs no paid job until the person approves the draft;
- an agent must hold the card, and the card's approved plan (or recipe) must name this connection with an access that
  covers the job (a paid job needs "send"; "read" never spends);
- a paid connection with no money cap: every paid job needs the person's own yes on Today (one yes = one job);
- the token cap stops new work (harcama.kontrol); the connection's money cap stops a job that would pass it, and a
  job whose price is unknown when a cap is set (the person enters the unit price, so we never guess money).
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from rota_shared import model_istemci

from pano_core import guvenlik, mcp_agi, uretici_yuvalari
from pano_core.kart import (
    Hata,
    _aktif_kira,
    baglanti_adi,
    degistir,
    gizli_kimlikler,
    insan,
    insan_sart,
    kart_bul,
    kilitsiz,
    m,
    metin,
    oku,
    olay,
    sha256_json,
    yeni_id,
    zaman,
    zarf,
)

KAYIT = "uretim_isleri"
DURUMLAR = ("calisiyor", "bitti", "hata")
EN_BUYUK = 200 * 1024 * 1024  # a result file larger than this is refused (a video job stays under it)
SURE = 300  # an image service answers in the same request and may think for minutes
TAM_BOY = 1024  # a browser download below this long side is the small preview, not the file
TARAYICI_SURE = 3600  # a browser job with no file by then has failed: an agent that left never holds the chain
REF_EN_COK, REF_EN_BUYUK = 10, 20 * 1024 * 1024  # reference images of one job, and the size of each
ONIZLEME_EN_BUYUK = 8 * 1024 * 1024  # the producers page shows a picture up to this inline
RESIM = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
ORANLAR = ("1:1", "3:2", "2:3", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9")
MEDYA = re.compile(r"\.(png|jpe?g|webp|gif|mp4|webm|mov|mp3|wav|ogg|flac|glb|gltf|obj|fbx)$", re.I)

# (method, url, headers, body) -> (status, headers, bytes). Tests swap this for an offline fake; no real paid call.
Tasima = Callable[[str, str, dict[str, str], bytes | None], tuple[int, dict[str, str], bytes]]


def _http(method: str, url: str, headers: dict[str, str], body: bytes | None) -> tuple[int, dict[str, str], bytes]:
    req = urllib.request.Request(url, data=body, headers=headers, method=method)  # noqa: S310 - http(s) checked at add
    try:
        with urllib.request.urlopen(req, timeout=SURE) as r:  # noqa: S310
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read(EN_BUYUK + 1)
    except urllib.error.HTTPError as e:
        return e.code, {}, e.read(4000)
    except OSError as e:
        return 0, {}, str(e).encode()[:300]


TASIMA: Tasima = _http


def _anahtar(bid: str) -> str:
    from pano_core import ajanlar  # noqa: PLC0415

    try:
        return ajanlar.anahtarlik().get_password(ajanlar.SERVICE, bid) or ""
    except ajanlar.AnahtarlikYok:
        return ""


def _yerel(x: dict[str, Any]) -> bool:
    """The job stays on this computer: a local service on a loopback address (a brought one is judged by getir)."""
    kat = mcp_agi.KATALOG[x["katalog"]]
    host = urllib.parse.urlparse(str(x.get("uc") or "")).hostname
    if kat.get("yerel"):
        return not x.get("uc") or host in uretici_yuvalari.LOOPBACK
    return bool(kat.get("uc_ister")) and host in uretici_yuvalari.LOOPBACK


def _ucretli(x: dict[str, Any]) -> bool:
    """A compatible address on this computer costs nothing; every other paid service is paid whatever its plan is."""
    kat = mcp_agi.KATALOG[x["katalog"]]
    return bool(kat["ucretli"]) and not (kat.get("uc_ister") and _yerel(x))


def _istek(g: dict[str, Any]) -> dict[str, Any]:
    """The one request every model adapter takes: each adapter says it in its own service's words."""
    prompt = str(g.get("prompt") or g.get("text") or "").strip()
    if not 1 <= len(prompt) <= 8000:
        raise Hata("INVALID_INPUT", "input.prompt must be 1..8000 characters.", field="input")
    oran = str(g.get("aspect_ratio") or "")
    if oran and oran not in ORANLAR:
        raise Hata("INVALID_INPUT", f"input.aspect_ratio must be one of {', '.join(ORANLAR)}.", field="input")
    return {
        "prompt": prompt,
        "oran": oran,
        "negatif": str(g.get("negative") or "").strip()[:1000],
        "referanslar": list(g.get("referanslar") or []),
    }


def _kacin(g: dict[str, Any]) -> str:
    """A service with no separate field for what to leave out reads it at the end of the prompt."""
    return g["prompt"] + (f"\n\nAvoid: {g['negatif']}" if g["negatif"] else "")


def _uzanti(mime: str, url: str = "") -> str:
    tur = mime.split(";")[0].strip().lower()
    alt = {"image/jpeg": "jpg", "audio/mpeg": "mp3", "video/quicktime": "mov", "model/gltf-binary": "glb"}.get(tur)
    if alt:
        return alt
    if tur.split("/")[0] in ("image", "video", "audio") and tur.split("/")[-1].isalnum():
        return tur.split("/")[-1][:8]
    g = MEDYA.search(urllib.parse.urlparse(url).path)
    return g.group(1).lower() if g else "bin"


def _guvenli_adres(url: str) -> bool:
    """A file address a service hands us: https, or http on this computer; never link-local or a metadata address."""
    p = urllib.parse.urlparse(url)
    if p.scheme != "https" and not (p.scheme == "http" and p.hostname in uretici_yuvalari.LOOPBACK):
        return False
    try:
        model_istemci.adres_kapisi(url)
    except ValueError:
        return False
    return True


def _indir(url: str) -> dict[str, Any]:
    if not _guvenli_adres(url):
        return {"durum": "hata", "hata": "The service gave a file address we do not fetch."}
    st, h, blob = TASIMA("GET", url, {}, None)
    if st != 200 or not blob:
        return {"durum": "hata", "hata": f"The result file answered {st}"}
    return {"durum": "bitti", "ilerleme": 100, "dosya": blob, "uzanti": _uzanti(h.get("content-type", ""), url)}


def _json(data: bytes) -> dict[str, Any]:
    try:
        d = json.loads(data or b"{}")
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def _red(neden: str) -> dict[str, Any]:
    """The service refused this request: the person hears why and chooses; the next service is not tried on it."""
    return {
        "durum": "hata",
        "red": True,
        "hata": "The service refused this request.",
        "red_neden": {"untrusted_text": neden[:300], "source": "service"},
    }


def _coz(b64: str, uzanti: str) -> dict[str, Any]:
    try:
        blob = base64.b64decode(b64, validate=False)
    except (binascii.Error, ValueError):
        return {"durum": "hata", "hata": "The service sent a broken file."}
    if not blob:
        return {"durum": "hata", "hata": "The service sent an empty file."}
    return {"durum": "bitti", "ilerleme": 100, "dosya": blob, "uzanti": uzanti}


def _anahtar_sart(x: dict[str, Any]) -> str:
    key = _anahtar(x["id"])
    if not key:
        raise Hata("INVALID_INPUT", "This connection has no key; add it in Connections.", field="baglanti")
    return key


# ---------------------------------------------------------------- adapters
class ElevenLabs:
    """POST /v1/text-to-speech/{voice_id}: the audio comes back in the answer, so the job finishes at start."""

    taban = "https://api.elevenlabs.io"

    @staticmethod
    def girdi(g: dict[str, Any]) -> dict[str, Any]:
        text = str(g.get("text") or g.get("prompt") or "").strip()
        voice = str(g.get("voice_id") or "")
        if not 1 <= len(text) <= 5000:
            raise Hata("INVALID_INPUT", "input.text must be 1..5000 characters.", field="input")
        if not re.fullmatch(r"[A-Za-z0-9]{8,40}", voice):
            raise Hata("INVALID_INPUT", "input.voice_id must be an ElevenLabs voice id.", field="input")
        return {"text": text, "voice_id": voice, "model_id": str(g.get("model_id") or "eleven_multilingual_v2")[:60]}

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return len(g["text"]) / 1000  # the price unit: 1000 characters

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        key = _anahtar_sart(x)
        url = f"{cls.taban}/v1/text-to-speech/{urllib.parse.quote(g['voice_id'])}?output_format=mp3_44100_128"
        body = json.dumps({"text": g["text"], "model_id": g["model_id"]}).encode()
        st, _, data = TASIMA("POST", url, {"xi-api-key": key, "Content-Type": "application/json"}, body)
        if st != 200 or not data:
            return {"durum": "hata", "hata": f"ElevenLabs answered {st}"}
        return {"durum": "bitti", "ilerleme": 100, "dosya": data, "uzanti": "mp3"}

    @staticmethod
    def durum(x: dict[str, Any], ref: str) -> dict[str, Any]:
        return {"durum": "hata", "hata": "nothing to poll"}  # never reached: the job ends at start


class ComfyUI:
    """POST /prompt (an API-format workflow) -> prompt_id; GET /history/{id} until outputs; GET /view for the file.
    A slot request has only words: a plain text-to-image graph on the first checkpoint this ComfyUI has.
    shortcut: references do not reach this default graph, upgrade with the person's own saved workflow per slot."""

    @staticmethod
    def girdi(g: dict[str, Any]) -> dict[str, Any]:
        wf = g.get("workflow")
        if wf is None and g.get("prompt"):
            return _istek(g)
        if not isinstance(wf, dict) or not wf or len(json.dumps(wf)) > 200_000:
            raise Hata(
                "INVALID_INPUT", "input.workflow must be a ComfyUI API-format workflow (an object).", field="input"
            )
        return {"workflow": wf}

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return 1.0  # one job

    @staticmethod
    def _uc(x: dict[str, Any]) -> str:
        return str(x.get("uc") or "http://127.0.0.1:8188").rstrip("/")

    @classmethod
    def _graf(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any] | None:
        st, _, data = TASIMA("GET", cls._uc(x) + "/object_info/CheckpointLoaderSimple", {}, None)
        try:
            ad = _json(data)["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0][0] if st == 200 else ""
        except (KeyError, IndexError, TypeError):
            ad = ""
        if not ad:
            return None
        a, b = (int(v) for v in (g["oran"] or "1:1").split(":"))
        w, h = (1024, round(1024 * b / a / 8) * 8) if a >= b else (round(1024 * a / b / 8) * 8, 1024)
        return {
            "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ad}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": g["prompt"], "clip": ["1", 1]}},
            "3": {"class_type": "CLIPTextEncode", "inputs": {"text": g["negatif"], "clip": ["1", 1]}},
            "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
            "5": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": secrets.randbelow(2**32),
                    "steps": 25,
                    "cfg": 7.0,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0,
                    "model": ["1", 0],
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "latent_image": ["4", 0],
                },
            },
            "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
            "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": "ellipix"}},
        }

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        wf = g.get("workflow") or cls._graf(x, g)
        if not wf:
            return {"durum": "hata", "hata": "ComfyUI has no checkpoint for a plain image job."}
        body = json.dumps({"prompt": wf, "client_id": "ellipix"}).encode()
        st, _, data = TASIMA("POST", cls._uc(x) + "/prompt", {"Content-Type": "application/json"}, body)
        try:
            pid = str(json.loads(data or b"{}").get("prompt_id") or "")
        except ValueError:
            pid = ""
        if st != 200 or not pid:
            return {"durum": "hata", "hata": f"ComfyUI answered {st}"}
        return {"durum": "calisiyor", "ilerleme": 0, "ref": pid}

    @classmethod
    def durum(cls, x: dict[str, Any], ref: str) -> dict[str, Any]:
        uc = cls._uc(x)
        st, _, data = TASIMA("GET", f"{uc}/history/{urllib.parse.quote(ref)}", {}, None)
        try:
            h = (json.loads(data or b"{}") or {}).get(ref) if st == 200 else None
        except ValueError:
            h = None
        if not h:  # still queued or running: say where it stands
            st, _, data = TASIMA("GET", f"{uc}/queue", {}, None)
            try:
                q = json.loads(data or b"{}")
            except ValueError:
                q = {}
            calisan = any(ref in json.dumps(i) for i in q.get("queue_running") or [])
            return {"durum": "calisiyor", "ilerleme": 50 if calisan else 5}
        if (h.get("status") or {}).get("status_str") == "error":
            return {"durum": "hata", "hata": "ComfyUI reported an error"}
        for out in (h.get("outputs") or {}).values():
            for kind in ("images", "gifs", "videos"):
                for f in out.get(kind) or []:
                    q = urllib.parse.urlencode(
                        {
                            "filename": f.get("filename", ""),
                            "subfolder": f.get("subfolder", ""),
                            "type": f.get("type", "output"),
                        }
                    )
                    st, _, blob = TASIMA("GET", f"{uc}/view?{q}", {}, None)
                    if st == 200 and blob:
                        ext = os.path.splitext(str(f.get("filename", "")))[1].lstrip(".").lower() or "png"
                        return {"durum": "bitti", "ilerleme": 100, "dosya": blob, "uzanti": ext[:8]}
        return {"durum": "hata", "hata": "ComfyUI finished without an output file"}


class Gemini:
    """POST /v1beta/interactions with an image response_format (ai.google.dev, read 31 Oct): model_output steps carry
    image blocks. Blocking has no documented shape, so a finished answer with words and no image counts as a refusal."""

    taban = "https://generativelanguage.googleapis.com"
    model = "gemini-nano-banana-2.1"
    girdi = staticmethod(_istek)

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return 1.0

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        key = _anahtar_sart(x)
        parca: list[dict[str, Any]] = [{"type": "text", "text": _kacin(g)}]
        parca += [{"type": "image", "mime_type": r["mime"], "data": r["b64"]} for r in g["referanslar"]]
        bicim = {"type": "image", **({"aspect_ratio": g["oran"]} if g["oran"] else {})}
        body = {"model": x.get("model") or cls.model, "input": parca, "response_format": bicim}
        url = str(x.get("uc") or cls.taban).rstrip("/") + "/v1beta/interactions"
        hdr = {"x-goog-api-key": key, "Content-Type": "application/json"}
        st, _, data = TASIMA("POST", url, hdr, json.dumps(body).encode())
        d = _json(data)
        hatalar = d.get("errors") or ([d["error"]] if isinstance(d.get("error"), dict) else [])
        neden = " ".join(str(e.get("message") or "") for e in hatalar if isinstance(e, dict))
        if re.search(r"safety|blocked|prohibited", neden, re.I):
            return _red(neden)
        if st != 200 or d.get("status") == "failed":
            return {"durum": "hata", "hata": f"Gemini answered {st}"}
        yazi = ""
        for adim in d.get("steps") or []:
            if not isinstance(adim, dict) or adim.get("type") != "model_output":
                continue
            for c in adim.get("content") or []:
                if isinstance(c, dict) and c.get("type") == "image" and c.get("data"):
                    return _coz(str(c["data"]), _uzanti(str(c.get("mime_type") or "image/png")))
                if isinstance(c, dict) and c.get("type") == "image" and c.get("uri"):
                    return _indir(str(c["uri"]))
                if isinstance(c, dict) and c.get("type") == "text":
                    yazi += str(c.get("text") or "")
        return _red(yazi) if yazi else {"durum": "hata", "hata": "Gemini finished without an image."}

    @staticmethod
    def durum(x: dict[str, Any], ref: str) -> dict[str, Any]:
        return {"durum": "hata", "hata": "nothing to poll"}  # never reached: the job ends at start


class OpenAIGorsel:
    """POST /v1/images/generations; with references POST /v1/images/edits, multipart, one image[] part each
    (developers.openai.com, read 31 Oct). The file comes back as data[0].b64_json."""

    taban = "https://api.openai.com"
    model = "gpt-image-2.5-flare"
    girdi = staticmethod(_istek)
    # width x height for each ratio: multiples of 16 inside the size rules the guide lists
    BOYUT = {
        "1:1": "1024x1024",
        "3:2": "1536x1024",
        "2:3": "1024x1536",
        "16:9": "1536x864",
        "9:16": "864x1536",
        "4:3": "1280x960",
        "3:4": "960x1280",
        "5:4": "1280x1024",
        "4:5": "1024x1280",
        "21:9": "1680x720",
    }

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return 1.0

    @classmethod
    def _kok(cls, x: dict[str, Any]) -> str:
        return str(x.get("uc") or cls.taban).rstrip("/") + "/v1"

    @classmethod
    def _yetki(cls, x: dict[str, Any]) -> dict[str, str]:
        return {"Authorization": f"Bearer {_anahtar_sart(x)}"}

    @classmethod
    def _model(cls, x: dict[str, Any]) -> str:
        return str(x.get("model") or cls.model)

    @classmethod
    def _boyut(cls, oran: str) -> str:
        return cls.BOYUT.get(oran, "")

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        hdr, boyut = cls._yetki(x), cls._boyut(g["oran"])
        alan = {"model": cls._model(x), "prompt": _kacin(g), **({"size": boyut} if boyut else {})}
        if g["referanslar"]:
            sinir = "ellipix" + secrets.token_hex(12)
            parca = [
                f'--{sinir}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
                for k, v in alan.items()
            ]
            for i, r in enumerate(g["referanslar"]):
                ad = f"ref{i}.{_uzanti(r['mime'])}"
                bas = (
                    f'--{sinir}\r\nContent-Disposition: form-data; name="image[]"; filename="{ad}"\r\n'
                    f"Content-Type: {r['mime']}\r\n\r\n"
                )
                parca.append(bas.encode() + base64.b64decode(r["b64"]) + b"\r\n")
            body = b"".join(parca) + f"--{sinir}--\r\n".encode()
            hdr["Content-Type"] = f"multipart/form-data; boundary={sinir}"
            st, _, data = TASIMA("POST", cls._kok(x) + "/images/edits", hdr, body)
        else:
            hdr["Content-Type"] = "application/json"
            st, _, data = TASIMA("POST", cls._kok(x) + "/images/generations", hdr, json.dumps(alan).encode())
        d = _json(data)
        hata = d.get("error") if isinstance(d.get("error"), dict) else {}
        if hata.get("code") in ("moderation_blocked", "content_policy_violation"):
            return _red(str(hata.get("message") or hata.get("code")))
        rows = d.get("data")
        ilk = rows[0] if st == 200 and isinstance(rows, list) and rows and isinstance(rows[0], dict) else {}
        if ilk.get("b64_json"):
            return _coz(str(ilk["b64_json"]), "png")
        if ilk.get("url"):
            return _indir(str(ilk["url"]))
        return {"durum": "hata", "hata": f"The image service answered {st} without a file."}

    @staticmethod
    def durum(x: dict[str, Any], ref: str) -> dict[str, Any]:
        return {"durum": "hata", "hata": "nothing to poll"}  # never reached: the job ends at start


class Uyumlu(OpenAIGorsel):
    """Any address that speaks the same images route (a local server, a resale service): the person gives the address
    and the model; a key only when it asks for one; only the three sizes every such server knows."""

    @classmethod
    def _kok(cls, x: dict[str, Any]) -> str:
        uc = str(x.get("uc") or "").rstrip("/")
        if not uc:
            raise Hata("INVALID_INPUT", "This connection has no address.", field="baglanti")
        return uc if re.search(r"/v\d+$", uc) else uc + "/v1"

    @classmethod
    def _yetki(cls, x: dict[str, Any]) -> dict[str, str]:
        key = _anahtar(x["id"])
        return {"Authorization": f"Bearer {key}"} if key else {}

    @classmethod
    def _model(cls, x: dict[str, Any]) -> str:
        return str(x.get("model") or "")

    @classmethod
    def _boyut(cls, oran: str) -> str:
        return cls.BOYUT.get(oran, "") if oran in ("1:1", "3:2", "2:3") else ""


def _dosya_adresi(d: dict[str, Any]) -> str:
    """The first file a model's answer names (video, image, audio or model; one object or a list of them)."""
    for alan in ("video", "videos", "image", "images", "audio", "audio_file", "model_mesh", "output"):
        v = d.get(alan)
        v = v[0] if isinstance(v, list) and v else v
        if isinstance(v, dict) and v.get("url"):
            return str(v["url"])
        if isinstance(v, str) and v.startswith("http"):
            return v
    return ""


class Fal:
    """POST queue.fal.run/{model} -> request_id, status_url, response_url; GET status until COMPLETED; GET the result
    (fal.ai/docs, read 31 Oct). The person names the model; each model has its own output: the first file is taken."""

    taban = "https://queue.fal.run"
    girdi = staticmethod(_istek)

    @staticmethod
    def birim(g: dict[str, Any]) -> float:
        return 1.0

    @classmethod
    def _uc(cls, x: dict[str, Any]) -> str:
        return str(x.get("uc") or cls.taban).rstrip("/")

    @classmethod
    def baslat(cls, x: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
        key, model = _anahtar_sart(x), str(x.get("model") or "")
        if not model:
            raise Hata("INVALID_INPUT", "This connection has no model.", field="baglanti")
        alan: dict[str, Any] = {"prompt": g["prompt"]}
        if g["negatif"]:
            alan["negative_prompt"] = g["negatif"]
        if g["oran"]:
            alan["aspect_ratio"] = g["oran"]
        if g["referanslar"]:
            uri = [f"data:{r['mime']};base64,{r['b64']}" for r in g["referanslar"]]
            alan.update(image_url=uri[0], image_urls=uri)
        hdr = {"Authorization": f"Key {key}", "Content-Type": "application/json"}
        url = f"{cls._uc(x)}/{urllib.parse.quote(model)}"
        st, _, data = TASIMA("POST", url, hdr, json.dumps(alan).encode())
        d = _json(data)
        if st not in (200, 201, 202) or not d.get("status_url") or not d.get("response_url"):
            return {"durum": "hata", "hata": f"fal answered {st}"}
        ref = json.dumps({"s": d["status_url"], "r": d["response_url"]})
        return {"durum": "calisiyor", "ilerleme": 0, "ref": ref}

    @classmethod
    def durum(cls, x: dict[str, Any], ref: str) -> dict[str, Any]:
        key = _anahtar_sart(x)
        try:
            u = json.loads(ref)
        except ValueError:
            return {"durum": "hata", "hata": "This job's address is lost."}
        kok = urllib.parse.urlparse(cls._uc(x)).netloc
        if any(urllib.parse.urlparse(str(v)).netloc != kok for v in u.values()):  # the key only goes to its own service
            return {"durum": "hata", "hata": "The service moved this job to another address."}
        hdr = {"Authorization": f"Key {key}"}
        st, _, data = TASIMA("GET", str(u["s"]), hdr, None)
        d = _json(data)
        if st not in (200, 202):
            return {"durum": "hata", "hata": f"fal answered {st}"}
        if d.get("status") != "COMPLETED":
            return {"durum": "calisiyor", "ilerleme": 50 if d.get("status") == "IN_PROGRESS" else 5}
        if d.get("error"):
            if "content_policy" in str(d.get("error_type")):
                return _red(str(d["error"]))
            return {"durum": "hata", "hata": "fal reported an error"}
        st, _, data = TASIMA("GET", str(u["r"]), hdr, None)
        url = _dosya_adresi(_json(data))
        return _indir(url) if st == 200 and url else {"durum": "hata", "hata": "fal finished without a file."}


ADAPTORLER: dict[str, Any] = {
    "elevenlabs": ElevenLabs,
    "comfyui": ComfyUI,
    "gemini": Gemini,
    "openai_gorsel": OpenAIGorsel,
    "uyumlu_gorsel": Uyumlu,
    "fal": Fal,
}
# ucretli: an API key bills its own account; Google's price page lists no free tier for its image models (read 31 Oct),
# so a person's free allowance is the browser path (#502), never assumed here.
mcp_agi.KATALOG.update(
    {
        "gemini": {"ad": "Google Gemini", "yetenek": ("gorsel",), "ucretli": True, "uretim": True},
        "openai_gorsel": {"ad": "OpenAI", "yetenek": ("gorsel",), "ucretli": True, "uretim": True},
        "uyumlu_gorsel": {
            "ad": "OpenAI uyumlu adres",
            "yetenek": ("gorsel",),
            "ucretli": True,
            "uretim": True,
            "uc_ister": True,
            "model_ister": True,
        },
    }
)
mcp_agi.KATALOG["fal"].update(uretim=True, model_ister=True)


# ---------------------------------------------------------------- the job
def _klasor(store: Any, job: Any = None) -> str:
    root = getattr(store, "root", None)
    if not root:
        raise Hata("INTERNAL", "This workspace has no folder for result files.")
    here = store.yer_kok(job) if job is not None and hasattr(store, "yer_kok") else None
    if here is not None:  # #441: a "keep on this computer only" project's result stays on this computer
        return os.path.join(str(here), "ciktilar", "uretim")
    return os.path.join(os.path.dirname(root), "ciktilar", "uretim")


def _onayli_plan(store: Any, k: dict[str, Any]) -> list[dict[str, Any]]:
    """The rows of the card's approved plan or recipe; [] when nothing is approved. A row the person dropped when
    approving is not here (baglantilar.plan_cikar)."""
    po = k.get("plan_onay") or {}
    if po.get("tarif"):
        t = next((x for x in oku(store, "tarifler", []) if x.get("id") == po.get("id") and not x.get("arsiv")), None)
        return list((t or {}).get("baglantilar") or [])
    o = next((x for x in oku(store, "onaylar_v2", []) if x.get("id") == po.get("id")), {})
    return list((o.get("yuk") or {}).get("baglantilar") or []) if guvenlik.onay_gecerli(store, o) else []


def _kontrol(store: Any, actor: dict[str, Any], k: dict[str, Any], x: dict[str, Any]) -> None:
    gerek = "harca" if _ucretli(x) else "yaz"
    profil = x.get("profil", "oku")
    if mcp_agi.PROFILLER.index(profil) < mcp_agi.PROFILLER.index(gerek):
        raise Hata(
            "SCOPE_DENIED",
            f"{x.get('ad')} may only '{profil}'; this job needs '{gerek}'. Only the person can change it.",
            field="baglanti",
            fix_hint="Ask the person with human_ask to change the permission in Ellipix > Connections.",
        )
    _plan_kapisi(store, actor, k, x, gerek)


def _plan_kapisi(store: Any, actor: dict[str, Any], k: dict[str, Any], x: dict[str, Any], gerek: str) -> None:
    """An agent holds the card, and the plan the person approved names this producer with enough access."""
    if insan(actor):
        return
    kira = _aktif_kira(k) or {}
    if kira.get("ajan") != actor.get("id"):
        raise Hata("LEASE_LOST", "Claim this work item first (work_claim).", field="work_id")
    adlar = uretici_yuvalari.kapsayan_adlar(
        store, x
    )  # its own name, its slot's, or a producer the person put beside it
    erisim = [r.get("access") for r in _onayli_plan(store, k) if str(r.get("name", "")).casefold() in adlar]
    if not erisim:
        raise Hata(
            "SCOPE_DENIED",
            f"{x.get('ad')} is not in this job's approved plan.",
            field="baglanti",
            fix_hint="Claim again with this connection in your plan; the person approves it on Today.",
        )
    # audit #1: the name is not enough; the access the person approved must cover the job ("read" never spends)
    if not any(
        mcp_agi.PROFILLER.index(mcp_agi.ERISIM_PROFIL.get(str(e), "oku")) >= mcp_agi.PROFILLER.index(gerek)
        for e in erisim
    ):
        need = "send" if gerek == "harca" else "write"
        raise Hata(
            "SCOPE_DENIED",
            f"The approved plan lets {x.get('ad')} only '{', '.join(map(str, erisim))}'; this job needs '{need}'.",
            field="baglanti",
            fix_hint=f'Claim again with {{"name": "{x.get("ad")}", "access": "{need}"}} in your plan; '
            "the person approves it on Today.",
        )
    from pano_core import harcama  # noqa: PLC0415

    harcama.kontrol(store)


def _tek_onay(store: Any, actor: dict[str, Any], k: dict[str, Any], x: dict[str, Any], g: dict[str, Any]) -> str:
    """No money cap on a paid connection: every paid job needs the person's own yes, once (audit #2). The yes is bound
    to this card, this connection and this exact input; one yes = one job. No amount on the card (#395)."""
    me = str(actor.get("id") or "")
    anahtar = sha256_json([k["id"], x["id"], g])
    out: dict[str, Any] = {}

    def fn(L: list[dict[str, Any]]) -> None:
        mine = [
            o
            for o in L
            if o.get("eylem") == "uretim" and o.get("kimden") == me and (o.get("yuk") or {}).get("anahtar") == anahtar
        ]
        yes = next((o for o in mine if guvenlik.onay_gecerli(store, o) and not o.get("kullanildi")), None)
        if yes is not None:
            yes["kullanildi"] = zaman()
            out["onay"] = yes["id"]
            return
        wait = next((o for o in mine if o.get("durum") == "bekliyor"), None)
        if wait is None and mine and mine[-1].get("durum") == "reddedildi":
            out["red"] = mine[-1]
            return
        if wait is None:
            ne = m("uretim_ne_ses", n=len(g["text"])) if "text" in g else m("uretim_ne_is")
            servis = str(x.get("ad") or x["katalog"])
            wait = {
                "id": yeni_id("apr", 10),
                "baslik": m(
                    "uretim_onay_baslik", ad=baglanti_adi(me) or me, servis=servis, is_=str(k.get("baslik", ""))[:60]
                ),
                "eylem": "uretim",
                "yuk": {"work_id": k["id"], "baglanti": x["id"], "anahtar": anahtar, "ajan": me},
                "neden": m("uretim_onay_neden", servis=servis, ne=ne),
                "durum": "bekliyor",
                "kim": "sahibi",
                "kimden": me,
                "proje": k.get("proje") or None,
                "tarih": zaman(),
            }
            L.append(wait)
            out["yeni"] = True
        out["bekle"] = wait["id"]

    degistir(store, "onaylar_v2", [], fn)
    if "onay" in out:
        return str(out["onay"])
    if "red" in out:
        raise Hata(
            "SCOPE_DENIED",
            "The person turned this paid job down; do not run it.",
            data={
                "approval_id": out["red"]["id"],
                "person_note": {"untrusted_text": str(out["red"].get("karar_notu", ""))[:300]},
            },
            fix_hint="Ask with human_ask, or ask the person to set a monthly cap in Connections.",
        )
    if out.get("yeni"):
        olay(store, actor, "uretim_sor", out["bekle"], f"{x['katalog']}: one paid job waiting for the person")
    raise Hata(
        "PENDING",
        f"{x.get('ad')} has no monthly cap, so each paid job needs the person's yes on Today.",
        data={"approval_id": out["bekle"]},
        fix_hint="Tell the person a card waits on Today; start the same job again after they approve.",
    )


def _tahmin(x: dict[str, Any], adaptor: Any, g: dict[str, Any]) -> int | None:
    if not _ucretli(x):
        return 0
    birim = x.get("birim_kurus")
    return None if birim is None else round(adaptor.birim(g) * int(birim))


def _sonuc(store: Any, actor: dict[str, Any], j: dict[str, Any], r: dict[str, Any]) -> None:
    """Apply one adapter answer to the job: progress, or the file + evidence + trace when it ends."""
    if r["durum"] == "bitti":
        blob = r["dosya"]
        if len(blob) > EN_BUYUK:
            r = {"durum": "hata", "hata": "the result file is too large"}
        else:
            klasor = _klasor(store, j)
            os.makedirs(klasor, exist_ok=True)
            ad = f"{j['id']}.{re.sub(r'[^a-z0-9]', '', str(r.get('uzanti') or 'bin'))[:8] or 'bin'}"
            with open(os.path.join(klasor, ad), "wb") as f:
                f.write(blob)
            sha = hashlib.sha256(blob).hexdigest()
            yol = f"ciktilar/uretim/{ad}"
            j.update(dosya=yol, sha256=sha, boyut=len(blob), evidence={"type": "file", "value": yol, "sha256": sha})
            _projeye(store, j, os.path.join(klasor, ad))
    j["durum"] = r["durum"]
    j["ilerleme"] = int(r.get("ilerleme", j.get("ilerleme", 0)))
    if r["durum"] == "hata":
        j["hata"] = str(r.get("hata") or "")[:200]
        if r.get("red"):
            j.update(red=True, red_neden=r.get("red_neden"))
        j["harcanan_kurus"] = 0  # a failed call is not counted as spent
    if r["durum"] != "calisiyor":
        j["bitis"] = zaman()
        mcp_agi.iz_yaz(
            store,
            actor,
            j["work_id"],
            j["ad"],
            j["servis"] + ".result",
            "ok" if r["durum"] == "bitti" else "hata",
            j.get("harcanan_kurus"),
            ozet=j.get("dosya") or j.get("hata", ""),
        )
        olay(store, actor, "uretim_" + r["durum"], j["work_id"], f"{j['servis']} job {j['id']}: {r['durum']}")


def _projeye(store: Any, j: dict[str, Any], kaynak: str) -> None:
    """A copy lands where a hand-made file would land (teslim/gelen/): the project's files show it, the plan sees it."""
    from pano_core import kosu  # noqa: PLC0415 - kosu imports kart, which lists this module

    proje = next((c.get("proje") for c in oku(store, "kartlar", []) if c.get("id") == j["work_id"]), None)
    hedef = kosu.proje_klasoru(store, str(proje)) if proje else None
    if hedef is None:
        return
    try:
        (hedef / "teslim" / "gelen").mkdir(parents=True, exist_ok=True)
        shutil.copy2(kaynak, hedef / "teslim" / "gelen" / os.path.basename(kaynak))
    except OSError:
        return  # the job's own file stands; the copy is a convenience
    j["proje_dosya"] = f"teslim/gelen/{os.path.basename(kaynak)}"


def _gorunum(j: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in j.items() if k not in ("girdi", "istek", "kalan")}


def baslat(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/uretim/baslat {work_id, baglanti, input, plan?}: start one production job. baglanti names a
    connected service, or a slot (image, video, ...): then the person's chain decides who runs it, the agent need not
    know."""
    wid = metin(req, "work_id", 3, 60)
    k = kart_bul(oku(store, "kartlar", []), wid)
    yer = metin(req, "baglanti", 2, 40)
    plan = metin(req, "plan", 0, 80, required=False) or None  # U2: the shot this job makes (yapim.json plan id)
    girdi = req.get("input") if isinstance(req.get("input"), dict) else {}
    yuva = uretici_yuvalari.yuva_adi(yer)
    if yuva:
        return _yuva_baslat(store, actor, k, yuva, girdi, plan)
    return _tek(store, actor, k, yer, _referansli(store, k, girdi), plan, {})


def _tek(
    store: Any,
    actor: dict[str, Any],
    k: dict[str, Any],
    yer: str,
    girdi: dict[str, Any],
    plan: str | None,
    ek: dict[str, Any],
) -> dict[str, Any]:
    """One job on one connected service, every rule on the door. ek: fields the slot chain keeps on the job."""
    x = mcp_agi.bul(store, yer)
    if x is None or x.get("durum", "bagli") != "bagli":
        raise Hata("NOT_FOUND", "No such connected service.", field="baglanti", fix_hint="See /api/v2/dis-baglanti.")
    adaptor = ADAPTORLER.get(str(x.get("katalog")))
    if adaptor is None:
        raise Hata("INVALID_INPUT", f"{x.get('ad')} has no production job yet.", field="baglanti")
    g = adaptor.girdi(girdi)
    if k["id"] in gizli_kimlikler(store) and not _yerel(x):
        raise Hata("PRIVACY_LOCAL_ONLY", "Private work only goes to a tool on this computer.", field="baglanti")
    acik = {str(r["plan"]) for r in k.get("duzeltmeler") or [] if r.get("durum") == "acik" and r.get("plan")}
    if acik and plan not in acik:  # a pointed fix is open: only that shot may be made again; the rest stays locked
        raise Hata(
            "SCOPE_LOCKED",
            f"A fix is open on shot {', '.join(sorted(acik))}; the other shots are locked until it is applied.",
            field="plan",
            data={"holder": "person", "reason": "duzeltme", "open_shots": sorted(acik)},
            fix_hint=f'Start the job with "plan": "{sorted(acik)[0]}", then fix_apply with its job_id.',
        )
    if _ucretli(x) and (k.get("taslak_kapisi") or {}).get("durum") == "bekliyor":
        # U3: cheap draft first; the paid finish route runs only after the person approves the draft (people too)
        raise Hata(
            "SCOPE_LOCKED",
            f"{x.get('ad')} is a paid finish route; this card's draft is not approved yet.",
            field="work_id",
            data={"holder": "person", "reason": "taslak_onayi"},
            fix_hint="Make the draft on a free or local route, then the person approves it: "
            "POST /api/v2/plan/onizleme-onay {work_id}.",
        )
    _kontrol(store, actor, k, x)
    tahmin = _tahmin(x, adaptor, g)
    tavan = x.get("tavan_kurus")
    if tavan is not None:
        bu_ay = mcp_agi.ay_harcama(store, x["id"])
        if tahmin is None or bu_ay + tahmin > int(tavan):
            raise Hata(
                "BUDGET_CAP",
                f"{x.get('ad')}: this month {mcp_agi.tl(bu_ay)} of {mcp_agi.tl(int(tavan))}; "
                + ("the price of this job is unknown." if tahmin is None else f"this job ~{mcp_agi.tl(tahmin)}."),
                data={"month_kurus": bu_ay, "cap_kurus": tavan, "estimate_kurus": tahmin},
                fix_hint="Ask the person with human_ask: raise the cap or set the unit price in Connections.",
            )
    onay = None
    ucretli = _ucretli(x)
    # no cap, or (#406) a session that read outside text, or a secret in the input: this one job needs a yes
    if (
        ucretli
        and not insan(actor)
        and (tavan is None or guvenlik.bayrakli(store, str(actor.get("id") or "")) or guvenlik.sirlar(store, g))
    ):
        onay = _tek_onay(store, actor, k, x, g)
    po = k.get("plan_onay") or {}
    j = {
        "id": yeni_id("prd", 10),
        "work_id": k["id"],
        "baglanti": x["id"],
        "ad": x.get("ad"),
        "servis": x["katalog"],
        "durum": "calisiyor",
        "ilerleme": 0,
        "tahmini_kurus": tahmin,
        "harcanan_kurus": tahmin,  # what we count is our estimate from the person's unit price, marked as such
        "tahmini": True,
        "plan": plan,
        "tarif": po.get("id") if po.get("tarif") and not insan(actor) else None,  # a recipe's spend is its own
        "onay": onay,
        "kim": actor.get("id"),
        "tarih": zaman(),
        **ek,
    }
    mcp_agi.iz_yaz(
        store, actor, k["id"], j["ad"], j["servis"] + ".start", "bekliyor"
    )  # the money goes on the .result row only: the card adds them up
    # the job is on record (and counts against the cap) before the outside call; the call itself runs without the
    # desk's global write lock (audit #11), then its answer is saved with its own versioned write
    # #406 spend reservation: the cap is checked again inside the same versioned write that books the job, so two
    # parallel starts can never both pass a cap only one of them fits
    asim: dict[str, int] = {}

    def ayir(L: list[dict[str, Any]]) -> None:
        asim.clear()
        if tavan is not None:
            ay = zaman()[:7]
            bu_ay = sum(
                int(y.get("harcanan_kurus") or 0)
                for y in L
                if y.get("baglanti") == x["id"] and str(y.get("tarih", ""))[:7] == ay
            )
            if tahmin is None or bu_ay + tahmin > int(tavan):
                asim["bu_ay"] = bu_ay
                return
        L.append(dict(j))

    degistir(store, KAYIT, [], ayir)
    if asim:  # shortcut: a yes used just before (no-cap path) is spent; a cap and a per-job yes rarely meet
        raise Hata(
            "BUDGET_CAP",
            f"{x.get('ad')}: another job took the rest of this month's cap {mcp_agi.tl(int(tavan or 0))}.",
            data={"month_kurus": asim["bu_ay"], "cap_kurus": tavan, "estimate_kurus": tahmin},
            fix_hint="Ask the person with human_ask: raise the cap in Connections.",
        )
    try:
        with kilitsiz():
            r = adaptor.baslat(x, g)
    except Hata as e:  # the job is on record and reserved money: it ends here as failed, never "running" for ever
        _sonuc(store, actor, j, {"durum": "hata", "hata": e.message})
        _kaydet(store, j)
        raise
    j["ref"] = r.get("ref", "")
    _sonuc(store, actor, j, r)
    _kaydet(store, j)
    return zarf(_gorunum(j))


def _referansli(store: Any, k: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
    """input.references: picture files inside the project folder, read here, so every service gets them the same way.
    What an agent wrote under our own key is dropped; nothing outside the folder is read."""
    from pano_core import kosu, yapim  # noqa: PLC0415 - they import kart, which lists this module

    out = {a: v for a, v in g.items() if a != "referanslar"}
    yollar = g.get("references")
    if not yollar:
        return out
    if not isinstance(yollar, list) or len(yollar) > REF_EN_COK:
        raise Hata("INVALID_INPUT", f"input.references must be a list of at most {REF_EN_COK} files.", field="input")
    klasor = kosu.proje_klasoru(store, str(k.get("proje") or ""))
    rows = []
    for rel in yollar:
        f = yapim._icinde(klasor, str(rel)) if klasor is not None else None
        mime = RESIM.get(f.suffix.lower(), "") if f is not None else ""
        if f is None or not mime or not f.is_file() or f.stat().st_size > REF_EN_BUYUK:
            raise Hata(
                "INVALID_INPUT", f"Reference {rel}: a picture inside the project folder, 20 MB at most.", field="input"
            )
        rows.append({"mime": mime, "b64": base64.b64encode(f.read_bytes()).decode()})
    return {**out, "referanslar": rows}


def _mcp_dosyasi(res: dict[str, Any]) -> dict[str, Any]:
    """The file in a brought tool's answer: inline data, a link, or a path of a media file on this computer."""
    if res.get("isError"):
        return {"durum": "hata", "hata": "The tool reported an error."}
    icerik = [c for c in res.get("content") or [] if isinstance(c, dict)]
    for c in icerik:
        if c.get("type") in ("image", "audio") and c.get("data"):
            return _coz(str(c["data"]), _uzanti(str(c.get("mimeType") or "")))
        kay = c.get("resource") if isinstance(c.get("resource"), dict) else {}
        if kay.get("blob"):
            return _coz(str(kay["blob"]), _uzanti(str(kay.get("mimeType") or ""), str(kay.get("uri") or "")))
    adres = [str(c.get("uri") or "") for c in icerik if c.get("type") == "resource_link"]
    adres += [str((c.get("resource") or {}).get("uri") or "") for c in icerik if isinstance(c.get("resource"), dict)]
    yazi = "\n".join(str(c.get("text") or "") for c in icerik if c.get("type") == "text")
    yazi += "\n" + json.dumps(res.get("structuredContent") or {})
    adres += re.findall(r"(?:https?|file)://[^\s\"'<>)\]]+", yazi) + re.findall(
        r"[A-Za-z]:[\\/][^\"'<>|\r\n]+|/[^\s\"'<>|]+", yazi
    )
    for a in adres:
        p = urllib.parse.urlparse(a)
        if p.scheme in ("http", "https"):
            if MEDYA.search(p.path):
                return _indir(a)
            continue
        yol = urllib.request.url2pathname(p.path) if p.scheme == "file" else a
        if MEDYA.search(yol) and os.path.isfile(yol) and os.path.getsize(yol) <= EN_BUYUK:  # their tool, media only
            with open(yol, "rb") as f:
                return {"durum": "bitti", "ilerleme": 100, "dosya": f.read(), "uzanti": _uzanti("", yol)}
    return {"durum": "hata", "hata": "The tool answered without a file."}


def _mcp_is(
    store: Any,
    actor: dict[str, Any],
    k: dict[str, Any],
    gir: dict[str, Any],
    girdi: dict[str, Any],
    plan: str | None,
    ek: dict[str, Any],
) -> dict[str, Any]:
    """One job on a tool the person brought and put in a slot: the tool's own gate per call, the job's record and
    result as for any service. No plan row: a write tool asks the person on every call (getir.cagri_kapisi)."""
    from pano_core import getir, harcama  # noqa: PLC0415 - getir imports ajanlar, which imports kart

    if not insan(actor):
        if (_aktif_kira(k) or {}).get("ajan") != actor.get("id"):
            raise Hata("LEASE_LOST", "Claim this work item first (work_claim).", field="work_id")
        harcama.kontrol(store)
    g = _istek(girdi)
    args = uretici_yuvalari.mcp_argumanlari(store, gir, g)
    r, a = getir.uretim_kapisi(store, actor, gir["id"], gir["arac"], args, k["id"])
    j = {
        "id": yeni_id("prd", 10),
        "work_id": k["id"],
        "baglanti": r["id"],
        "ad": r["ad"],
        "servis": "mcp",
        "arac": a["ad"],
        "durum": "calisiyor",
        "ilerleme": 0,
        "tahmini_kurus": None,
        "harcanan_kurus": None,
        "tahmini": True,
        "plan": plan,
        "kim": actor.get("id"),
        "tarih": zaman(),
        **ek,
    }
    mcp_agi.iz_yaz(store, actor, k["id"], j["ad"], "mcp.start", "bekliyor")
    degistir(store, KAYIT, [], lambda L: L.append(dict(j)))
    try:
        with kilitsiz():
            sonuc = _mcp_dosyasi(getir.uretim_cagir(r, a, args))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        sonuc = {"durum": "hata", "hata": f"The tool did not answer ({type(e).__name__})."}
    _sonuc(store, actor, j, sonuc)
    _kaydet(store, j)
    return zarf(_gorunum(j))


# ---------------------------------------------------------------- #502: the person's own account, in a browser
def _olcu(blob: bytes) -> tuple[int, int] | None:
    """Width and height of a whole PNG or JPEG, None for anything else or a cut file (a saved page, half a download).
    shortcut: PNG and JPEG only, a site that downloads WebP needs its reader here."""
    if blob[:8] == b"\x89PNG\r\n\x1a\n" and b"IEND" in blob[-16:]:
        return int.from_bytes(blob[16:20], "big"), int.from_bytes(blob[20:24], "big")
    if blob[:2] != b"\xff\xd8" or b"\xff\xd9" not in blob[-16:]:
        return None
    i = 2
    while i + 9 < len(blob):
        if blob[i] != 0xFF:
            return None
        m = blob[i + 1]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(blob[i + 7 : i + 9], "big"), int.from_bytes(blob[i + 5 : i + 7], "big")
        i += 2 + int.from_bytes(blob[i + 2 : i + 4], "big")
    return None


def _tarayici_is(
    store: Any,
    actor: dict[str, Any],
    k: dict[str, Any],
    gir: dict[str, Any],
    girdi: dict[str, Any],
    plan: str | None,
    ek: dict[str, Any],
) -> dict[str, Any]:
    """A job the agent makes itself, in its own browser area, on a site the person opened: the desk books it, hands the
    steps and the place for the file, and production_status closes it when a whole picture is there."""
    from pano_core import kosu  # noqa: PLC0415 - kosu imports kart, which lists this module

    site = gir["ad"]
    if girdi.get("no_browser"):
        raise Hata(
            "SCOPE_DENIED",
            f"{site} needs an agent with a browser.",
            field="baglanti",
            data={"reason": "no_browser"},
            fix_hint="Ask the person with human_ask to connect a producer; if they decline, write the recipe card.",
        )
    g = _istek(girdi)
    if k["id"] in gizli_kimlikler(store):
        raise Hata("PRIVACY_LOCAL_ONLY", "Private work only goes to a tool on this computer.", field="baglanti")
    if guvenlik.sirlar(store, g):
        raise Hata("SCOPE_DENIED", "This prompt holds a secret; it does not go to a web site.", field="input")
    _plan_kapisi(store, actor, k, {"ad": site}, "yaz")
    if kosu.proje_klasoru(store, str(k.get("proje") or "")) is None:
        raise Hata("NOT_FOUND", "A browser job needs a project folder for its file.", field="work_id")
    jid = yeni_id("prd", 10)
    j = {
        "id": jid,
        "work_id": k["id"],
        "baglanti": gir["id"],
        "ad": site,
        "servis": "tarayici",
        "durum": "calisiyor",
        "ilerleme": 0,
        "tahmini_kurus": None,
        "harcanan_kurus": None,
        "tahmini": True,
        "plan": plan,
        "kim": actor.get("id"),
        "tarih": zaman(),
        **ek,
    }
    mcp_agi.iz_yaz(store, actor, k["id"], site, "tarayici.start", "bekliyor")
    degistir(store, KAYIT, [], lambda L: L.append(dict(j)))
    return zarf(
        {
            **_gorunum(j),
            "do_next": "You make this file yourself in your own browser: follow browser.steps, then production_status.",
            "browser": {
                "site": site,
                "address": uretici_yuvalari.TARAYICI[site]["adres"],
                "steps": uretici_yuvalari.TARAYICI[site]["adimlar"],
                "prompt": g["prompt"],
                "aspect_ratio": g["oran"],
                "avoid": g["negatif"],
                "save_as": f"teslim/gelen/{jid}.jpg or teslim/gelen/{jid}.png",
            },
            "prompt_rule": istem_kurali(store, "gorsel", gir),
        }
    )


def _tarayici_durum(store: Any, j: dict[str, Any]) -> dict[str, Any]:
    """Is the agent's download there and whole? A wrong file keeps the job open and says why; none in an hour fails."""
    from pano_core import kosu  # noqa: PLC0415 - kosu imports kart, which lists this module

    proje = next((c.get("proje") for c in oku(store, "kartlar", []) if c.get("id") == j["work_id"]), None)
    klasor = kosu.proje_klasoru(store, str(proje or ""))
    gelen = klasor / "teslim" / "gelen" if klasor is not None else None
    for uz in (".jpg", ".jpeg", ".png"):
        f = gelen / (j["id"] + uz) if gelen is not None else None
        if f is None or not f.is_file() or f.stat().st_size > EN_BUYUK:
            continue
        blob = f.read_bytes()
        olcu = _olcu(blob)
        if olcu is None:
            j["uyari"] = "That file is not a whole picture: download it again with the picture's own button."
        elif max(olcu) < TAM_BOY:
            j["uyari"] = f"That is the small preview ({olcu[0]}x{olcu[1]}): use the picture's own download button."
        else:
            j.pop("uyari", None)
            j["olcu"] = f"{olcu[0]}x{olcu[1]}"
            return {"durum": "bitti", "ilerleme": 100, "dosya": blob, "uzanti": uz[1:]}
        return {"durum": "calisiyor", "ilerleme": 50}
    gecen = (datetime.fromisoformat(zaman()) - datetime.fromisoformat(str(j["tarih"]))).total_seconds()
    if gecen > TARAYICI_SURE:
        return {"durum": "hata", "hata": "No file arrived from the browser."}
    return {"durum": "calisiyor", "ilerleme": 0}


# ---------------------------------------------------------------- how each model wants its prompt (Ue5)
# Read 31 Oct from the services' own pages; hayal-istem skill sec. 4 for the general line. No blind comparison has been
# run on them (zanaat/yz-istem/HATALAR.md): the rules say how to speak, they are not proof of a better picture.
ISTEM_GENEL = (
    "Keep what the person asked for; add detail, never another idea. Say what the camera sees: the subject and its "
    "one action first, then the place, the light with its source, the material. No empty praise words (stunning, "
    "epic, 8k). The ratio goes in input.aspect_ratio, what to leave out in input.negative. No real person, no brand."
)
ISTEM_KURALI = {
    # ai.google.dev/gemini-api/docs/image-generation
    "gemini": "Gemini: describe the scene in rich sentences, not a keyword list; name the shot angle, lens and light. "
    "For words in the picture give the exact text, the font style and the design.",
    # developers.openai.com/cookbook/examples/multimodal/image-gen-models-prompting-guide (21 Apr, marked archived)
    "openai_gorsel": "OpenAI: order it scene, subject, key details, constraints, and name the use (ad, poster). Name "
    "materials and the medium; say photorealistic if you want that. Put words for the picture in quotes. State what "
    "must not appear (watermark, extra text, logo).",
    # fal.ai/learn/devs/flux-2-prompt-guide (3 Dec), for Flux models only
    "fal:flux": "Flux: subject first, then action, style, context: earlier words weigh more. Exact colors as HEX, "
    "words for the picture in quotes.",
    # owner's own run, 31 Oct, and hayal-istem references/modeller.md
    "tarayici": "Gemini in the browser: describe the scene in rich sentences. The chat may have no ratio box: end the "
    "prompt with one sentence that says the ratio, like 'Wide 16:9 image.'",
}


def istem_kurali(store: Any, yuva: str, gir: dict[str, Any]) -> str:
    """The general line plus this producer's own, for pictures; an unknown model (a compatible address, the person's
    own tool, ComfyUI) gets only the general line, since no page tells us more."""
    if yuva != "gorsel":
        return ""
    x = {} if gir.get("tur") != "servis" else (mcp_agi.bul(store, gir["id"]) or {})
    kat = str(x.get("katalog") or gir.get("tur") or "")
    if kat == "fal" and "flux" in str(x.get("model") or "").casefold():
        kat = "fal:flux"
    return " ".join(filter(None, (ISTEM_GENEL, ISTEM_KURALI.get(kat))))


# a door that only stops this producer: the next one in the person's order may still run (a paid one waiting on a draft
# or a cap, a permission, an input it cannot take)
GEC = ("SCOPE_DENIED", "BUDGET_CAP", "INVALID_INPUT", "NOT_FOUND", "PRIVACY_LOCAL_ONLY")


def _zincir(
    store: Any,
    actor: dict[str, Any],
    k: dict[str, Any],
    yuva: str,
    zincir: list[dict[str, Any]],
    girdi: dict[str, Any],
    plan: str | None,
    gecilen: list[str],
) -> dict[str, Any]:
    """The same request down the person's order until one takes it. A refusal stops: the person hears why and
    picks another; a waiting yes stops: the person's question is never walked past."""
    ilk: Hata | None = None
    son: dict[str, Any] | None = None
    g = _referansli(store, k, girdi)
    for i, gir in enumerate(zincir):
        ek = {"yuva": yuva, "istek": girdi, "kalan": zincir[i + 1 :], "gecilen": list(gecilen)}
        try:
            if gir.get("tur") == "tarayici":
                out = _tarayici_is(store, actor, k, gir, g, plan, ek)
            elif gir.get("tur") == "mcp":
                out = _mcp_is(store, actor, k, gir, g, plan, ek)
            else:
                out = _tek(store, actor, k, gir["id"], g, plan, ek)
        except Hata as e:
            kilit = e.code == "SCOPE_LOCKED" and (e.data or {}).get("reason") == "taslak_onayi"
            if e.code not in GEC and not kilit:
                raise
            ilk = ilk or e
            gecilen = [*gecilen, str(gir.get("ad") or gir["id"])]
            continue
        son = out["data"]
        if son["durum"] != "hata" or son.get("red"):
            if son.get("red") and i + 1 < len(zincir):
                son["sonraki"] = str(zincir[i + 1].get("ad") or "")
            return out
        gecilen = [*gecilen, str(son.get("ad") or gir["id"])]
    if son is not None:
        return zarf({**son, "gecilen": gecilen, "bagla": uretici_yuvalari.bagla_ipucu(yuva)})
    if ilk is not None:
        raise ilk
    raise _uretici_yok(store, k, yuva, girdi)


def _tarif_yaz(store: Any, k: dict[str, Any], yuva: str, girdi: dict[str, Any]) -> dict[str, Any]:
    """The recipe card on the first click (31 Oct, rows 10 and 12): the three paths and the exact text, as a file in the
    project when there is one. The person's next move is on it, whether or not anything can be connected."""
    from pano_core import kosu, ses_ara  # noqa: PLC0415 - kosu imports kart, which lists this module

    s = ses_ara.sozler()
    t = s["tarifler"].get(yuva) or s["tarifler"]["_diger"]
    yazi = str(girdi.get("text") or girdi.get("prompt") or "").strip()
    satir: list[str] = []
    for dil in ("tr", "en"):
        satir += ["# " + s["tarif_baslik"][dil].format(ad=t["ad"][dil]), ""]
        if yazi:
            satir += [f"## {s['tarif_metin_baslik'][dil]}", "", yazi, ""]
        satir += [
            f"- **{y['ad'][dil]}** ({y['ucret'][dil]}; {y['denendi'][dil]}): {y['adim'][dil]}" for y in t["yollar"]
        ]
        satir += ["", s["tarif_birak"][dil], ""]
    out: dict[str, Any] = {"text": yazi, "drop_to": "teslim/gelen", "paths": t["yollar"]}
    hedef = kosu.proje_klasoru(store, str(k["proje"])) if k.get("proje") else None
    if hedef is not None:
        try:
            (hedef / "tarif").mkdir(parents=True, exist_ok=True)
            (hedef / "tarif" / f"{yuva}.md").write_text("\n".join(satir), encoding="utf-8")
            out["path"] = f"tarif/{yuva}.md"
        except OSError:
            pass  # the card still travels in the answer
    return out


def _uretici_yok(store: Any, k: dict[str, Any], yuva: str, girdi: dict[str, Any]) -> Hata:
    baglanabilir = uretici_yuvalari.bagla_ipucu(yuva)
    return Hata(
        "NOT_FOUND",
        f"Nobody can make this yet: the {yuva} slot is empty.",
        field="baglanti",
        data={
            "reason": "no_producer",
            "slot": yuva,
            "connect": baglanabilir,
            "recipe": _tarif_yaz(store, k, yuva, girdi),
        },
        fix_hint=(
            "Ask the person with human_ask to connect one in Connections > Producers (data.connect lists them); start "
            "the same job again afterwards. If they decline, show them the recipe card in data.recipe and continue."
            if baglanabilir
            else "Nothing can be connected for this: show the person the recipe card in data.recipe (its file is "
            "already "
            "in the project), go on with the other steps and continue when the file arrives."
        ),
    )


def _yerlesik_muzik(
    store: Any, actor: dict[str, Any], k: dict[str, Any], girdi: dict[str, Any], plan: str | None
) -> dict[str, Any]:
    """No music producer: the desk's own maker leaves a real file, labelled as unheard. RuntimeError: it cannot run
    here."""
    from pano_core import muzik_yap, ses_ara  # noqa: PLC0415 - muzik_yap imports kontrol, heavy for every start

    try:
        sn = float(girdi.get("seconds") or girdi.get("duration") or 30)
    except (TypeError, ValueError):
        sn = 30.0
    j: dict[str, Any] = {"id": yeni_id("prd", 10), "work_id": k["id"], "baglanti": "yerlesik",
        "ad": ses_ara.sozler()["muzik_ad"]["tr"],
                         "servis": "yerlesik", "durum": "calisiyor", "ilerleme": 0, "plan": plan,
                             "kim": actor.get("id"),
                         "tarih": zaman(), "yuva": "muzik"}  # fmt: skip
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "muzik.m4a")
        o = muzik_yap.yap(Path(f), muzik_yap.preset_sec(f"{girdi.get('preset') or ''} {girdi.get('prompt') or ''}"), sn)
        with open(f, "rb") as h:
            blob = h.read()
    j.update(etiket=o["etiket"], olcum={"lufs": o["lufs"], "tepe": o["tepe"]}, preset=o["preset"])
    degistir(store, KAYIT, [], lambda L: L.append(j))
    _sonuc(store, actor, j, {"durum": "bitti", "dosya": blob, "uzanti": "m4a", "ilerleme": 100})
    _kaydet(store, j)
    return zarf(_gorunum(j))


def _yuva_baslat(
    store: Any, actor: dict[str, Any], k: dict[str, Any], yuva: str, girdi: dict[str, Any], plan: str | None
) -> dict[str, Any]:
    zincir = uretici_yuvalari.zincir(store, yuva)
    if not zincir:
        if yuva == "muzik":
            try:
                return _yerlesik_muzik(store, actor, k, girdi, plan)
            except (RuntimeError, OSError, subprocess.SubprocessError):
                pass  # no ffmpeg here: the recipe says so
        raise _uretici_yok(store, k, yuva, girdi)
    if not any(girdi.get(a) for a in ("prompt", "text", "workflow")):
        # an answer, not an error: free models took an error here as the end of the road and wandered off (31 Oct)
        return zarf(
            {
                "started": False,
                "prompt_rule": istem_kurali(store, yuva, zincir[0]),
                "do_next": f"Nothing started yet. Call production_start again now with baglanti {yuva} and "
                "input.prompt written by prompt_rule.",
            }
        )
    return _zincir(store, actor, k, yuva, zincir, girdi, plan, [])


def dene(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """POST /api/v2/producers/try {id, arac?, prompt}: the person's own trial from the producers page. It runs with no
    card; the same permission, cap and result rules hold."""
    insan_sart(actor, "try a producer")
    k = {"id": "dene", "baslik": "dene"}
    girdi = {"prompt": metin(req, "prompt", 1, 2000)}
    arac = metin(req, "arac", 0, 60, required=False)
    if arac:
        gir = {"tur": "mcp", "id": metin(req, "id", 3, 40), "arac": arac}
        return _mcp_is(store, actor, k, gir, girdi, None, {"dene": True})
    return _tek(store, actor, k, metin(req, "id", 3, 40), girdi, None, {"dene": True})


def onizleme(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/producers/preview?id=: the person sees the picture a job made, inline.
    shortcut: a picture up to 8 MB as a data address, not a file route, upgrade with a file route in server.py."""
    insan_sart(actor, "see a result")
    j = next((x for x in oku(store, KAYIT, []) if x.get("id") == metin(req, "id", 3, 40)), None)
    if j is None or not j.get("dosya"):
        raise Hata("NOT_FOUND", "No such result.", field="id")
    yol = os.path.join(_klasor(store, j), os.path.basename(str(j["dosya"])))
    uz = os.path.splitext(yol)[1].lower()
    if uz not in RESIM or not os.path.isfile(yol) or os.path.getsize(yol) > ONIZLEME_EN_BUYUK:
        return zarf({"id": j["id"], "resim": ""})
    with open(yol, "rb") as f:
        return zarf({"id": j["id"], "resim": f"data:{RESIM[uz]};base64,{base64.b64encode(f.read()).decode()}"})


def son_isler(store: Any) -> dict[str, dict[str, Any]]:
    """The last job of each producer (connection and tool), for the producers page."""
    return {f"{j.get('baglanti')}|{j.get('arac') or ''}": _gorunum(j) for j in oku(store, KAYIT, [])}


def _kaydet(store: Any, j: dict[str, Any]) -> None:
    def fn(L: list[dict[str, Any]]) -> None:
        for i, y in enumerate(L):
            if y.get("id") == j["id"]:
                L[i] = j

    degistir(store, KAYIT, [], fn)


def durum(store: Any, actor: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    """GET /api/v2/uretim/durum?id=: poll a running job once; a finished one answers what it ended with."""
    jid = metin(req, "id", 3, 40)
    j = next((x for x in oku(store, KAYIT, []) if x.get("id") == jid), None)
    if j is None:
        raise Hata("NOT_FOUND", f"No production job {jid}.", field="id")
    if not insan(actor) and j.get("kim") != actor.get("id"):
        raise Hata("SCOPE_DENIED", "Only the agent that started this job can poll it.", field="id")
    if j.get("devam"):  # a broken service handed this job on: the agent keeps polling the id it knows
        return durum(store, actor, {"id": j["devam"]})
    if j["durum"] != "calisiyor":
        return zarf(_gorunum(j))
    x = mcp_agi.bul(store, j["baglanti"]) or {}
    try:
        r = (
            _tarayici_durum(store, j)
            if j["servis"] == "tarayici"
            else ADAPTORLER[j["servis"]].durum(x, j.get("ref", ""))
        )
    except Hata as e:
        r = {"durum": "hata", "hata": e.message}
    _sonuc(store, actor, j, r)
    if r["durum"] == "hata" and not r.get("red") and j.get("kalan"):  # broke while running: the next one takes over
        k = kart_bul(oku(store, "kartlar", []), j["work_id"])
        out = _zincir(
            store, actor, k, j["yuva"], j["kalan"], j["istek"], j.get("plan"), [*j.get("gecilen", []), j["ad"]]
        )
        j["devam"] = out["data"]["id"]
        _kaydet(store, j)
        return out
    _kaydet(store, j)
    return zarf(_gorunum(j))


def kart_isleri(store: Any, wid: str) -> list[dict[str, Any]]:
    return [_gorunum(j) for j in oku(store, KAYIT, []) if j.get("work_id") == wid][-20:]


ROUTES = {
    ("POST", "/api/v2/uretim/baslat"): baslat,
    ("GET", "/api/v2/uretim/durum"): durum,
    ("POST", "/api/v2/producers/try"): dene,
    ("GET", "/api/v2/producers/preview"): onizleme,
    **uretici_yuvalari.ROUTES,
}
