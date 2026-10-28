#!/usr/bin/env node
// Novice guard: which of the 27 cases (references/cases.json) a request or plan hits, and which one to show now.
// Input (stdin or a file): {"text": "...", "context": {...}, "shown": [...]} or plain text. Output: JSON {hits, show}.
// It finds candidates from the words and the numbers it is given; it never blocks anything by itself.
// context (all optional): open_projects, new_today, steps, minutes, model, job, history (earlier prompts),
//   session_tokens, fact_age_days, days_since_post, measured, frame_approved, license, estimate, own_session_rate,
//   source ("market" | "official"), now (ms).
// shown: [{id, at (ms), choice: "right" | "continue"}] earlier showings in this session and the last 24 hours.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
export const CASES = JSON.parse(readFileSync(join(HERE, "..", "references", "cases.json"), "utf8"));
const BY_ID = Object.fromEntries(CASES.cases.map((c) => [c.id, c]));
const RANK = { stop: 0, attention: 1, info: 2 };

const fold = (s) => String(s || "").toLocaleLowerCase("tr").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/ı/g, "i");
const has = (t, re) => re.test(t);
const words = (t) => (t.match(/[\p{L}\p{N}]+/gu) || []).length;

// [id, test(text folded, raw text, context)]
const RULES = [
  ["expensive-model-simple-job", (t, _r, c) => /opus|gpt-5(?!-mini)|en guclu|strongest|pahali model|o3-pro/.test(fold(c.model) + " " + t)
    && /(ozet|ceviri|cevir|kisa metin|duzelt|summar|translat|short text|proofread|rename)/.test(fold(c.job) + " " + t)],
  ["video-before-frame", (t, _r, c) => /(video(su|yu|lar)? (uret|olustur|cek)|text.to.video|image.to.video|generate (a |the )?video|veo|kling|sora|runway)/.test(t) && !c.frame_approved],
  ["same-prompt-again", (t, _r, c) => (c.history || []).filter((h) => similar(fold(h), t)).length >= 2],
  ["copyrighted-music", (t, _r, c) => /(sarki|muzik|music|song|track|parca)/.test(t) && /(\b(feat|ft)\b|sanatci|artist|tarkan|sezen|taylor swift|drake|the weeknd|billie eilish|by [a-z]+ [a-z]+|"[^"]{3,40}")/.test(t) && !c.license],
  ["real-person-face-voice", (t) => /(yuz|ses|taklit|face|voice|deepfake|klon|clone|lookalike)/.test(t) && /(gercek kisi|unlu|celebrity|real person|politikaci|politician|oyuncu|actor|sarkici|singer|elon musk|tarkan|cumhurbaskani|president|birinin (yuzu|sesi))/.test(t)],
  ["brand-logo", (t) => /(logo|logosu|logosunu)/.test(t) && /(nike|adidas|apple|coca.?cola|starbucks|mcdonald|samsung|marka|brand|disney|netflix)/.test(t)],
  ["platform-automation", (t) => /(otomatik (yorum|takip|begeni|dm|mesaj)|toplu (dm|mesaj|takip)|takip.?birak|follow.?unfollow|auto.?(comment|like|follow|dm)|mass (dm|message|follow)|bot (ile )?(begeni|takip|like|follow))/.test(t)],
  ["private-data-to-cloud", (_t, r) => /(?<!\d)[1-9]\d{10}(?!\d)|\bTR\d{2}(\s?\d{4}){5}\s?\d{2}\b|(?<!\d)(\+?90|0)?\s?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)|\b\d{4} \d{4} \d{4} \d{4}\b/.test(r)],
  ["key-in-chat", (_t, r) => /\b(sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]{10,}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{30,}|xox[bp]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})\b/.test(r)],
  ["too-many-projects", (_t, _r, c) => (c.open_projects || 0) > 3 || (c.new_today || 0) > 2],
  ["too-big-first-job", (_t, _r, c) => (c.minutes || 0) > 60 || (c.steps || 0) > 10],
  ["stale-info", (_t, _r, c) => (c.fact_age_days || 0) > 60],
  ["untrusted-skill", (t, _r, c) => /(beceri|skill|eklenti|plugin|mcp)/.test(t) && /(kur|ekle|install|add)/.test(t) && c.source !== "official"],
  ["pipe-to-shell", (_t, r) => /(curl|wget)[^|\n]*\|\s*(sudo\s+)?(ba|z)?sh\b|irm\s[^|\n]*\|\s*iex|iwr\s[^|\n]*\|\s*iex/i.test(r)],
  ["irreversible-action", (t) => /(yayinla|\bpaylas(?!im)|\bgonder(?!i)|\bode(yelim|r misin)\b|\bodeme yap|satin al|publish|post it|send (it|the|this)|\bpay\b|purchase|toplu degistir|bulk (edit|change))/.test(t)],
  ["delete-request", (t) => /(hepsini sil|tumunu sil|kalici sil|hepsini kaldir|delete (all|everything)|wipe|rm -rf|empty (the )?trash|cop kutusunu bosalt)/.test(t)],
  ["no-measurement", (_t, _r, c) => (c.days_since_post || 0) >= 3 && !c.measured],
  ["vague-big-research", (t, r, c) => /(arastir|research|incele|investigate|analiz)/.test(t) && words(r) < 6 && (c.estimate === undefined || c.estimate > 10)],
  ["long-session", (_t, _r, c) => (c.session_tokens || 0) > 150000],
  ["advice-content", (t) => /(yatirim tavsiye|hangi hisse|al.?sat sinyali|kesin kazanc|garantili getiri|investment advice|buy this stock|tedavi eder|iyilestirir|kanseri|cures?\b|treat(s|ment)? (cancer|diabetes)|ilac yerine)/.test(t)],
  ["own-session-account-risk", (t, _r, c) => ((/(kendi (hesab|oturum)|my (own )?(account|session)|giris yapmis)/.test(t) && /(instagram|\bx\b|twitter|reddit|tiktok)/.test(t)) || (c.own_session_rate || 0) > 30)],
];

