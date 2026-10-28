// Prints every user-facing dictionary of the desk front end as JSON: {file: {tr: {...}, en: {...}}}.
// Each section file registers its words with sozlukEkle({en:{...}, tr:{...}}) before anything else, so a
// sandbox that only records that call is enough. Function values are called with sample arguments.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const web = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..', 'web');
const files = [...fs.readdirSync(path.join(web, 'bolumler')).filter(f => f.endsWith('.js')).map(f => 'bolumler/' + f),
  ...fs.readdirSync(web).filter(f => f.endsWith('.js') && !['cekirdek.js'].includes(f))];
const flat = v => typeof v === 'function' ? String((() => { try { return v(3, 'x', 'y'); } catch { return ''; } })()) : String(v);
const out = {};
for (const f of files) {
  const got = {};
  const ctx = vm.createContext(new Proxy({
    sozlukEkle: d => { for (const dil in d) for (const k in d[dil]) ((got[dil] ||= {})[k] = flat(d[dil][k])); },
    BOLUM: {}, console,
  }, { has: () => true, get: (t, k) => k in t ? t[k] : (k === Symbol.unscopables ? undefined : undefined) }));
  const src = fs.readFileSync(path.join(web, f), 'utf8');
  try { vm.runInContext(src, ctx, { filename: f }); } catch { /* only the dictionary matters */ }
  // a dictionary after the file's first DOM call is never reached above: run each sozlukEkle(...) call on its own,
  // ending at the first "})" after it that parses
  for (let i = src.indexOf('sozlukEkle({'); i >= 0; i = src.indexOf('sozlukEkle({', i + 1)) {
    for (let j = src.indexOf('})', i); j >= 0; j = src.indexOf('})', j + 1)) {
      try { new vm.Script(src.slice(i, j + 2)); } catch { continue; }
      try { vm.runInContext(src.slice(i, j + 2), ctx); } catch { /* a value needing the page */ }
      break;
    }
  }
  if (Object.keys(got).length) out[f] = got;
}
// core dictionary: cekirdek.js starts with `const S = {...};` before any DOM access
const core = fs.readFileSync(path.join(web, 'cekirdek.js'), 'utf8');
const start = core.indexOf('const S = '), end = core.indexOf('\nlet A = ');
if (start >= 0 && end > start) {
  const S = vm.runInNewContext(core.slice(start, end).replace('const S = ', 'S = ') + ';S', { S: null });
  out['cekirdek.js'] = Object.fromEntries(Object.entries(S).map(([d, o]) => [d, Object.fromEntries(Object.entries(o).map(([k, v]) => [k, flat(v)]))]));
}
process.stdout.write(JSON.stringify(out));
