// Carousel renderer, v2 designs. Same _carousels/NNN.json copy, new looks.
// Usage: node scripts/render_carousel_v2.js 010 outDir [lightpath|blueprint]
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const SERIES = '100 Days of Fiber';
const W = 1080, H = 1350;
const ACCENTS = { 1: '#ffb454', 2: '#ff9f43', 3: '#b8e04a', 4: '#3ee6d0', 5: '#a98bff', 6: '#4cb6ff', 7: '#ff7eb6', 8: '#5be38f', 9: '#ffd23f', 10: '#f7c873' };

const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const img = p => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(ROOT, p)).toString('base64');
// Highlight numbers with units (0.35 dB/km, 1:32, 40 inches, 600 lbf ...) so key facts pop.
const hl = s => esc(s).replace(/(\b\d(?:[\d,.:]*\d)?(?:\s?(?:dB\/km|dBm|dB|km|nm|mm|µm|microns?|inches|ft|m|%|lbf|lb|Gbps|Mbps|GHz|MHz|psf|°F))?)/g, '<b class="hl">$1</b>');

const FONTS = `@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&family=JetBrains+Mono:wght@400;700;800&display=swap');`;

/* ---------------- Style 1: Light Path ---------------- */
// A glowing fiber runs through the whole carousel. Its height at each slide edge is shared with the
// neighbouring slide, so the line continues as you swipe, and a light pulse moves along it slide by slide.
const edgeY = k => Math.round(1165 + 70 * Math.sin(k * 1.9));
const bez = (t, a, b, c, d) => (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d;

function lightCss(ac) {
  return `${FONTS}:root{--ac:${ac}}*{margin:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;overflow:hidden;font-family:Inter,'DejaVu Sans',sans-serif;color:#fff;
 background:radial-gradient(900px 700px at 85% 8%, color-mix(in srgb,var(--ac) 22%,transparent), transparent 70%),
 radial-gradient(700px 600px at 0% 100%, color-mix(in srgb,var(--ac) 12%,transparent), transparent 70%),#07090f}
.s{position:relative;width:${W}px;height:${H}px;padding:190px 110px 0}
.top{position:absolute;left:110px;right:110px;top:70px;display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:600;letter-spacing:3px;text-transform:uppercase;color:rgba(255,255,255,.6)}
.top b{color:var(--ac)}
.bar{position:absolute;left:110px;right:110px;top:122px;height:6px;border-radius:3px;background:rgba(255,255,255,.1)}
.bar i{display:block;height:100%;border-radius:3px;background:var(--ac);box-shadow:0 0 18px var(--ac)}
.ghost{position:absolute;right:70px;top:150px;font-size:300px;font-weight:900;line-height:1;color:transparent;-webkit-text-stroke:3px color-mix(in srgb,var(--ac) 45%,transparent);opacity:.55}
h1{font-size:92px;line-height:1.02;font-weight:900;letter-spacing:-1.5px;margin-top:150px;position:relative}
h1 .u{color:var(--ac);text-shadow:0 0 40px color-mix(in srgb,var(--ac) 50%,transparent)}
p{font-size:50px;line-height:1.36;color:rgba(255,255,255,.82);margin-top:56px;max-width:860px}
.hl{color:var(--ac);font-weight:800;text-shadow:0 0 22px color-mix(in srgb,var(--ac) 60%,transparent)}
svg.fiber{position:absolute;left:0;top:0;pointer-events:none}
.cover .ph{position:absolute;inset:0;background-size:cover;background-position:center;filter:saturate(1.1) contrast(1.05) brightness(.85)}
.cover .tint{position:absolute;inset:0;background:linear-gradient(135deg,color-mix(in srgb,var(--ac) 35%,transparent),transparent 45%);mix-blend-mode:screen}
.cover .fade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,9,15,.65) 0,rgba(7,9,15,0) 18%,rgba(7,9,15,0) 38%,rgba(7,9,15,.85) 58%,#07090f 72%)}
.cover .txt{position:absolute;left:110px;right:110px;top:620px}
.cover h1{font-size:118px;margin-top:0}
.cover p{font-size:46px}
.sticker{position:absolute;right:90px;top:200px;width:250px;height:250px;border-radius:50%;background:var(--ac);color:#07090f;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-12deg);box-shadow:0 0 60px color-mix(in srgb,var(--ac) 60%,transparent);font-weight:900}
.sticker small{font-size:30px;letter-spacing:3px}.sticker span{font-size:110px;line-height:.9}.sticker em{font-style:normal;font-size:26px;letter-spacing:2px}
.swipe{position:absolute;right:110px;bottom:70px;font-size:40px;font-weight:800;color:var(--ac)}
.stake h1{font-size:110px;margin-top:230px}
.card{margin-top:60px;background:#fff;border-radius:28px;padding:26px;height:580px;display:flex;align-items:center;box-shadow:0 0 0 4px var(--ac),0 0 70px color-mix(in srgb,var(--ac) 40%,transparent)}
.card img{width:100%;max-height:100%;object-fit:contain}
.rows{margin-top:56px;display:flex;flex-direction:column;gap:16px}
.row{display:grid;gap:18px;align-items:center;background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.08);border-radius:20px;padding:22px 28px;font-size:38px;line-height:1.2}
.row.head{background:none;border:none;padding:0 28px;font-size:28px;letter-spacing:2px;text-transform:uppercase;color:var(--ac);font-weight:700}
.row > :first-child{font-weight:800}
.note{font-size:30px;color:rgba(255,255,255,.55);margin-top:28px}
ol{list-style:none;margin-top:56px}
li{display:flex;gap:30px;align-items:center;font-size:46px;font-weight:600;padding:18px 0}
li:before{content:'';flex:none;width:44px;height:44px;border-radius:50%;background:var(--ac) url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M5 12l5 5 9-10' fill='none' stroke='%2307090f' stroke-width='3.4' stroke-linecap='round' stroke-linejoin='round'/></svg>") center/70% no-repeat;box-shadow:0 0 20px var(--ac)}
.num{width:118px;height:118px;border-radius:50%;background:var(--ac);color:#07090f;font-size:62px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-top:30px;box-shadow:0 0 50px color-mix(in srgb,var(--ac) 55%,transparent)}
.num + h1{margin-top:48px}
.stat .big{font-size:200px;font-weight:900;line-height:1;letter-spacing:-6px;margin-top:150px;color:var(--ac);text-shadow:0 0 60px color-mix(in srgb,var(--ac) 60%,transparent);white-space:nowrap}
.stat h1{font-size:72px;margin-top:40px}
.stat p{font-size:46px;margin-top:36px}
.pcard{position:absolute;right:100px;top:200px;width:340px;height:420px;border-radius:30px;background-size:cover;background-position:center;transform:rotate(5deg);box-shadow:0 0 0 6px var(--ac),0 30px 80px rgba(0,0,0,.6)}
.who{font-size:34px;font-weight:700;margin-top:46px;color:#fff}.who b{color:var(--ac)}
.cta{text-align:left}
.cta .big{font-size:172px;font-weight:900;line-height:.92;letter-spacing:-5px;margin-top:70px;color:var(--ac);text-shadow:0 0 50px color-mix(in srgb,var(--ac) 55%,transparent)}
.cta h1{font-size:64px;margin-top:150px}
.cta .arrow{position:absolute;right:120px;bottom:150px;width:170px;height:170px}
`;
}

function lightSlide(s, i, n, data, ac) {
  const y0 = edgeY(i), y1 = edgeY(i + 1), t = (i + 0.5) / n;
  const px = Math.round(bez(t, 0, 360, 720, W)), py = Math.round(bez(t, y0, y0, y1, y1));
  const d = `M0 ${y0} C360 ${y0} 720 ${y1} ${W} ${y1}`;
  const fiber = `<svg class="fiber" width="${W}" height="${H}"><defs><filter id="g"><feGaussianBlur stdDeviation="10"/></filter></defs>
    <path d="${d}" stroke="${ac}" stroke-width="22" fill="none" opacity=".45" filter="url(#g)"/>
    <path d="${d}" stroke="${ac}" stroke-width="7" fill="none"/><path d="${d}" stroke="#fff" stroke-width="2" fill="none" opacity=".8"/>
    <circle cx="${px}" cy="${py}" r="34" fill="${ac}" opacity=".35" filter="url(#g)"/><circle cx="${px}" cy="${py}" r="13" fill="#fff"/></svg>`;
  const top = `<div class="top"><span>${esc(SERIES)} · <b>Day ${data.post}</b></span><span>${i + 1}/${n}</span></div><div class="bar"><i style="width:${Math.round(100 * (i + 1) / n)}%"></i></div>`;
  const ghost = `<div class="ghost">${String(i + 1).padStart(2, '0')}</div>`;
  switch (s.type) {
    case 'cover': {
      const words = esc(s.title).split(' '); const last = words.pop();
      const ph = data.cover_image ? `<div class="ph" style="background-image:url('${img(data.cover_image)}')"></div><div class="tint"></div><div class="fade"></div>` : '';
      return `<div class="s cover">${ph}${top}<div class="sticker"><small>DAY</small><span>${data.post}</span><em>OF 100</em></div>
        <div class="txt"><h1>${words.join(' ')} <span class="u">${last}</span></h1><p>${esc(s.sub || '')}</p></div><div class="swipe">Swipe →</div>${fiber}</div>`;
    }
    case 'stake': return `<div class="s stake">${top}${ghost}<h1>${hl(s.title)}</h1><p>${hl(s.body)}</p>${fiber}</div>`;
    case 'diagram': return `<div class="s">${top}<h1 style="margin-top:40px">${esc(s.title)}</h1><div class="card"><img src="${img(s.image)}"></div>${fiber}</div>`;
    case 'table': {
      const cols = `grid-template-columns:${s.head.map((_, k) => k === 0 ? '1.25fr' : '1fr').join(' ')}`;
      return `<div class="s">${top}${ghost}<h1>${esc(s.title)}</h1><div class="rows"><div class="row head" style="${cols}">${s.head.map(h => `<span>${esc(h)}</span>`).join('')}</div>${
        s.rows.map(r => `<div class="row" style="${cols}">${r.map(c => `<span>${hl(c)}</span>`).join('')}</div>`).join('')}</div>${s.note ? `<div class="note">${esc(s.note)}</div>` : ''}${fiber}</div>`;
    }
    case 'recap': return `<div class="s">${top}${ghost}<h1>${esc(s.title)}</h1><ol>${s.items.map(x => `<li><span>${hl(x)}</span></li>`).join('')}</ol>${fiber}</div>`;
    case 'cta': return `<div class="s cta">${top}${data.cover_image ? `<div class="pcard" style="background-image:url('${img(data.cover_image)}')"></div>` : ''}<div class="big">SAVE<br>THIS.</div><h1>${esc(s.title.replace(/^Save this /i, '').replace(/^for /, 'For '))}</h1><p>Follow along for all 100 days.</p><div class="who">Amol Charles · <b>${esc(SERIES)}</b></div>
      <svg class="arrow" viewBox="0 0 100 100"><path d="M15 15 C 60 20, 80 45, 82 82" stroke="${ac}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M66 70 L82 86 L96 66" stroke="${ac}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>${fiber}</div>`;
    default:
      if (s._stat) return `<div class="s stat">${top}<div class="big">${esc(s._stat)}</div><h1>${esc(s.title)}</h1><p>${hl(s.body)}</p>${fiber}</div>`;
      return `<div class="s">${top}<div class="num">${s._num}</div><h1>${esc(s.title)}</h1><p>${hl(s.body)}</p>${fiber}</div>`;
  }
}

/* ---------------- Style 2: Blueprint ---------------- */
function blueCss(ac) {
  return `${FONTS}:root{--ac:${ac}}*{margin:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;overflow:hidden;font-family:Inter,'DejaVu Sans',sans-serif;color:#eaf2ff;
 background:#0d3b7a;background-image:linear-gradient(rgba(255,255,255,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.07) 2px,transparent 2px),linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
 background-size:120px 120px,120px 120px,24px 24px,24px 24px}
.s{position:relative;width:${W}px;height:${H}px;padding:150px 100px 0}
.frame{position:absolute;inset:40px;border:3px solid rgba(255,255,255,.75)}
.frame:after{content:'';position:absolute;inset:10px;border:1px solid rgba(255,255,255,.35)}
.mono{font-family:'JetBrains Mono','DejaVu Sans Mono',monospace}
.tag{font-size:30px;letter-spacing:4px;text-transform:uppercase;color:var(--ac);font-weight:700}
h1{font-size:86px;line-height:1.05;font-weight:900;margin-top:26px;color:#fff}
.dim{display:flex;align-items:center;gap:16px;margin-top:40px;color:rgba(255,255,255,.7);font-size:26px}
.dim i{flex:1;height:2px;background:rgba(255,255,255,.7);position:relative}
.dim i:before,.dim i:after{content:'';position:absolute;top:-9px;width:2px;height:20px;background:rgba(255,255,255,.7)}.dim i:before{left:0}.dim i:after{right:0}
p{font-size:48px;line-height:1.38;margin-top:44px;color:#eaf2ff}
.hl{color:var(--ac);font-weight:800}
.callout{position:relative;margin-top:60px;border:3px dashed var(--ac);border-radius:16px;padding:34px 40px;background:rgba(5,25,60,.55)}
.callout:before{content:attr(data-n);position:absolute;left:-30px;top:-30px;width:60px;height:60px;border-radius:50%;background:var(--ac);color:#0d3b7a;font:800 30px 'JetBrains Mono',monospace;display:flex;align-items:center;justify-content:center}
.tb{position:absolute;right:40px;bottom:40px;width:560px;border-top:3px solid rgba(255,255,255,.75);border-left:3px solid rgba(255,255,255,.75);display:grid;grid-template-columns:1fr 1fr;background:#0d3b7a}
.tb div{padding:12px 18px;border-right:1px solid rgba(255,255,255,.4);border-bottom:1px solid rgba(255,255,255,.4);font-size:20px;color:rgba(255,255,255,.65);letter-spacing:1px}
.tb b{display:block;font:800 30px 'JetBrains Mono',monospace;color:#fff;letter-spacing:0;margin-top:4px}
.tb .wide{grid-column:span 2}.tb .wide b{color:var(--ac)}
.cover .view{position:absolute;left:100px;right:100px;top:150px;height:540px;border:3px solid #fff;background-size:cover;background-position:center;filter:saturate(.7)}
.cover .view:after{content:'DETAIL A';position:absolute;left:0;top:-48px;font:700 26px 'JetBrains Mono',monospace;letter-spacing:4px;color:#fff}
.cross{position:absolute;width:60px;height:60px;border-color:var(--ac);border-style:solid}
.cover .txt{position:absolute;left:100px;right:100px;top:740px}
.cover h1{font-size:90px}
.stamp{position:absolute;right:120px;top:120px;transform:rotate(-10deg);border:6px solid var(--ac);color:var(--ac);padding:14px 26px;font:800 40px 'JetBrains Mono',monospace;letter-spacing:4px;border-radius:10px;background:rgba(13,59,122,.6)}
.card{margin-top:50px;background:#fff;border:3px solid #fff;height:740px;display:flex;align-items:center;padding:20px}
.card img{width:100%;max-height:100%;object-fit:contain}
table{width:100%;border-collapse:collapse;margin-top:56px;font-size:38px;border:3px solid rgba(255,255,255,.8)}
th{font:700 26px 'JetBrains Mono',monospace;letter-spacing:2px;text-transform:uppercase;color:#0d3b7a;background:var(--ac);text-align:left;padding:16px 20px}
td{padding:20px;border:1px solid rgba(255,255,255,.45);line-height:1.2}
td:first-child{font-weight:800}
.note{font-size:28px;color:rgba(255,255,255,.6);margin-top:22px}
ol{list-style:none;margin-top:50px;counter-reset:n}
li{counter-increment:n;display:flex;gap:28px;align-items:baseline;font-size:46px;padding:18px 0;border-bottom:2px dashed rgba(255,255,255,.35)}
li:before{content:counter(n,decimal-leading-zero);font:800 38px 'JetBrains Mono',monospace;color:var(--ac)}
.cta h1{font-size:100px;margin-top:180px}
.cta .rev{margin-top:50px;font:700 34px 'JetBrains Mono',monospace;color:var(--ac);letter-spacing:2px}
`;
}

function blueSlide(s, i, n, data) {
  const tb = `<div class="tb"><div class="wide">PROJECT<b>${esc(SERIES.toUpperCase())}</b></div><div>DAY<b>${String(data.post).padStart(3, '0')}</b></div><div>SHEET<b>${i + 1} OF ${n}</b></div></div>`;
  const tag = `<div class="tag mono">${esc(data.day_label)} · Day ${data.post}</div>`;
  const dim = `<div class="dim mono"><i></i><span>SEC ${String(i + 1).padStart(2, '0')}</span><i></i></div>`;
  const wrap = inner => `<div class="s"><div class="frame"></div>${inner}${tb}</div>`;
  switch (s.type) {
    case 'cover': {
      const view = data.cover_image ? `<div class="view" style="background-image:url('${img(data.cover_image)}')"></div>` :
        `<div class="view" style="background:rgba(255,255,255,.04);display:flex;align-items:center;justify-content:center"><span class="mono" style="font-size:300px;font-weight:800;color:var(--ac);opacity:.9">${String(data.post).padStart(2, '0')}</span></div>`;
      const c = (l, t, b) => `<div class="cross" style="left:${l}px;top:${t}px;border-width:${b}"></div>`;
      return `<div class="s cover"><div class="frame"></div>${view}${c(86, 136, '6px 0 0 6px')}${c(934, 136, '6px 6px 0 0')}${c(86, 644, '0 0 6px 6px')}${c(934, 644, '0 6px 6px 0')}
        <div class="stamp">REV ${String.fromCharCode(64 + Math.min(26, Math.ceil(data.post / 4)))}</div>
        <div class="txt">${tag}<h1>${esc(s.title)}</h1><p style="font-size:40px;margin-top:24px">${esc(s.sub || '')} →</p></div>${tb}</div>`;
    }
    case 'stake': return wrap(`${tag}<h1 style="font-size:100px;margin-top:120px">${hl(s.title)}</h1><div class="callout" data-n="!"><p style="margin:0">${hl(s.body)}</p></div>`);
    case 'diagram': return wrap(`${tag}<h1>${esc(s.title)}</h1><div class="card"><img src="${img(s.image)}"></div>`);
    case 'table': return wrap(`${tag}<h1>${esc(s.title)}</h1><table><tr>${s.head.map(h => `<th>${esc(h)}</th>`).join('')}</tr>${
      s.rows.map(r => `<tr>${r.map(c => `<td>${hl(c)}</td>`).join('')}</tr>`).join('')}</table>${s.note ? `<div class="note mono">NOTE: ${esc(s.note)}</div>` : ''}`);
    case 'recap': return wrap(`${tag}<h1>${esc(s.title)}</h1><ol>${s.items.map(x => `<li><span>${hl(x)}</span></li>`).join('')}</ol>`);
    case 'cta': return wrap(`<div class="s cta" style="padding:0">${tag}<h1>${esc(s.title)}</h1><div class="rev">▸ SAVE TO YOUR FIELD KIT<br>▸ FULL ARTICLE: LINK IN BIO<br>▸ ${n} SHEETS · DAY ${data.post} OF 100</div></div>`);
    default: return wrap(`${tag}<h1>${esc(s.title)}</h1>${dim}<div class="callout" data-n="${i}"><p style="margin:0">${hl(s.body)}</p></div>`);
  }
}

/* ---------------- Style 3: Cross-Section (light, editorial) ---------------- */
// A fiber cross-section (coating, cladding, core) is split across every slide boundary: the right half
// ends one slide and the left half opens the next, so each swipe completes the circle.
const ACCENTS_LIGHT = { 1: '#d9731f', 2: '#e8590c', 3: '#5c940d', 4: '#0c8599', 5: '#6741d9', 6: '#1971c2', 7: '#c2255c', 8: '#d9731f', 9: '#0c8599', 10: '#e8590c' }; // days 71-100: orange, blue, orange
const PAPER = '#f5f0e6', INK = '#121212';
const boundaryY = k => (k % 2 ? 1150 : 1215);

function sectionCss(ac) {
  return `${FONTS}:root{--ac:${ac}}*{margin:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;overflow:hidden;font-family:Inter,'DejaVu Sans',sans-serif;color:${INK};background:${PAPER};
 background-image:radial-gradient(rgba(0,0,0,.05) 1.2px,transparent 1.4px);background-size:22px 22px}
.s{position:relative;width:${W}px;height:${H}px;padding:180px 100px 0}
.top{position:absolute;left:100px;right:100px;top:70px;display:flex;justify-content:space-between;align-items:center;font-size:28px;font-weight:800;letter-spacing:3px;text-transform:uppercase}
.top .pill{background:${INK};color:${PAPER};padding:10px 20px;border-radius:40px}
.top .pill b{color:var(--ac)}
.top .pg{font-family:'JetBrains Mono',monospace;font-size:30px}
h1{font-size:94px;line-height:1;font-weight:900;letter-spacing:-2.5px;margin-top:40px}
h1 .u{color:var(--ac)}
p{font-size:48px;line-height:1.38;color:#2b2b2b;margin-top:44px;max-width:880px}
.hl{font-weight:800;background:linear-gradient(transparent 55%, color-mix(in srgb,var(--ac) 38%,transparent) 55%);padding:0 4px}
svg.xs{position:absolute;left:0;top:0;pointer-events:none}
.idx{font-size:200px;font-weight:900;line-height:.85;letter-spacing:-8px;color:transparent;-webkit-text-stroke:4px var(--ac);margin-top:90px}
.idx ~ p{font-size:54px}
.rule{width:140px;height:14px;background:var(--ac);margin-top:44px}
/* cover */
.cover .win{position:absolute;left:100px;right:100px;top:160px;height:600px;border-radius:36px;background-size:cover;background-position:center;border:6px solid ${INK};box-shadow:22px 22px 0 var(--ac)}
.cover .win.empty{background:${INK};display:flex;align-items:center;justify-content:center}
.cover .txt{position:absolute;left:100px;right:100px;top:810px}
.cover h1{font-size:104px;margin-top:0}
.cover p{font-size:40px;margin-top:22px}
.tag{position:absolute;right:70px;top:120px;background:var(--ac);color:#fff;font-weight:900;padding:16px 26px;border:5px solid ${INK};border-radius:18px;transform:rotate(6deg);font-size:44px;box-shadow:8px 8px 0 ${INK}}
.tag small{display:block;font-size:22px;letter-spacing:3px}
.swipe{display:inline-block;margin-top:26px;font-size:34px;font-weight:900;background:${INK};color:${PAPER};padding:12px 26px;border-radius:40px}
/* inverted slides */
.inv{background:var(--ac);color:#fff}
.inv .top .pill{background:#fff;color:${INK}}.inv .top .pill b{color:${INK}}
.inv p{color:rgba(255,255,255,.95)}
.inv .hl{background:none;color:${INK};padding:0}
.stat .big{font-size:230px;font-weight:900;letter-spacing:-9px;line-height:.9;margin-top:150px;color:${INK};white-space:nowrap}
.stat h1{font-size:76px;margin-top:40px;color:#fff}
/* diagram, table, recap */
.paper{position:relative;margin-top:56px;background:#fff;padding:26px;height:600px;display:flex;align-items:center;border:4px solid ${INK};box-shadow:14px 14px 0 var(--ac);transform:rotate(-1.2deg)}
.paper img{width:100%;max-height:100%;object-fit:contain}
.tape{position:absolute;width:170px;height:46px;background:rgba(255,230,150,.85);top:-24px}
table{width:100%;border-collapse:collapse;margin-top:50px;font-size:38px;border-top:8px solid ${INK};border-bottom:8px solid ${INK}}
th{text-align:left;font-size:24px;letter-spacing:3px;text-transform:uppercase;color:var(--ac);padding:22px 14px 14px 0}
td{padding:20px 14px 20px 0;border-top:2px solid rgba(0,0,0,.15);line-height:1.2}
td:first-child{font-weight:900}
.note{font-size:28px;color:#555;margin-top:18px}
ol{list-style:none;margin-top:40px;counter-reset:n}
li{counter-increment:n;display:flex;gap:26px;align-items:center;font-size:44px;font-weight:700;padding:16px 0;border-bottom:3px solid ${INK}}
li:before{content:counter(n);flex:none;width:62px;height:62px;border-radius:50%;background:var(--ac);color:#fff;font-size:32px;font-weight:900;display:flex;align-items:center;justify-content:center}
/* cta */
.cta .big{font-size:190px;font-weight:900;letter-spacing:-8px;line-height:.88;margin-top:90px;color:${INK}}
.cta h1{font-size:66px;margin-top:40px;color:#fff}
.cta .who{margin-top:40px;font-size:34px;font-weight:800;color:${INK}}
.cta .pcard{position:absolute;right:90px;top:170px;width:330px;height:410px;border-radius:26px;background-size:cover;background-position:center;border:6px solid ${INK};transform:rotate(-5deg);box-shadow:14px 14px 0 ${INK}}
.cta .mark{display:inline-flex;align-items:center;gap:18px;margin-top:40px;background:${INK};color:#fff;font-size:36px;font-weight:800;padding:18px 30px;border-radius:50px}
`;
}

function fiberHalf(x, y, ac, inverted) {
  // concentric rings: coating, buffer, cladding, core
  // identical on plain and inverted slides, so both halves always match; the ink outline keeps it visible on accent
  const ring = [ac, INK, PAPER, ac];
  return `<circle cx="${x}" cy="${y}" r="165" fill="${ring[0]}" stroke="${INK}" stroke-width="7"/><circle cx="${x}" cy="${y}" r="120" fill="${ring[1]}"/>
    <circle cx="${x}" cy="${y}" r="78" fill="${ring[2]}"/><circle cx="${x}" cy="${y}" r="26" fill="${ring[3]}"/>`;
}

function sectionSlide(s, i, n, data, ac) {
  const inv = s.type === 'cta' || !!s._stat;
  const parts = [];
  if (i > 0) parts.push(fiberHalf(0, boundaryY(i), ac, inv));
  if (i < n - 1) parts.push(fiberHalf(W, boundaryY(i + 1), ac, inv));
  const xs = `<svg class="xs" width="${W}" height="${H}">${parts.join('')}</svg>`;
  const top = `<div class="top"><span class="pill">${esc(SERIES)} · <b>Day ${data.post}</b></span><span class="pg">${String(i + 1).padStart(2, '0')}/${String(n).padStart(2, '0')}</span></div>`;
  switch (s.type) {
    case 'cover': {
      const words = esc(s.title).split(' '); const last = words.pop();
      const win = data.cover_image ? `<div class="win" style="background-image:url('${img(data.cover_image)}')"></div>`
        : `<div class="win empty"><svg width="440" height="440" viewBox="-220 -220 440 440">${fiberHalf(0, 0, ac, false).replace(/r="165"/, 'r="200"').replace(/r="120"/, 'r="150"').replace(/r="78"/, 'r="100"').replace(/r="26"/, 'r="38"')}</svg></div>`;
      return `<div class="s cover">${top}${win}<div class="tag"><small>DAY</small>${data.post}/100</div>
        <div class="txt"><h1>${words.join(' ')} <span class="u">${last}</span></h1><p>${esc(s.sub || '')}</p><span class="swipe">Swipe →</span></div>${xs}</div>`;
    }
    case 'stake': return `<div class="s">${top}<h1 style="font-size:112px;margin-top:150px">${hl(s.title)}</h1><div class="rule"></div><p>${hl(s.body)}</p>${xs}</div>`;
    case 'diagram': return `<div class="s">${top}<h1>${esc(s.title)}</h1><div class="paper"><span class="tape" style="left:60px;transform:rotate(-6deg)"></span><span class="tape" style="right:60px;transform:rotate(5deg)"></span><img src="${img(s.image)}"></div>${xs}</div>`;
    case 'table': return `<div class="s">${top}<h1>${esc(s.title)}</h1><table><tr>${s.head.map(h => `<th>${esc(h)}</th>`).join('')}</tr>${
      s.rows.map(r => `<tr>${r.map(c => `<td>${hl(c)}</td>`).join('')}</tr>`).join('')}</table>${s.note ? `<div class="note">${esc(s.note)}</div>` : ''}${xs}</div>`;
    case 'recap': return `<div class="s">${top}<h1>${esc(s.title)}</h1><ol>${s.items.map(x => `<li><span>${hl(x)}</span></li>`).join('')}</ol>${xs}</div>`;
    case 'cta': return `<div class="s cta inv">${top}${data.cover_image ? `<div class="pcard" style="background-image:url('${img(data.cover_image)}')"></div>` : ''}
      <div class="big">Save<br>this.</div><h1>${esc(s.title.replace(/^Save this /i, '').replace(/^for /, 'For '))}</h1>
      <div class="mark"><svg width="34" height="40" viewBox="0 0 24 28"><path d="M3 2h18v24l-9-6-9 6z" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/></svg>Follow for all 100 days</div>
      <div class="who">Amol Charles · ${esc(SERIES)}</div>${xs}</div>`;
    default:
      if (s._stat) return `<div class="s stat inv">${top}<div class="big">${esc(s._stat)}</div><h1>${esc(s.title)}</h1><p>${hl(s.body)}</p>${xs}</div>`;
      return `<div class="s">${top}<div class="idx">${String(s._num).padStart(2, '0')}</div><h1>${esc(s.title)}</h1><p>${hl(s.body)}</p>${xs}</div>`;
  }
}

(async () => {
  const [id, outArg, style = 'lightpath'] = process.argv.slice(2);
  const data = JSON.parse(fs.readFileSync(path.join(ROOT, '_carousels', `${id}.json`), 'utf8'));
  const out = path.resolve(outArg); fs.mkdirSync(out, { recursive: true });
  const grp = data.group || Math.ceil(data.post / 10);
  const ac = (style === 'section' ? ACCENTS_LIGHT : ACCENTS)[grp];
  const css = { blueprint: blueCss, section: sectionCss }[style]?.(ac) || lightCss(ac);
  const make = { blueprint: blueSlide, section: sectionSlide }[style] || lightSlide;
  if (style !== 'blueprint') {
    const UNIT = /\b(\d[\d,.:]*\s?(?:dB\/km|dBm|dB|km|nm|mm|ft|%|lbf|lb|Gbps|psf|inches|°F))/;
    let k = 0, stats = 0;
    for (const s of data.slides) {
      if (s.type !== 'idea') continue;
      s._num = ++k;
      const m = (s.body.match(UNIT) || [])[1];
      if (m && m.length <= 11 && stats < 2 && k % 2 === 1) { s._stat = m; stats++; }
    }
  }
  const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: W, height: H } });
  // Auto-fit: if a slide's text would run into the fiber line (Light Path) or the edge circles (Cross-Section),
  // re-render it with tighter spacing, then tighter still.
  const FIT = `.tight h1{margin-top:40px!important}.tight .num{margin-top:0}.tight .num + h1{margin-top:28px!important}
.tight .rows,.tight table,.tight ol{margin-top:32px}.tight .row{padding:14px 24px;font-size:34px}.tight td{padding:12px 12px 12px 0;font-size:34px}
.tight li{padding:9px 0;font-size:40px}.tight p{font-size:44px;margin-top:30px}.tight .idx{margin-top:20px;font-size:150px}
.tighter h1{font-size:72px!important;margin-top:16px!important}.tighter .row{padding:9px 20px;font-size:30px}.tighter td{padding:8px 10px 8px 0;font-size:30px}
.tighter li{padding:5px 0;font-size:36px}.tighter p{font-size:40px}.tighter .idx{font-size:120px}`;
  const limitFor = i => style === 'section' ? 980 : Math.min(edgeY(i), edgeY(i + 1)) - 45;
  for (const [i, s] of data.slides.entries()) {
    for (const fit of ['', 'tight', 'tight tighter']) {
      await page.setContent(`<!doctype html><meta charset="utf-8"><style>${css}${FIT}</style><div class="${fit}">${make(s, i, data.slides.length, data, ac)}</div>`, { waitUntil: 'networkidle' });
      if (s.type === 'cover' || s.type === 'diagram' || s.type === 'cta') break;
      const bottom = await page.evaluate(() => Math.max(0, ...[...document.querySelectorAll('.s h1, .s p, .s .rows, .s table, .s ol, .s .note, .s .big')].map(e => e.getBoundingClientRect().bottom)));
      if (bottom <= limitFor(i)) break;
      if (fit === 'tight tighter') console.error(`slide ${i + 1}: still ${Math.round(bottom)}px, over the line`);
    }
    await page.screenshot({ path: path.join(out, `${id}-${String(i + 1).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 90 });
  }
  await browser.close(); console.log(out);
})();
