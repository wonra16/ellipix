#!/usr/bin/env node
// Pattern scanner for the human-touch skill: lists candidate AI tells in Turkish and English text.
// It finds candidates for a reader to judge; it is a measurement, never a verdict on a text or a person.
// Usage: node check.mjs <file> [<file> ...]   (or "-" for stdin) · prints JSON: hits, weighted score per 100 words.
import { readFileSync } from "node:fs";

const L = "\\p{L}";
const w = (s) => `(?<![${L}])(?:${s})(?![${L}])`; // whole word with Turkish letters
// [id, regex source, weight] · weight 1 = acts on one sighting, 0.5 = weak alone
const PATTERNS = [
  ["dash", "[—–]| -- ", 0.5],
  ["bold_label", "^\\s*(?:[-*]|\\d+\\.)\\s+\\*\\*[^*\\n]{1,40}:\\*\\*", 0.5],
  ["emoji_heading", "^(?:#{1,6}\\s.*|\\s*(?:[-*]\\s+)?)\\p{Extended_Pictographic}", 1],
  // Turkish
  ["tr.not_x_but_y", `[${L}']+ değil, [${L}]|${w("sadece")} [^.\\n]{1,40}? değil|${w("değil")},? (?:aynı zamanda|bilakis)`, 1],
  ["tr.closer", `(?:İşte|Asıl) (?:fark|mesele|sır) bu|Mesele (?:tam da )?bu|^Ders: `, 1],
  ["tr.deep", `Asıl soru|${w("işin özü")}|${w("özünde")}|mesele aslında|aslında mesele`, 1],
  ["tr.runup", `Gelin (?:birlikte )?(?:bakalım|inceleyelim)|Hemen konuya gir|(?:Açık konuşmak|Dürüst olmak) gerekirse`, 1],
  ["tr.strawman", `Yanlış anlaşılmasın|Şunu söylemiyorum|İlk akla gelen`, 1],
  ["tr.mektedir", `[${L}]+(?:mekte|makta)(?:dır|dir)(?![${L}])`, 1],
  ["tr.copula", w("sahiptir|mevcuttur|olarak hizmet ver[${L}]*"), 1],
  ["tr.passive", `[${L}]+(?:ılmıştır|ilmiştir|ulmuştur|ülmüştür|nmıştır|nmiştir)(?![${L}])`, 0.5],
  ["tr.hedge", `muhtemelen [^.\\n]{0,30}olabilir|${w("bir ölçüde")}|belki de [^.\\n]{0,30}olabilir`, 0.5],
  ["tr.ai_words", w(`kritik|devrim niteliğinde|çığır açan|oyunun kurallarını|kusursuz|eşsiz|benzersiz|mükemmel|sinerji|katma değer|potansiyel[${L}]*`), 1],
  ["tr.significance", `büyük (?:bir )?(?:potansiyel|katkı|önem)|dönüm noktası|parlak (?:bir )?gelecek|maliyetini sıfırla|önemli bir rol`, 1],
  ["tr.generic", w("her zaman|herkes için|hiç kimse"), 0.5],
  ["tr.sales", `nefes kesici|büyüleyici|göz alıcı|kaçırılmayacak|hayatınızı kolaylaştır|bir tık uzağınızda`, 1],
  ["tr.authority", `${w("uzmanlar(?:a göre)?")}|araştırmalar gösteriyor|birçok kaynak`, 1],
  ["tr.triad", `[${L}]+, [${L}]+ ve [${L}]+`, 0.5],
  ["tr.title_case", `^#{1,6}[ \\t]+(?:\\p{Lu}\\p{Ll}*[ \\t]+){2,}\\p{Lu}\\p{Ll}*[ \\t]*$`, 0.5, "gmu"],
  ["tr.caps", `(?<![@_${L}])[A-ZÇĞİÖŞÜ]{5,}(?![._${L}])|!{2,}`, 0.5, "gmu"], // case matters here
  ["tr.calque", `günün sonunda|masaya getir|fark yarat|derinlemesine dal|göz atalım|emin olun|anlam ifade ed|bunu söyledikten sonra`, 1],
  ["tr.english_jargon", w(`pipeline[${L}']*|workflow[${L}']*|use case|insight|tutorial[${L}']*|prompt'la[${L}]*`), 0.5],
  ["tr.additionally", `^(?:Ayrıca|Bunun yanı sıra|Buna ek olarak)[, ]`, 0.5],
  ["tr.conclusion", `^(?:Sonuç olarak|Özetle|Kısacası|Toparlamak gerekirse)`, 1],
  ["tr.chat", `Tabii ki!|Elbette!|Harika (?:bir )?soru|Umarım (?:bu )?yardımcı olur|Başka bir şey ister misin|Kesinlikle haklısın`, 1],
  ["tr.cutoff", `mevcut bilgilere göre|son güncellememe göre|kamuya açık bilgi`, 1],
  ["tr.meta", `Aşağıdaki tablo|Bu bölümde [^.\\n]{0,30}(?:ele alacağız|inceleyeceğiz)`, 0.5],
  // English
  ["en.not_x_but_y", `\\bnot (?:just|only|merely) [^.\\n]{1,60}(?:\\bbut\\b|[,;] (?:it|this|that)(?:'s| is)\\b)|\\bit(?:'s| is) not [^.\\n]{1,40}[,;] it(?:'s| is)\\b|, not (?:the |a |just )?\\w+(?: \\w+)?\\.|\\brather than\\b`, 1],
  ["en.closer", `that'?s the real|let that sink in|read that again|that distinction matters|the message was clear|\\bNo \\w+\\. No \\w+\\.`, 1],
  ["en.deep", `at its core|the real question|what really matters|the heart of the matter|\\bfundamentally\\b`, 1],
  ["en.runup", `let'?s (?:dive|explore|break (?:it|this) down)|here'?s the thing|here'?s what you need to know|without further ado|\\bhonestly\\?`, 1],
  ["en.strawman", `to be clear|i'?m not saying|don'?t get me wrong|you might think|a tempting approach`, 1],
  ["en.triad", `\\b\\w+, \\w+,? and \\w+\\b`, 0.5],
  ["en.hedge", `could potentially|might arguably|may possibly`, 0.5],
  ["en.ai_words", `\\b(?:delve|crucial|pivotal|robust|seamless(?:ly)?|leverag(?:e|ing)|landscape|tapestry|testament|showcas(?:e|ing)|underscor(?:e|es|ing)|vibrant|meticulous(?:ly)?|intricate|enhanc(?:e|es|ing)|garner|foster(?:ing)?|additionally|effortless(?:ly)?)\\b`, 1],
  ["en.significance", `pivotal moment|plays? an? (?:key|crucial|vital) role|setting the stage|the future looks bright|exciting times|indelible|evolving landscape`, 1],
  ["en.ing_rider", `, (?:highlighting|underscoring|emphasizing|showcasing|reflecting|symbolizing|fostering)\\b`, 1],
  ["en.sales", `\\b(?:nestled|breathtaking|stunning|groundbreaking|game[- ]chang(?:er|ing)|must-(?:try|visit|have)|unlock|supercharge|in the heart of)\\b`, 1],
  ["en.authority", `experts (?:say|argue|believe)|studies show|industry reports|\\bobservers\\b`, 1],
  ["en.copula", `\\b(?:serves as|stands as|boasts|functions as)\\b`, 1],
  ["en.chat", `great question|\\bcertainly!|\\bof course!|i hope this helps|let me know if|would you like me to|happy to help`, 1],
  ["en.cutoff", `as of my last|my training data|not publicly available|based on available information`, 1],
  ["en.meta", `the table below|this section (?:covers|explains)|in this (?:article|post), we`, 0.5],
].map(([id, src, weight, flags = "gimu"]) => ({ id, weight, re: new RegExp(src, flags) }));

