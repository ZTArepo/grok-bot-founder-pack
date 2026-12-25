// Runs inside the page before the screenshot. Fixes photos, then sizes text so nothing overlaps or is cut off.
// render.py calls layout() and gets back {notes, problems}. Any problem means the image is not saved.

const U = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--u'));

function stats(img, turn) {
  // Draw upright (Chromium already applies the phone's rotation tag), turn if asked, and measure.
  const k = Math.min(1, 2400 / Math.max(img.naturalWidth, img.naturalHeight));
  const w = Math.round(img.naturalWidth * k), h = Math.round(img.naturalHeight * k);
  const c = document.createElement('canvas');
  [c.width, c.height] = turn % 180 ? [h, w] : [w, h];
  const g = c.getContext('2d', {willReadFrequently: true});
  g.translate(c.width / 2, c.height / 2); g.rotate(turn * Math.PI / 180); g.drawImage(img, -w / 2, -h / 2, w, h);
  g.setTransform(1, 0, 0, 1, 0, 0);
  const s = document.createElement('canvas'); s.width = 96; s.height = Math.max(1, Math.round(96 * c.height / c.width));
  const sg = s.getContext('2d'); sg.drawImage(c, 0, 0, s.width, s.height);
  const d = sg.getImageData(0, 0, s.width, s.height).data;
  let sum = 0, n = 0;
  const skin = [];
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], gr = d[i + 1], b = d[i + 2], p = i / 4, x = p % s.width, y = Math.floor(p / s.width);
    sum += (0.299 * r + 0.587 * gr + 0.114 * b) / 255; n++;
    // A plain skin-tone test: where people's faces are likely to be, so the crop keeps them in.
    const cb = 128 - 0.169 * r - 0.331 * gr + 0.5 * b, cr = 128 + 0.5 * r - 0.419 * gr - 0.081 * b;
    // Near-white, washed-out pixels (sky, walls) are not skin even when they are warm.
    if (cb > 77 && cb < 127 && cr > 137 && cr < 173 && r > 60 && r > b && r - Math.min(gr, b) > 25 && r < 250) skin.push([x, y]);
  }
  // Faces sit above necks, hands and arms, so aim at the top third of the skin (forehead and eyes), not its middle.
  skin.sort((a, b) => a[1] - b[1]);
  const top = skin.slice(0, Math.ceil(skin.length / 3));
  const face = skin.length > n * 0.01 ?
    [top.reduce((a, p) => a + p[0], 0) / top.length / s.width, top.reduce((a, p) => a + p[1], 0) / top.length / s.height] : null;
  return {c, g, mean: sum / n, face};
}

// object-position lines up the same % of image and box, so turn the focus point into the % that puts it mid-width, 40% down (room above a face for the eyes).
function aim() {
  for (const img of document.querySelectorAll('img[data-at]')) {
    const at = img.dataset.at.split(',').map(Number), iw = img.naturalWidth, ih = img.naturalHeight;
    const k = Math.max(img.clientWidth / iw, img.clientHeight / ih);
    const pos = (v, im, box, at) => { const over = im * k - box; return over < 1 ? 50 : 100 * Math.min(1, Math.max(0, (v * im * k - box * at) / over)); };
    img.style.objectPosition = `${pos(at[0], iw, img.clientWidth, .5)}% ${pos(at[1], ih, img.clientHeight, .4)}%`;
  }
}

async function photos(notes) {
  const imgs = [...document.querySelectorAll('img[data-photo]')];
  // A drawing (SVG) is shown whole, on a light tint of the main colour, and never turned, cropped or brightened.
  for (const img of imgs.filter(i => i.src.startsWith('data:image/svg'))) { img.parentElement.classList.add('drawing'); img.removeAttribute('data-photo'); }
  const all = imgs.filter(i => i.dataset.photo !== undefined).map(img => ({img, ...stats(img, +img.dataset.turn || 0)}));
  const pair = all.filter(p => p.img.dataset.group);
  // Stretch levels first (the brightest 0.5% become white), then lift the mid-tones, so a dark photo gets brighter without going flat and grey.
  const curve = (ps, mean) => {
    const hist = new Array(256).fill(0);
    let px = 0;
    for (const q of ps) {
      const d = q.g.getImageData(0, 0, q.c.width, q.c.height).data;
      for (let i = 0; i < d.length; i += 4) hist[Math.max(d[i], d[i + 1], d[i + 2])]++;
      px += d.length / 4;
    }
    let top = 255, seen = 0;
    while (top > 64 && (seen += hist[top]) < px * 0.005) top--;
    const m = Math.min(0.9, Math.max(0.02, mean * 255 / top)), e = Math.log(0.45) / Math.log(m), lut = new Uint8ClampedArray(256);
    for (let v = 0; v < 256; v++) lut[v] = 255 * Math.pow(Math.min(1, v / top), e);
    return lut;
  };
  // Before and after photos get the same correction (one mean, one white point, one curve), so the comparison stays honest.
  const pairMean = pair.length ? pair.reduce((a, q) => a + q.mean, 0) / pair.length : 0;
  const pairLut = pairMean < 0.36 && pair.length ? curve(pair, pairMean) : null;
  for (const p of all) {
    const mean = p.img.dataset.group ? pairMean : p.mean;
    if (mean < 0.36) {
      const lut = p.img.dataset.group ? pairLut : curve([p], mean);
      const id = p.g.getImageData(0, 0, p.c.width, p.c.height), d = id.data;
      for (let i = 0; i < d.length; i += 4) { d[i] = lut[d[i]]; d[i + 1] = lut[d[i + 1]]; d[i + 2] = lut[d[i + 2]]; }
      p.g.putImageData(id, 0, 0);
      notes.push(`a dark photo was brightened (average ${Math.round(mean * 100)}% to about 45%)`);
    }
    if (+p.img.dataset.turn) notes.push(`a photo was turned ${p.img.dataset.turn} degrees as asked`);
    const f = (p.img.dataset.focus || 'auto').trim(), named = {top: [.5, 0], bottom: [.5, 1], left: [0, .5], right: [1, .5], center: [.5, .5]};
    let at = named[f] || (/^[\d.]+\s*,\s*[\d.]+$/.test(f) ? f.split(',').map(Number) : null) || p.face || [.5, .4];
    p.img.dataset.at = at.join(',');
    p.img.src = p.c.toDataURL('image/jpeg', 0.92);
    await p.img.decode();
  }
}

