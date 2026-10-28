"""Desk views the owner's old desk computed at run time, made from the imported files (fresh install, no ``api``).

Every function reads only the {data-relative path: bytes} the import brought in (``get``) and the clock; nothing
here touches the source folder or the network. Radar views (strongest finds, scan state, topics, agenda) are
computed by the Radar mount from ``radar/durum/`` and are not repeated here.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from .msg import t

Get = Callable[[str], "bytes | None"]
ACTIONS = ["usta_uyandir", "ucuz_cevap", "kalfa_kutu", "sadece_kaydet", "yok_say"]
TG = {  # category: (locked, default on, default mode)
    "cevap": (True, True, "anlik"),
    "acil": (True, True, "anlik"),
    "kritik_ariza": (True, True, "anlik"),
    "onay": (False, True, "anlik"),
    "soru": (False, True, "anlik"),
    "durtme": (False, True, "anlik"),
    "teslim": (False, False, "toplu"),
    "radar": (False, False, "toplu"),
    "gun_sonu": (False, False, "toplu"),
    "icerik_hazir": (False, False, "toplu"),
}
TG_PRESETS = ("sakin", "dengeli", "her_sey", "ozel")
ROUTINE_NOTE = re.compile(
    r"(Sabah d\u00fczeni|\u00d6\u011fle derin|\u0130\u00e7erik Masas\u0131|K\u00e2hya|G\u00fcn sonu"
    r"|[\w.-]+: (bilgi|aksiyon)\b)"
)


def _json(get: Get, rel: str, empty: Any) -> Any:
    b = get(rel)
    try:
        v = json.loads(b) if b else empty
    except ValueError:
        return empty
    return v if isinstance(v, type(empty)) else empty


def _jsonl(get: Get, rel: str) -> list[dict[str, Any]]:
    out = []
    for line in (get(rel) or b"").decode("utf-8", "replace").splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict):
            out.append(r)
    return out


def _iso(s: str) -> datetime | None:
    try:
        return datetime.fromisoformat(s[:19] if "T" in s else s[:10])
    except ValueError:
        return None


def routines(get: Get) -> list[dict[str, Any]]:
    raw = _json(get, "veri/rutinler.json", {})
    rows = [dict(r) for r in (raw.get("rutinler") or []) if isinstance(r, dict)]
    pulse = _json(get, "ayarlar/nabiz.json", {})
    for r in rows:
        n = pulse.get(r.get("nabiz") or "") if r.get("nabiz") else None
        r["son_kosu"] = n.get("zaman", "") if isinstance(n, dict) else ""
        r["son_not"] = n.get("not", "") if isinstance(n, dict) else ""
    return sorted(rows, key=lambda r: (r.get("grup") != "rutin", r.get("sira", 99)))


def rules(get: Get) -> dict[str, Any]:
    return _json(get, "ayarlar/kural.json", {}) or {"turler": {}, "tavanlar": {}, "kalkan": {}, "eylemler": ACTIONS}


def guard(get: Get, trail: list[dict[str, Any]], now: datetime) -> dict[str, Any]:
    d = _json(get, "veri/nobetci.json", {})
    today = [r for r in trail if str(r.get("zaman", "")).startswith(now.strftime("%Y-%m-%d"))]
    count: dict[str, int] = {}
    for r in today:
        count[str(r.get("eylem"))] = count.get(str(r.get("eylem")), 0) + 1
    return {
        "kalkan": False,  # the quota shield is measured live; a fresh install starts with it off
        "kapali": False,
        "kalkan_neden": "",
        "kalkan_dosya": False,
        "bugun": count,
        "bugun_toplam": len(today),
        "bilinmeyen": sum(1 for r in today if r.get("tur") == "bilinmeyen"),
        "usta_bekleyen": (d.get("usta_bekleyen") or [])[-20:],
        "son_paket": d.get("son_paket") or {},
        "zaman": d.get("zaman", ""),
    }


def _hm(s: Any) -> int:
    h, m = (int(x) for x in str(s).split(":"))
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError(s)
    return h * 60 + m


def telegram(get: Get, now: datetime, lang: str = "tr") -> dict[str, Any]:
    """Telegram choices: the saved file over the defaults (the bot token is never here; see importer.secrets)."""
    saved = _json(get, "veri/telegram_tercih.json", {})
    d: dict[str, Any] = {
        "hazir": saved.get("hazir") if saved.get("hazir") in TG_PRESETS else "sakin",
        "kategoriler": {k: {"acik": v[1], "kip": v[2]} for k, v in TG.items()},
        "sessiz": {"acik": True, "bas": "23:00", "bit": "08:00"},
        "toplu_saatler": ["09:00", "18:00"],
        "uyari": [],
    }
    for k, v in (saved.get("kategoriler") or {}).items():
        if k in d["kategoriler"] and isinstance(v, dict):
            d["kategoriler"][k].update({x: v[x] for x in ("acik", "kip") if x in v})
    if isinstance(saved.get("sessiz"), dict):
        d["sessiz"].update(saved["sessiz"])
    if isinstance(saved.get("toplu_saatler"), list):
        d["toplu_saatler"] = saved["toplu_saatler"]
    for k, dflt in (("bas", "23:00"), ("bit", "08:00")):
        try:
            _hm(d["sessiz"].get(k))
        except ValueError:
            d["uyari"].append(f"sessiz.{k}: {str(d['sessiz'].get(k))[:20]} -> {dflt}")
            d["sessiz"][k] = dflt
    good = []
    for s in d["toplu_saatler"]:
        try:
            _hm(s)
            good.append(s)
        except ValueError:
            d["uyari"].append(f"toplu: {str(s)[:20]}")
    d["toplu_saatler"] = good if good or not d["toplu_saatler"] else ["09:00", "18:00"]
    d["delme"] = saved.get("delme") or {}
    for k, v in TG.items():
        if v[0]:
            d["kategoriler"][k] = {"acik": True, "kip": "anlik"}  # locked: always on
    tanim = {}
    for k, v in TG.items():
        name, _, about = t("tg_" + k, lang).partition("|")
        tanim[k] = {"ad": name, "aciklama": about, "kilitli": v[0]}
    s = d["sessiz"]
    m, b, e = now.hour * 60 + now.minute, _hm(s["bas"]), _hm(s["bit"])
    quiet = bool(s.get("acik")) and (b <= m < e if b <= e else (m >= b or m < e))
    queue = _json(get, "veri/telegram_kuyruk.json", {})
    return {
        **d,
        "tanim": tanim,
        "hazir_ad": {p: t("tg_hz_" + p, lang) for p in TG_PRESETS},
        "kuyruk": len(queue.get("liste") or []),
        "sessizde": quiet,
    }


def calendar(get: Get) -> dict[str, Any]:
    return dict(_json(get, "ayarlar/takvim.json", {}))


def metrics(get: Get) -> list[dict[str, str]]:
    cols = ["tarih", "gonderi", "gosterim", "begeni", "yanit", "kaydetme", "profil", "takipci", "not"]
    rows = []
    for s in (get("ayarlar/metrikler.md") or b"").decode("utf-8", "replace").splitlines():
        if s.startswith("| 20"):
            rows.append(dict(zip(cols, [c.strip() for c in s.strip().strip("|").split("|")], strict=False)))
    return rows


def audit(get: Get, now: datetime) -> dict[str, Any]:
    for day in (now, now - timedelta(days=1)):
        name = f"denetim-{day.strftime('%Y-%m-%d')}.md"
        b = get("raporlar/" + name)
        if b is None:
            continue
        red: list[dict[str, str]] = []
        warn: list[dict[str, str]] = []
        for s in b.decode("utf-8", "replace").splitlines():
            h = [c.strip() for c in s.strip().strip("|").split("|")]
            if len(h) == 3 and h[0] in ("\U0001f534", "\u26a0\ufe0f"):
                (red if h[0] == "\U0001f534" else warn).append({"parca": h[1], "kanit": h[2][:160]})
        return {"tarih": day.strftime("%Y-%m-%d"), "ad": name, "kirmizi": red, "uyari": warn}
    return {}


def last_move(p: dict[str, Any]) -> str:
    z = [
        str(p.get("baslangic") or ""),
        str(p.get("icerik_guncelleme") or ""),
        str(p.get("siradan_cikti") or ""),
        str((p.get("baslatma") or {}).get("tarih") or ""),
    ]
    for a in p.get("adimlar") or []:
        if a.get("yapildi"):
            z.append(str(a.get("zaman") or a.get("tarih") or ""))
        z.append(str(a.get("cevap_tarih") or ""))
    for n in p.get("notlar") or []:
        if not ROUTINE_NOTE.match(str(n.get("metin", ""))):
            z.append(str(n.get("tarih") or ""))
    return max(z) if z else ""


def stuck(projects: list[dict[str, Any]], now: datetime, hours: int = 48) -> list[dict[str, Any]]:
    out = []
    for p in projects:
        if p.get("durum") != "yapiliyor" or str(p.get("ad", "")).startswith("TEST:"):
            continue
        first = next((a for a in p.get("adimlar") or [] if not a.get("yapildi")), None)
        last = last_move(p)
        when = _iso(last) if first else None
        if not when:
            continue
        gone = (now - when).total_seconds() / 3600
        who = "sen" if first.get("kim") == "sen" else "claude"  # type: ignore[union-attr]
        if gone >= (hours if who == "claude" else hours * 1.5):
            out.append(
                {
                    "id": p["id"],
                    "ad": p.get("ad", ""),
                    "kim": who,
                    "adim": first.get("metin", ""),  # type: ignore[union-attr]
                    "saat": round(gone),
                    "son": last[:16],
                }
            )
    return sorted(out, key=lambda x: -x["saat"])


def _unread(projects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    kinds = {"basla": "HEMEN BA\u015eLA", "durdur": "DURDURDU", "devam": "DEVAM", "not": "NOT (\u00f6ncelikli)"}
    out = []
    for p in projects:
        for n in p.get("notlar") or []:
            if n.get("yazan") == "sen" and not n.get("okundu"):
                out.append(
                    {
                        "proje": p["id"],
                        "ad": p.get("ad", ""),
                        "tur": kinds.get(n.get("tur"), "NOT"),
                        "tarih": str(n.get("tarih", "")),
                        "metin": n.get("metin", ""),
                    }
                )
        for a in p.get("adimlar") or []:
            if a.get("cevap") and not a.get("claude_okudu"):
                out.append(
                    {
                        "proje": p["id"],
                        "ad": p.get("ad", ""),
                        "tur": "KARAR",
                        "tarih": str(a.get("cevap_tarih", "")),
                        "adim": a["id"],
                        "metin": f"{a.get('metin', '')[:90]} -> {a['cevap']}",
                    }
                )
            for n in a.get("notlar") or []:
                if n.get("yazan") == "sen" and not n.get("okundu"):
                    out.append(
                        {
                            "proje": p["id"],
                            "ad": p.get("ad", ""),
                            "tur": "ADIM NOTU",
                            "tarih": str(n.get("tarih", "")),
                            "adim": a["id"],
                            "metin": f"[{a.get('metin', '')[:60]}] {n.get('metin', '')}",
                        }
                    )
    return sorted(out, key=lambda x: x["tarih"], reverse=True)


def pending(get: Get, projects: list[dict[str, Any]], apply: dict[str, Any], now: datetime) -> list[dict[str, Any]]:
    """Changes the owner made that were not yet handed to the agent (the old desk's "Apply" list)."""
    sent = set(apply.get("gonderilen") or [])
    limit = (now - timedelta(days=14)).isoformat(timespec="seconds")
    rows = [
        {
            "tur": x["tur"],
            "ozet": f"{x['ad'][:50]}: {x['metin'][:160]}",
            "ref": f"proje={x['proje']} tarih={x['tarih']}" + (f" adim={x['adim']}" if x.get("adim") else ""),
        }
        for x in _unread(projects)
    ]
    topics = _json(get, "veri/konular.json", {})
    for k in topics.get("konular") or []:
        for g in k.get("gecmis") or []:
            if str(g.get("kim", "")).startswith("sahibi") and g.get("tarih", "") > limit:
                rows.append(
                    {
                        "tur": "KONU",
                        "ozet": f"{k['ad'][:60]} \u2192 {g['durum']}",
                        "ref": f"konu:{k['id']}@{g['tarih']}",
                        "sistem": True,
                    }
                )
    for a, d in (topics.get("kaynak_durum") or {}).items():
        for g in d.get("gecmis") or []:
            if str(g.get("kim", "")).startswith(("sahibi", "sen")) and g.get("tarih", "") > limit:
                ref = f"kaynak:{a}@{g['tarih']}"
                rows.append({"tur": "KAYNAK", "ozet": f"{a} \u2192 {g['durum']}", "ref": ref, "sistem": True})
    for m in _json(get, "veri/mesajlar.json", []):
        if m.get("yazan") == "sen" and not m.get("okundu"):
            rows.append({"tur": "MESAJ", "ozet": str(m.get("metin", ""))[:160], "ref": m.get("id", "")})
    names = {"depo": "KART", "adim": "ADIM", "rutin": "RUT\u0130N", "radar": "RADAR", "istek": "\u0130STEK"}
    for r in _jsonl(get, "veri/degisiklikler.jsonl"):
        if (r.get("liste") == "istek" and r.get("ne") == "yeni istek") or r.get("liste") == "fikir":
            continue
        if str(r.get("kim", "")).startswith("sen") and r.get("zaman", "") > limit and r.get("liste") in names:
            name = str(r.get("ad", r.get("id", "")))[:50]
            text = f"{name}: {r.get('ne', '')} {r.get('eski', '')} \u2192 {r.get('yeni', '')}"
            rows.append(
                {
                    "tur": names[r["liste"]],
                    "ozet": text[:200],
                    "ref": f"{r.get('liste')}:{r.get('id', '')}@{r.get('zaman', '')}:{r.get('ne', '')}",
                    "sistem": True,  # the internal change log: folded as system records, never shown as a request
                }
            )
    for x in _json(get, "veri/kart_isler.json", []):
        if x.get("durum") == "bekliyor":
            what = "Yeniden yap" if x.get("tip") == "yeniden" else "\u0130\u015f"
            rows.append(
                {
                    "tur": "KART \u0130\u015e\u0130",
                    "ozet": f"[{x.get('kart')}] {what}: {str(x.get('not', ''))[:140]}",
                    "ref": "kartis:" + str(x.get("id")),
                }
            )
    for x in _json(get, "veri/hizli_tarama.json", []):
        if x.get("mod") == "icerik" and isinstance(x.get("secim"), int) and not x.get("masaya_gitti"):
            ideas = (x.get("fikir") or {}).get("fikirler") or []
            if 0 <= x["secim"] < len(ideas):
                f = ideas[x["secim"]]
                rows.append(
                    {
                        "tur": "\u0130\u00c7ER\u0130K F\u0130KR\u0130",
                        "ozet": f"{(x.get('fikir') or {}).get('konu', '')[:60]} \u00b7 "
                        f"{f.get('tur', '')}: {f.get('baslik', '')[:90]}",
                        "ref": f"icfikir:{x['id']}:{x['secim']}",
                    }
                )
    for x in _json(get, "veri/is_fikirleri.json", []):
        if x.get("durum") == "secildi":
            rows.append(
                {
                    "tur": "\u0130\u015e F\u0130KR\u0130",
                    "ozet": f"{str(x.get('baslik', ''))[:90]} \u00b7 deneme: {str(x.get('deneme', ''))[:110]}",
                    "ref": "fikir:" + str(x.get("id")),
                }
            )
    for x in _json(get, "veri/istekler.json", []):
        if x.get("durum") == "bekliyor" and x.get("kaynak") == "Pano":
            rows.append(
                {"tur": "\u0130STEK", "ozet": str(x.get("metin", ""))[:200], "ref": "istek:" + str(x.get("id"))}
            )
    out, seen = [], set()
    for x in rows:
        if x["ref"] not in sent and x["ref"] not in seen:
            seen.add(x["ref"])
            out.append(x)
    return out


def scan_guard(get: Get) -> dict[str, Any] | None:
    tb = _json(get, "veri/tarama_bekci.json", {})
    if not tb:
        return None
    out = {k: tb.get(k) for k in ("zaman", "sizinti", "rutin_hata", "onay_bekleyen", "yanlis_klasor")}
    out["ornek"] = [
        str(x.get("yer", "")) + " " + str(x.get("kayit", "")) for x in (tb.get("sizinti_ayrinti") or [])[:3]
    ] + [str(x.get("rutin", "")) + ": " + str(x.get("hata", ""))[:70] for x in (tb.get("hata_ayrinti") or [])[-3:]]
    return out


def watchman_late(get: Get, now: datetime) -> int:
    z = (_json(get, "ayarlar/nabiz.json", {}).get("bekci") or {}).get("zaman")
    when = _iso(str(z)) if z else None
    if not when:
        return 0
    hours = (now - when).total_seconds() / 3600
    return int(hours) if hours > 2 else 0


def views(get: Get, now: datetime | None = None, lang: str = "tr") -> dict[str, Any]:
    now = now or datetime.now()
    projects = [p for p in _json(get, "veri/projeler.json", []) if isinstance(p, dict)]
    trail_all = _jsonl(get, "veri/karar_izi.jsonl")
    apply = _json(get, "veri/uygula.json", {})
    apply.setdefault("istekler", [])
    apply.setdefault("son_uygula", "")
    return {
        "rutinler": routines(get),
        "kural": rules(get),
        "karar_izi": trail_all[-50:],
        "nobetci": guard(get, trail_all, now),
        "telegram_tercih": telegram(get, now, lang),
        "takvim": calendar(get),
        "metrikler": metrics(get),
        "denetim": audit(get, now),
        "uygula": apply,
        "bekleyen_degisiklik": pending(get, projects, apply, now),
        "takili": stuck(projects, now),
        "tarama_bekci": scan_guard(get),
        "bekci_gecikti": watchman_late(get, now),
        "nabiz": [],  # which parts are late needs the old desk's schedule table; the routines carry their last run
    }
