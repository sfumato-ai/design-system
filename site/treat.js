// Sfumato · picture treatment. Every picture the brand shows is drawn, never shown raw: Bayer dots (or ASCII) whose
// density is the brightness and whose colour is the nearest brand pigment. Pigments mirror --pigment-* in tokens.css.
// Use: <script src="treat.js"></script> after the page's images; ?v= overrides the variant for A/B shots.
const LAMP = "#0d0b09", BONE = "#f4efe7";
const BAYER4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

function patterns(dot, color) {
  return [0, 1, 2, 3, 4].map(level => {
    const c = document.createElement("canvas");
    c.width = c.height = dot * 4;
    const g = c.getContext("2d");
    g.fillStyle = color;
    for (let i = 0; i < 16; i++) if (BAYER4[i] < level * 4) g.fillRect((i & 3) * dot, (i >> 2) * dot, dot, dot);
    return c;
  });
}

// [Agent] Every picture is shown treated, never raw: ?v= picks dots or ASCII, bone or the sfumato palette.
// pixel-color (default, picked 2026-11-18) · pixel-bw · ascii-bw · ascii-color. Colour mode keeps the dot density from brightness and takes
// the dot colour from the nearest pigment, so the picture reads as a painting rebuilt from the brand's own inks.
const V = new URLSearchParams(location.search).get("v") || document.documentElement.dataset.treat || "pixel-color";
const ASCII = V.startsWith("ascii"), COLOR = V.endsWith("color");
const PAL = [[96, 62, 38], [168, 86, 46], [214, 160, 82], [244, 239, 231], [238, 75, 43], [62, 92, 160]];
const CHARS = " .:-=+*#%@";
const patternCache = new Map();

// [Agent] Bone is kept for neutral highlights (pearls, linen, light): a warm pale cell such as skin goes to ochre,
// otherwise a pale face turns into a white blob and loses its features.
function nearest(r, g, b) {
  let best = 3, d = Infinity;
  PAL.forEach(([pr, pg, pb], i) => { const e = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2; if (e < d) { d = e; best = i; } });
  const hi = Math.max(r, g, b), lo = Math.min(r, g, b);
  return best === 3 && hi > 0 && (hi - lo) / hi > 0.12 ? 2 : best;
}

function treat(img, cssCell) {
  const dpr = Math.max(1, Math.round(devicePixelRatio || 1));
  const w = Math.round((img.clientWidth || img.naturalWidth) * dpr), h = Math.round((img.clientHeight || img.naturalHeight) * dpr);
  const dot = Math.max(1, Math.round(cssCell * dpr / 4)), cell = dot * 4;
  const cols = Math.ceil(w / cell), rows = Math.ceil(h / cell);
  const s = document.createElement("canvas"); s.width = cols; s.height = rows;
  const sg = s.getContext("2d", { willReadFrequently: true });
  // [Agent] object-cover crop, so the treated picture keeps the framing the <img> had
  const k = Math.max(cols / img.naturalWidth, rows / img.naturalHeight), sw = cols / k, sh = rows / k;
  sg.drawImage(img, (img.naturalWidth - sw) / 2, (img.naturalHeight - sh) / 2, sw, sh, 0, 0, cols, rows);
  const d = sg.getImageData(0, 0, cols, rows).data;
  const c = document.createElement("canvas"); c.width = cols * cell; c.height = rows * cell;
  const g = c.getContext("2d");
  g.fillStyle = LAMP; g.fillRect(0, 0, c.width, c.height);
  g.font = `700 ${cell * 1.15}px "Martian Mono", ui-monospace, monospace`; g.textAlign = "center"; g.textBaseline = "middle";
  // [Agent] Auto-levels per picture (2nd to 98th percentile of brightness), so a dark varnished portrait and a pale
  // drawing both use the whole ramp; ASCII gets a gentler curve because thin glyphs read darker than dots.
  const lum = Float32Array.from({ length: cols * rows }, (_, i) => (0.2126 * d[i * 4] + 0.7152 * d[i * 4 + 1] + 0.0722 * d[i * 4 + 2]) / 255);
  const sorted = [...lum].sort((a, b) => a - b), lo = sorted[(sorted.length * 0.02) | 0], hi = sorted[(sorted.length * 0.98) | 0];
  const curve = ASCII ? 0.8 : 1.1;
  for (let i = 0; i < cols * rows; i++) {
    const x = i % cols, y = (i / cols) | 0, r = d[i * 4], gr = d[i * 4 + 1], b = d[i * 4 + 2];
    const v = Math.min(1, Math.max(0, (lum[i] - lo) / Math.max(0.05, hi - lo))) ** curve;
    const color = COLOR ? `rgb(${PAL[nearest(r, gr, b)]})` : BONE;
    if (ASCII) {
      const ch = CHARS[Math.min(9, Math.floor(v * 10))];
      if (ch !== " ") { g.fillStyle = color; g.fillText(ch, x * cell + cell / 2, y * cell + cell / 2); }
      continue;
    }
    const level = v < 0.05 ? 0 : Math.min(4, Math.floor(v * 4 + BAYER4[(y & 3) * 4 + (x & 3)] / 16));
    if (!level) continue;
    if (!patternCache.has(color + dot)) patternCache.set(color + dot, patterns(dot, color));
    g.drawImage(patternCache.get(color + dot)[level], x * cell, y * cell);
  }
  return c.toDataURL("image/png");
}

// [Agent] A load event, not img.decode(): decode() can stall in headless Chrome under virtual time.
const loaded = img => img.complete && img.naturalWidth ? Promise.resolve() :
  new Promise((ok, fail) => { img.addEventListener("load", ok, { once: true }); img.addEventListener("error", fail, { once: true }); });

async function treated(src, width, height, cssCell) {
  const raw = Object.assign(new Image(), { src });
  await loaded(raw);
  const probe = Object.assign(raw, {});
  Object.defineProperty(probe, "clientWidth", { value: width }); Object.defineProperty(probe, "clientHeight", { value: height });
  return Object.assign(new Image(), { src: treat(probe, cssCell) });
}

// [Agent] Every other picture on the page (sets, shoots, drops, avatars) is swapped for its treated version in place,
// so the markup, classes and alt text stay exactly as designed.
addEventListener("load", () => {
  document.querySelectorAll('img[src*="assets/"], img[data-treat]').forEach(async el => {
    if (el.closest("#hero") || el.id === "cast-img" || el.hasAttribute("data-raw")) return;
    try {
      await loaded(el);
      const cell = el.clientWidth < 64 ? 2 : ASCII ? 6 : 3;
      el.src = (await treated(el.getAttribute("src"), el.clientWidth, el.clientHeight, cell)).src;
    } catch (e) { /* a tainted canvas (file:// without the flag) keeps the original */ }
  });
});