function overflowing(items) {
  const bad = new Set(), tol = 1;
  for (const b of document.querySelectorAll('.box, .main'))
    if (b.scrollHeight > b.clientHeight + tol || b.scrollWidth > b.clientWidth + tol) bad.add(b);
  for (const {e} of items) if (e.scrollWidth > e.clientWidth + tol) bad.add(e);
  // Text stays inside its block's side margins.
  for (const {e} of items) {
    const b = e.closest('.box'); if (!b) continue;
    const s = getComputedStyle(b), q = b.getBoundingClientRect(), r = e.getBoundingClientRect();
    if (r.left < q.left + parseFloat(s.paddingLeft) - tol || r.right > q.right - parseFloat(s.paddingRight) + tol) bad.add(e);
  }
  // No two pieces of text may touch, and none may leave the image.
  const rects = items.map(({e}) => e.getBoundingClientRect());
  for (let i = 0; i < rects.length; i++) {
    const r = rects[i];
    if (r.left < -tol || r.top < -tol || r.right > innerWidth + tol || r.bottom > innerHeight + tol) bad.add(items[i].e);
    for (let j = i + 1; j < rects.length; j++) {
      const q = rects[j];
      if (items[i].e.contains(items[j].e) || items[j].e.contains(items[i].e)) continue;
      if (r.left < q.right - tol && q.left < r.right - tol && r.top < q.bottom - tol && q.top < r.bottom - tol) { bad.add(items[i].e); bad.add(items[j].e); }
    }
  }
  return [...bad];
}

// A block that overflows is fixed by shrinking all the text it shares the post body with, so sizes stay in proportion.
const area = b => b.matches('[data-fit]') ? b : (b.closest('.main') || b);

function fit(problems) {
  // Each piece of text starts at its largest size. While a block overflows, every text in it shrinks a little,
  // together, so the hierarchy stays the same. Text already at its smallest readable size stops; if that is not
  // enough the post fails with a plain message instead of overlapping or cutting off.
  const u = U(), grow = parseFloat(getComputedStyle(document.body).getPropertyValue('--grow')) || 1;
  const items = [...document.querySelectorAll('[data-fit]')].map(e => {
    const [max, min] = e.dataset.fit.split(' ').map(Number);
    return {e, min, v: max * grow};
  });
  const set = x => { x.e.style.fontSize = (x.v * u).toFixed(2) + 'px'; };
  items.forEach(set);
  for (let round = 0; round < 400; round++) {
    const bad = overflowing(items);
    if (!bad.length) return;
    const can = items.filter(x => x.v > x.min + 1e-6 && bad.some(b => area(b).contains(x.e)));
    if (!can.length) return explain(bad, items, problems);
    for (const x of can) { x.v = Math.max(x.min, x.v * 0.98); set(x); }
  }
  explain(overflowing(items), items, problems);
}

function explain(bad, items, problems) {
  const fields = new Map();
  for (const b of bad) {
    const inside = items.filter(x => area(b).contains(x.e));
    for (const x of inside) {
      const f = x.e.dataset.field, t = x.e.textContent.trim();
      if (!f) continue;
      const wide = x.e.scrollWidth > x.e.clientWidth + 1;
      const word = t.split(/\s+/).sort((a, b) => b.length - a.length)[0];
      fields.set(f, wide ? `'${f}': "${word}" is too wide for one line even at the smallest readable size`
                         : `'${f}' (${(fields.get(f + '#') || 0) + t.length} characters)`);
    }
  }
  const msg = [...fields.values()];
  problems.push(msg.length ? `the text does not fit at the smallest readable size: ${msg.join(', ')}. ` +
    'Shorten it, split it into two posts, or use a taller format (portrait or story).' : 'the layout does not fit.');
}

async function layout() {
  const notes = [], problems = [];
  await document.fonts.ready;
  await Promise.all([...document.images].map(i => i.decode().catch(() => problems.push('an image could not be read'))));
  if (problems.length) return {notes, problems};
  await photos(notes);
  fit(problems);
  aim();
  return {notes, problems};
}
