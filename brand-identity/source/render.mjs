// Renders the brand files to PNG and PDF with the Chromium that the frontend's
// Playwright already installs (frontend/node_modules). Run from this folder after
// the Python builders:  node render.mjs  [logos|icons|patterns|stationery|signage|guidelines]...
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.dirname(HERE);
// BELGOMLA_FRONTEND points at another frontend/ when this folder is copied elsewhere.
const FRONTEND = process.env.BELGOMLA_FRONTEND || path.join(ROOT, '..', 'frontend');
const require = createRequire(path.join(FRONTEND, 'package.json'));
const { chromium } = require('playwright');

const colors = JSON.parse(fs.readFileSync(path.join(ROOT, 'colors', 'belgomla-colors.json'), 'utf8'));
const hex = Object.fromEntries(colors.colors.map((c) => [c.token, c.hex]));
const fontUrl = (p) => pathToFileURL(path.join(ROOT, 'typography', 'fonts', p)).href;
const FONTS = `
@font-face{font-family:'Alexandria';src:url('${fontUrl('alexandria/Alexandria[wght].ttf')}') format('truetype');font-weight:100 900}
${[['Regular', 400], ['Medium', 500], ['SemiBold', 600], ['Bold', 700]].map(([n, w]) =>
  `@font-face{font-family:'IBM Plex Sans Arabic';src:url('${fontUrl(`ibm-plex-sans-arabic/IBMPlexSansArabic-${n}.ttf`)}') format('truetype');font-weight:${w}}`).join('\n')}`;

const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'belgomla-render-'));
let browser;