const CASUAL = new RegExp(w(`bi|baya|falan|filan|valla(?:hi)?|harbi|kanka|napıyo[${L}]*|nası|yapcaz|olcak|aynen`), "giu");

// Code, inline code and links are never prose: blank them out but keep line numbers.
function prose(text) {
  return text
    .replace(/```[\s\S]*?```/g, (m) => m.replace(/[^\n]/g, " "))
    .replace(/`[^`\n]*`/g, (m) => " ".repeat(m.length))
    .replace(/https?:\/\/\S+/g, (m) => " ".repeat(m.length));
}

export function scan(text) {
  const body = prose(text);
  const lineAt = (i) => body.slice(0, i).split("\n").length;
  const hits = [];
  for (const p of PATTERNS) {
    for (const m of body.matchAll(p.re)) hits.push({ id: p.id, weight: p.weight, line: lineAt(m.index), match: m[0].trim() });
  }
  // One lonely colloquial word in otherwise tidy prose reads as added-on warmth: either the whole text talks that way or none of it.
  const casual = [...body.matchAll(CASUAL)];
  const words0 = (body.match(/[\p{L}\p{N}']+/gu) || []).length;
  if (casual.length === 1 && words0 >= 30) hits.push({ id: "tr.register_mix", weight: 1, line: lineAt(casual[0].index), match: casual[0][0].trim() });
  hits.sort((a, b) => a.line - b.line || a.id.localeCompare(b.id));
  const words = (body.match(/[\p{L}\p{N}']+/gu) || []).length;
  const weighted = hits.reduce((s, h) => s + h.weight, 0);
  return { words, hits, weighted, per_100_words: words ? Math.round((weighted / words) * 1000) / 10 : 0 };
}

if (process.argv[1]?.endsWith("check.mjs")) {
  const files = process.argv.slice(2);
  if (!files.length) {
    process.stderr.write("usage: node check.mjs <file> [<file> ...]  (\"-\" reads stdin)\n");
    process.exit(2);
  }
  const out = files.map((f) => ({ file: f, ...scan(readFileSync(f === "-" ? 0 : f, "utf8")) }));
  process.stdout.write(JSON.stringify(out.length === 1 ? out[0] : out, null, 1) + "\n");
}
