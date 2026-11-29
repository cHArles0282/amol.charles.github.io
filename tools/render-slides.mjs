// Render Instagram carousel slides (1080x1350 JPEG) from build/slides.json.
// Usage: node tools/render-slides.mjs [topicId ...]   (no ids = all topics)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'build/slides.json'), 'utf8'));
const only = process.argv.slice(2).map(Number);
const topics = only.length ? data.topics.filter(t => only.includes(t.id)) : data.topics;

const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const CSS = `
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px}
body{font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased;position:relative;overflow:hidden}
.s{position:absolute;inset:0;padding:96px 96px 0;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;font-size:26px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.pill{padding:12px 22px;border-radius:999px}
.main{flex:1;display:flex;flex-direction:column;justify-content:center;padding-bottom:40px}
.foot{height:120px;display:flex;justify-content:space-between;align-items:center;font-size:26px;font-weight:500;border-top:2px solid;margin:0 -96px;padding:0 96px}
h1{font-family:'Inter Display',Inter,sans-serif;font-weight:800;letter-spacing:-.02em;line-height:1.08}
p{line-height:1.42}
ul,ol{list-style:none;display:flex;flex-direction:column;gap:26px;margin-top:52px}
li{display:flex;gap:28px;align-items:flex-start;line-height:1.35}
.mk{flex:none;width:58px;height:58px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:28px}
.mk.dot{width:20px;height:20px;border-radius:5px;margin:16px 19px 0}
/* cover */
.cover{background:#0B2545;color:#fff}
.cover .pill{background:#13C4A3;color:#0B2545}
.cover .num{color:#8FB3D9}
.cover h1{font-size:96px}
.cover p{font-size:40px;color:#C9D8EA;margin-top:44px;max-width:860px}
.cover .foot{border-color:#1F3D66;color:#8FB3D9}
.cover .swipe{color:#13C4A3;font-weight:700}
.stripes{position:absolute;right:-60px;top:0;bottom:0;width:420px;opacity:.07;
  background:repeating-linear-gradient(90deg,#fff 0 22px,transparent 22px 44px)}
.accent{width:120px;height:12px;background:#13C4A3;border-radius:6px;margin-bottom:48px}
/* content */
.body{background:#F6F4EF;color:#0B2545}
.body .pill{background:#E3EAF2;color:#0B2545}
.body .num{color:#5B6B80}
.body h1{font-size:72px}
.body p{font-size:42px;color:#2E3D52;margin-top:44px}
.body li{font-size:42px;color:#1E2D42}
.body .mk{background:#0B2545;color:#fff}
.body .mk.dot{background:#13C4A3}
.body .foot{border-color:#DCD7CC;color:#5B6B80}
.body .accent{background:#13C4A3}
/* cta */
.cta{background:#0E6E62;color:#fff}
.cta .pill{background:#fff;color:#0E6E62}
.cta .num{color:#BFE9E0}
.cta h1{font-size:84px}
.cta p{font-size:42px;color:#DDF5EF;margin-top:44px}
.cta .foot{border-color:#2A8A7D;color:#BFE9E0}
.cta .accent{background:#fff}
`;

function slideHTML(t, s, i, n) {
  const kind = i === 0 ? 'cover' : i === n - 1 ? 'cta' : 'body';
  const list = s.list ? `<${s.ordered ? 'ol' : 'ul'}>${s.list.map((x, k) =>
    `<li><span class="mk${s.ordered ? '' : ' dot'}">${s.ordered ? k + 1 : ''}</span><span>${esc(x)}</span></li>`).join('')}</${s.ordered ? 'ol' : 'ul'}>` : '';
  const right = kind === 'cover' ? `<span class="swipe">Swipe →</span>` : kind === 'cta' ? `<span>Full article · link in bio</span>` : `<span>${String(i + 1).padStart(2, '0')} / ${String(n).padStart(2, '0')}</span>`;
  const left = [data.handle, data.brand].filter(Boolean).map(esc).join(' · ');
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head>
<body><div class="s ${kind}">${kind === 'cover' ? '<div class="stripes"></div>' : ''}
<div class="top"><span class="pill">${esc(t.category)}</span><span class="num">#${t.num}</span></div>
<div class="main" id="main"><div class="accent"></div><h1>${esc(s.h)}</h1>${s.b ? `<p>${esc(s.b)}</p>` : ''}${list}</div>
<div class="foot"><span>${left}</span>${right}</div></div></body></html>`;
}

// Shrink text until the main block fits inside its box.
const FIT = () => {
  const main = document.getElementById('main');
  const els = [...main.querySelectorAll('h1,p,li')];
  const base = els.map(e => parseFloat(getComputedStyle(e).fontSize));
  let scale = 1;
  const over = () => main.scrollHeight > main.clientHeight + 1 || els.some(e => e.scrollWidth > e.clientWidth + 1);
  while (over() && scale > 0.5) {
    scale -= 0.04;
    els.forEach((e, k) => (e.style.fontSize = base[k] * scale + 'px'));
  }
  return { scale, overflow: over() };
};

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
const warnings = [];
for (const t of topics) {
  const dir = path.join(ROOT, 'assets/carousels', t.num);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  for (let i = 0; i < t.slides.length; i++) {
    await page.setContent(slideHTML(t, t.slides[i], i, t.slides.length), { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const r = await page.evaluate(FIT);
    if (r.overflow) warnings.push(`#${t.num} slide ${i + 1}: text still overflows`);
    else if (r.scale < 0.75) warnings.push(`#${t.num} slide ${i + 1}: text shrunk to ${Math.round(r.scale * 100)}%`);
    await page.screenshot({ path: path.join(dir, `${String(i + 1).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 88 });
  }
}
await browser.close();
console.log(`rendered ${topics.length} carousel(s)`);
if (warnings.length) console.log(warnings.join('\n'));