async function page(html, viewport, scale = 1) {
  const file = path.join(TMP, `p${Math.random().toString(36).slice(2)}.html`);
  fs.writeFileSync(file, html);
  const p = await browser.newPage({ viewport, deviceScaleFactor: scale });
  await p.goto(pathToFileURL(file).href, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  return p;
}

const mm = (svg) => {
  const w = parseFloat(svg.match(/width="([\d.]+)mm"/)[1]);
  const h = parseFloat(svg.match(/height="([\d.]+)mm"/)[1]);
  return { w, h };
};

const shell = (body, bg = 'transparent', extra = '') =>
  `<!doctype html><meta charset="utf-8"><style>${FONTS}html,body{margin:0;padding:0;background:${bg}}svg{display:block}${extra}</style>${body}`;

// An mm-sized document SVG -> PDF at its own size, and a PNG preview at 150 dpi on Paper.
async function documentSvg(file) {
  const svg = fs.readFileSync(file, 'utf8');
  const { w, h } = mm(svg);
  const px = (v) => Math.round((v / 25.4) * 96);
  let p = await page(shell(svg.replace(/width="[\d.]+mm" height="[\d.]+mm"/, `width="${w}mm" height="${h}mm"`)), { width: px(w), height: px(h) });
  await p.pdf({ path: file.replace(/\.svg$/, '.pdf'), width: `${w}mm`, height: `${h}mm`, printBackground: true, pageRanges: '1' });
  await p.close();
  p = await page(shell(svg.replace(/width="[\d.]+mm" height="[\d.]+mm"/, `width="${px(w)}" height="${px(h)}"`), hex.paper), { width: px(w), height: px(h) }, 1.5625);
  await p.screenshot({ path: file.replace(/\.svg$/, '.png'), clip: { x: 0, y: 0, width: px(w), height: px(h) } });
  await p.close();
}

async function svgToPng(file, out, width, height, bg = 'transparent') {
  const svg = fs.readFileSync(file, 'utf8').replace('<svg ', `<svg width="${width}" height="${height}" `);
  const p = await page(shell(svg, bg), { width, height });
  await p.screenshot({ path: out, omitBackground: bg === 'transparent', clip: { x: 0, y: 0, width, height } });
  await p.close();
}

const jobs = {
  async logos() {
    const manifest = JSON.parse(fs.readFileSync(path.join(ROOT, 'logos', 'manifest.json'), 'utf8'));
    const outDir = path.join(ROOT, 'logos', 'png');
    fs.mkdirSync(outDir, { recursive: true });
    for (const [name, info] of Object.entries(manifest.lockups)) {
      for (const cw of ['primary', 'reversed', 'ink', 'white']) {
        const src = path.join(ROOT, 'logos', info.files[cw]);
        const W = info.aspect >= 1 ? 2000 : Math.round(2000 * info.aspect);
        const H = Math.round(W / info.aspect);
        await svgToPng(src, path.join(outDir, `belgomla-${name}-${cw}.png`), W, H);
      }
    }
    // the small logo the email signature points at
    const h = manifest.lockups.horizontal;
    await svgToPng(path.join(ROOT, 'logos', h.files.primary),
      path.join(ROOT, 'stationery', 'email-signature', 'belgomla-horizontal-primary-480.png'), 480, Math.round(480 / h.aspect));
  },
  async icons() {
    const dir = path.join(ROOT, 'logos', 'app-icon');
    for (const s of [16, 32, 48, 180, 192, 512, 1024]) await svgToPng(path.join(dir, 'belgomla-icon-ink.svg'), path.join(dir, `belgomla-icon-ink-${s}.png`), s, s);
    for (const s of [192, 512]) await svgToPng(path.join(dir, 'belgomla-icon-maskable.svg'), path.join(dir, `belgomla-icon-maskable-${s}.png`), s, s);
    await svgToPng(path.join(dir, 'belgomla-icon-ink-square.svg'), path.join(dir, 'belgomla-whatsapp-avatar-640.png'), 640, 640);
    for (const s of [16, 32, 48]) await svgToPng(path.join(dir, 'favicon.svg'), path.join(dir, `favicon-${s}.png`), s, s);
  },
  async patterns() {
    const dir = path.join(ROOT, 'patterns');
    for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.svg'))) {
      await svgToPng(path.join(dir, f), path.join(dir, f.replace('.svg', '.png')), 1600, 1000);
    }
  },
  async stationery() {
    for (const f of walk(path.join(ROOT, 'stationery')).filter((f) => f.endsWith('.svg'))) await documentSvg(f);
  },
  async signage() {
    for (const f of walk(path.join(ROOT, 'signage')).filter((f) => f.endsWith('.svg'))) await documentSvg(f);
  },
  async guidelines() {
    const src = path.join(ROOT, 'guidelines', 'belgomla-brand-guidelines.html');
    if (!fs.existsSync(src)) return;
    const p = await browser.newPage({ viewport: { width: 1400, height: 900 } });
    await p.goto(pathToFileURL(src).href, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: src.replace(/\.html$/, '.pdf'), width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
    const shots = path.join(ROOT, 'guidelines', 'pages');
    fs.mkdirSync(shots, { recursive: true });
    const pages = await p.$$('section.page');
    for (let i = 0; i < pages.length; i++) {
      await pages[i].screenshot({ path: path.join(shots, `page-${String(i + 1).padStart(2, '0')}.png`) });
    }
    await p.close();
  },
  // belgomla.app's link preview, from the card build_site.py drew
  async site() {
    const site = path.join(ROOT, '..', 'marketing', 'site');
    const src = path.join(site, 'assets', 'brand', 'share-card.svg');
    if (!fs.existsSync(src)) return;
    const svg = fs.readFileSync(src, 'utf8').replace(/width="[\d.]+mm" height="[\d.]+mm"/, 'width="1200" height="630"');
    const p = await page(shell(svg), { width: 1200, height: 630 });
    await p.screenshot({ path: path.join(site, 'share.jpg'), type: 'jpeg', quality: 88, clip: { x: 0, y: 0, width: 1200, height: 630 } });
    await p.close();
  },
};

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]);
}

browser = await chromium.launch();
const wanted = process.argv.slice(2);
for (const [name, fn] of Object.entries(jobs)) {
  if (wanted.length && !wanted.includes(name)) continue;
  process.stdout.write(`render ${name}… `);
  await fn();
  console.log('done');
}
await browser.close();
fs.rmSync(TMP, { recursive: true, force: true });