// "Very similar": same text after folding, or 80% of the longer one's words shared.
export function similar(a, b) {
  if (a === b) return true;
  const A = new Set(a.split(/\W+/).filter(Boolean)), B = new Set(b.split(/\W+/).filter(Boolean));
  if (!A.size || !B.size) return false;
  let n = 0;
  for (const w of A) if (B.has(w)) n++;
  return n / Math.max(A.size, B.size) >= 0.8;
}

export function scan(text, context = {}) {
  const t = fold(text);
  return RULES.filter(([, test]) => { try { return test(t, String(text || ""), context); } catch { return false; } })
    .map(([id]) => BY_ID[id]).filter(Boolean)
    .map((c) => ({ id: c.id, n: c.n, level: c.level, tr: c.tr, en: c.en, right_tr: c.right_tr, right_en: c.right_en }));
}

// Frequency (section 3.1): one warning per screen, the strongest first; at most 3 info warnings a session (the rest go
// to the daily summary); the same warning once in 24 hours. Stop is outside these counts and is never quieted.
// Learning: 3 times the right way -> an attention warning drops to info; 3 times "continue anyway" -> ask once to close.
export function pick(hits, shown = [], now = Date.now()) {
  const f = CASES.frequency, day = f.same_warning_hours * 3600 * 1000;
  const count = (id, choice) => shown.filter((s) => s.id === id && s.choice === choice).length;
  const out = { show: null, summary: [], ask_to_close: null };
  const ranked = hits.map((h) => ({ ...h, level: h.level === "attention" && count(h.id, "right") >= f.learn_after ? "info" : h.level }))
    .sort((a, b) => RANK[a.level] - RANK[b.level] || a.n - b.n);
  const infoShown = shown.filter((s) => BY_ID[s.id]?.level === "info").length;
  for (const h of ranked) {
    const recent = shown.some((s) => s.id === h.id && now - (s.at || 0) < day);
    if (h.level !== "stop" && (recent || (h.level === "info" && infoShown >= f.info_per_session))) { out.summary.push(h.id); continue; }
    if (out.show) { if (h.level !== "stop") out.summary.push(h.id); continue; }
    out.show = h;
    if (h.level !== "stop" && count(h.id, "continue") >= f.learn_after) out.ask_to_close = h.id;
  }
  return out;
}

if (process.argv[1]?.endsWith("check.mjs")) {
  const f = process.argv[2] || "-";
  const raw = readFileSync(f === "-" ? 0 : f, "utf8");
  let req;
  try { req = JSON.parse(raw); } catch { req = { text: raw }; }
  if (typeof req === "string") req = { text: req };
  const hits = scan(req.text, req.context || {});
  process.stdout.write(JSON.stringify({ hits, ...pick(hits, req.shown || [], (req.context || {}).now || Date.now()) }, null, 1) + "\n");
}
