// logos.mjs '[["in.svg","out.png"]]': a drawing as a picture with a clear background, cut to its edges by kit.py.
import { createRequire } from 'node:module'; import { readFileSync } from 'node:fs'; import path from 'node:path';
const from = (f) => { try { return createRequire(f)('playwright'); } catch { return null; } };
const { chromium } = from(import.meta.url) ?? from('/opt/node22/lib/node_modules/') ?? from(import.meta.dirname + '/work/npm/'); const b = await chromium.launch(), px = 2400, list = JSON.parse(process.argv[2]);
const p = await b.newPage({ viewport: { width: px, height: px } });
for (const [f, o] of list) { const s = readFileSync(f), svg = f.endsWith('.svg'); const src = `data:image/${svg ? 'svg+xml' : 'png'};base64,${s.toString('base64')}`;
  await p.setContent(`<style>*{margin:0;padding:0}body{background:transparent;width:${px}px;height:${px}px}img{width:${px}px;height:${px}px;object-fit:contain;display:block}</style><img src="${src}">`); await p.waitForFunction(() => { const i = document.querySelector('img'); return i.complete; }); await p.screenshot({ path: o, omitBackground: true }); }
await b.close();
