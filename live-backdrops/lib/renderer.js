const sharp = require("sharp");
const crypto = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");

const SOURCE = "https://83e20802dcf1-indian-streams.baby-beamup.club";
const LANGUAGES = { hindi: "hi", tamil: "ta", malayalam: "ml", telugu: "te" };
const BASE_STYLES = ["wall", "cascade", "spotlight", "filmstrip", "gallery", "ribbon", "duo", "polaroid", "neon", "towers"];
const EXTRA_STYLES = ["mosaic", "fan", "orbit", "triptych", "cinema", "steps", "cross", "shelf", "widescreen", "diamond"];
const STYLES = { movies: BASE_STYLES, series: BASE_STYLES, combined: BASE_STYLES.concat(EXTRA_STYLES) };
const cache = new Map();
const posterCache = new Map();
const COLORS = { hindi: "#d9a66b", tamil: "#55c9c2", malayalam: "#80c78b", telugu: "#a58be8" };
const PROMO = /OTT\s*Releases|Hindi\s*Dubbed|promo|unlock|promotional/i;
const ID = /^(tt\d+|tmdb:\d+)$/;

function omanDay() {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Muscat", year: "numeric", month: "2-digit", day: "2-digit"
  }).format(new Date());
}
function cleanId(value) {
  return String(value || "").split("||", 1)[0].trim();
}
function eligible(item, expectedType) {
  const id = cleanId(item && item.id);
  const type = item && item.type ? item.type : expectedType;
  return ID.test(id) && type === expectedType && Boolean(item.poster) && !PROMO.test(String(item.name || ""));
}
function validateRoute(lang, kind, style) {
  return Object.prototype.hasOwnProperty.call(LANGUAGES, lang) &&
    Object.prototype.hasOwnProperty.call(STYLES, kind) && STYLES[kind].includes(style);
}
async function fetchJson(url, ttl = 15 * 60 * 1000) {
  const old = cache.get(url);
  if (old && Date.now() - old.at < ttl) return { data: old.data, cached: true };
  const response = await fetch(url, {
    signal: AbortSignal.timeout(12000),
    headers: { "user-agent": "Nuvio-Live-Backdrops/1.0" }
  });
  if (!response.ok) throw new Error("Catalogue HTTP " + response.status + " for " + url);
  const data = await response.json();
  cache.set(url, { at: Date.now(), data });
  return { data, cached: false };
}
function deploymentBase() {
  if (process.env.VERCEL_URL) return "https://" + process.env.VERCEL_URL;
  return process.env.LOCAL_BASE_URL || "http://localhost:3000";
}
async function fallbackMetas(url) {
  try {
    const localPath = path.join(__dirname, "../public/catalog-cache.json");
    const localState = JSON.parse(fs.readFileSync(localPath, "utf8"));
    const localEntry = localState.catalogs && localState.catalogs[url];
    if (localEntry && Array.isArray(localEntry.metas) && localEntry.metas.length) return localEntry.metas;
  } catch (_) {}
  const cacheUrl = deploymentBase() + "/catalog-cache.json";
  try {
    const old = cache.get(cacheUrl);
    let state;
    if (old && Date.now() - old.at < 60 * 60 * 1000) state = old.data;
    else {
      const response = await fetch(cacheUrl, { signal: AbortSignal.timeout(8000) });
      if (!response.ok) throw new Error("Last-good catalogue snapshot unavailable");
      state = await response.json();
      cache.set(cacheUrl, { at: Date.now(), data: state });
    }
    const entry = state.catalogs && state.catalogs[url];
    return entry && Array.isArray(entry.metas) ? entry.metas : null;
  } catch (_) {
    return null;
  }
}
async function loadCatalog(lang, type) {
  const code = LANGUAGES[lang];
  const url = type === "movie"
    ? SOURCE + "/catalog/movie/" + code + ".json"
    : SOURCE + "/catalog/series/" + code + "_series.json";
  try {
    const result = await fetchJson(url);
    const metas = Array.isArray(result.data.metas) ? result.data.metas : [];
    if (!metas.length) throw new Error("Empty catalogue: " + url);
    return { metas, cached: result.cached, source: url };
  } catch (error) {
    const metas = await fallbackMetas(url);
    if (!metas || !metas.length) throw error;
    return { metas, cached: true, source: url, warning: "Live catalogue unavailable; using the last saved catalogue snapshot." };
  }
}
function selectTitles(movieMetas, seriesMetas, kind) {
  const movies = movieMetas.filter(item => eligible(item, "movie")).map(item => ({
    id: cleanId(item.id), name: String(item.name), poster: item.poster,
    type: "movie", releaseInfo: item.releaseInfo || null
  }));
  const series = seriesMetas.filter(item => eligible(item, "series")).map(item => ({
    id: cleanId(item.id), name: String(item.name), poster: item.poster,
    type: "series", releaseInfo: item.releaseInfo || null
  }));
  if (kind === "movies") return { titles: movies.slice(0, 20), centre: movies[0] || null };
  if (kind === "series") return { titles: series.slice(0, 20), centre: null };
  const mixed = [];
  for (let i = 0; i < Math.max(movies.length, series.length) && mixed.length < 20; i++) {
    if (movies[i]) mixed.push(movies[i]);
    if (series[i] && mixed.length < 20) mixed.push(series[i]);
  }
  return { titles: mixed, centre: movies[0] || null };
}
async function posterBuffer(url, title) {
  if (posterCache.has(url)) return posterCache.get(url);
  const task = (async () => {
    try {
      const response = await fetch(url, {
        signal: AbortSignal.timeout(7000),
        headers: { "user-agent": "Nuvio-Live-Backdrops/1.0" }
      });
      if (!response.ok) throw new Error("Poster HTTP " + response.status);
      const input = Buffer.from(await response.arrayBuffer());
      return await sharp(input, { failOn: "none" }).resize(360, 540, { fit: "cover", position: "attention" })
        .jpeg({ quality: 78, mozjpeg: true }).toBuffer();
    } catch (_) {
      const safe = String(title || "Nuvio").replace(/[<>&"]/g, "");
      const svg = '<svg width="360" height="540" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#252b38"/><stop offset="1" stop-color="#10131b"/></linearGradient></defs><rect width="100%" height="100%" fill="url(#g)"/><text x="180" y="260" fill="#f4e8d4" font-size="23" text-anchor="middle" font-family="Arial">' + safe.slice(0, 28) + '</text><text x="180" y="300" fill="#8994a5" font-size="14" text-anchor="middle" font-family="Arial">ARTWORK TEMPORARILY UNAVAILABLE</text></svg>';
      return sharp(Buffer.from(svg)).jpeg({ quality: 75 }).toBuffer();
    }
  })();
  posterCache.set(url, task);
  return task;
}
function visibleCount(style) {
  if (style === "spotlight" || style === "cinema") return 7;
  if (style === "duo") return 2;
  if (style === "triptych" || style === "towers") return 3;
  if (style === "filmstrip" || style === "shelf" || style === "widescreen") return 8;
  return 12;
}
function positions(style, count) {
  const out = [];
  if (style === "spotlight" || style === "cinema") {
    out.push({ x: 565, y: 95, w: 470, h: 700, r: 0 });
    for (let i = 1; i < count; i++) {
      const side = i % 2 ? 0 : 1, row = Math.floor((i - 1) / 2);
      out.push({ x: side ? 1310 : 40, y: 100 + row * 250, w: 250, h: 210, r: side ? 2 : -2 });
    }
    return out;
  }
  if (style === "filmstrip" || style === "shelf" || style === "widescreen") {
    for (let i = 0; i < count; i++) out.push({ x: 35 + i * 195, y: i % 2 ? 310 : 270, w: 155, h: 235, r: 0 });
    return out;
  }
  if (style === "cascade" || style === "steps" || style === "ribbon") {
    for (let i = 0; i < count; i++) out.push({
      x: 35 + (i % 6) * 255,
      y: 75 + Math.floor(i / 6) * 405 + (i % 3) * 25,
      w: 220, h: 315, r: style === "ribbon" ? (i % 2 ? 5 : -5) : 0
    });
    return out;
  }
  if (style === "duo") {
    for (let i = 0; i < count; i++) out.push({ x: 55 + i * 770, y: 105, w: 700, h: 690, r: 0 });
    return out;
  }
  if (style === "triptych" || style === "towers") {
    for (let i = 0; i < count; i++) out.push({ x: 55 + i * 510, y: 100, w: 450, h: 690, r: 0 });
    return out;
  }
  const w = 330, h = 220, cols = 4;
  for (let i = 0; i < count; i++) {
    let x = 45 + (i % cols) * 385;
    let y = 100 + Math.floor(i / cols) * 255;
    let r = 0;
    if (style === "polaroid" || style === "fan" || style === "orbit" || style === "diamond") r = ((i % 5) - 2) * 4;
    if (style === "cross") { x = 430 + ((i % 3) - 1) * 385; y = 110 + Math.floor(i / 3) * 250; }
    if (style === "gallery") { x += (i % 2) * 25; y += (i % 3) * 12; }
    if (style === "neon") { y += 8; }
    out.push({ x, y, w, h, r });
  }
  return out;
}
async function renderImage(lang, kind, style, selection) {
  const titles = selection.titles.slice(0, visibleCount(style));
  if (!titles.length) throw new Error("No eligible catalogue titles for " + lang + "/" + kind);
  const color = COLORS[lang];
  const cards = await Promise.all(titles.map(async item => ({
    item, data: (await posterBuffer(item.poster, item.name)).toString("base64")
  })));
  const boxes = positions(style, cards.length);
  const images = cards.map((card, i) => {
    const b = boxes[i];
    const rotation = b.r ? ' transform="rotate(' + b.r + " " + (b.x + b.w / 2) + " " + (b.y + b.h / 2) + ')"' : "";
    const frame = style === "polaroid" ? "#f2eee5" : "#161b25";
    const pad = style === "polaroid" ? 13 : 5;
    return '<g' + rotation + '><rect x="' + (b.x - pad) + '" y="' + (b.y - pad) + '" width="' + (b.w + pad * 2) + '" height="' + (b.h + pad * 2 + 38) + '" rx="10" fill="' + frame + '" stroke="' + color + '" stroke-opacity=".65" stroke-width="3"/><image href="data:image/jpeg;base64,' + card.data + '" x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" preserveAspectRatio="xMidYMid slice"/><text x="' + (b.x + b.w / 2) + '" y="' + (b.y + b.h + 26) + '" fill="' + (style === "polaroid" ? "#1a1d24" : "#f4f1ea") + '" font-size="18" text-anchor="middle" font-family="Arial">' + card.item.name.replace(/[<>&"]/g, "").slice(0, 30) + '</text></g>';
  }).join("");
  const title = lang.charAt(0).toUpperCase() + lang.slice(1) + " " + kind;
  const svg = '<svg width="1600" height="900" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#080b12"/><stop offset=".55" stop-color="#171d2a"/><stop offset="1" stop-color="#07090e"/></linearGradient><radialGradient id="glow"><stop stop-color="' + color + '" stop-opacity=".28"/><stop offset="1" stop-color="' + color + '" stop-opacity="0"/></radialGradient></defs><rect width="1600" height="900" fill="url(#bg)"/><ellipse cx="800" cy="420" rx="760" ry="510" fill="url(#glow)"/><text x="800" y="52" text-anchor="middle" fill="' + color + '" font-size="22" letter-spacing="7" font-family="Arial">NUVIO  •  ' + title.toUpperCase() + '  •  ' + style.toUpperCase() + '</text>' + images + '<text x="800" y="875" text-anchor="middle" fill="#9aa6b8" font-size="16" letter-spacing="3" font-family="Arial">INDIANREGIONAL CATALOGUE · AUTO-REFRESHED</text></svg>';
  return sharp(Buffer.from(svg), { density: 96 }).jpeg({ quality: 84, mozjpeg: true }).toBuffer();
}
async function getBackdrop(lang, kind, style) {
  if (!validateRoute(lang, kind, style)) {
    const error = new Error("Unknown language, collection or backdrop style");
    error.statusCode = 404;
    throw error;
  }
  const key = [lang, kind, style].join("/");
  const existing = cache.get("render:" + key);
  if (existing && Date.now() - existing.at < 15 * 60 * 1000) return existing.value;

  const movieFeed = kind === "series" ? { metas: [], cached: false } : await loadCatalog(lang, "movie");
  const seriesFeed = kind === "movies" ? { metas: [], cached: false } : await loadCatalog(lang, "series");
  const selection = selectTitles(movieFeed.metas, seriesFeed.metas, kind);
  if (kind === "movies" && !selection.centre) throw new Error("No current eligible movie at catalogue head");
  if (kind === "series" && !selection.titles.length) throw new Error("No eligible series in the current catalogue");
  if (kind === "combined" && !selection.titles.some(x => x.type === "series")) throw new Error("Combined catalogue is missing series entries");

  const image = await renderImage(lang, kind, style, selection);
  const digest = crypto.createHash("sha256").update(image).digest("hex");
  const code = LANGUAGES[lang];
  const value = {
    image,
    status: {
      language: lang,
      kind,
      style,
      day: omanDay(),
      state: movieFeed.cached || seriesFeed.cached ? "cached" : "live",
      catalog: kind === "combined" ? [code, code + "_series"] : code + (kind === "series" ? "_series" : ""),
      hash: digest,
      bytes: image.length,
      renderVersion: "catalog-head-v2",
      deploymentSha: process.env.VERCEL_GIT_COMMIT_SHA || null,
      centerMovie: selection.centre ? {
        id: selection.centre.id, name: selection.centre.name,
        selection: "catalog-order", catalogRank: 0
      } : null,
      centerSlot: selection.centre ? 0 : null,
      movies: selection.titles,
      warnings: [movieFeed.warning, seriesFeed.warning].filter(Boolean)
    }
  };
  cache.set("render:" + key, { at: Date.now(), value });
  return value;
}
module.exports = { LANGUAGES, BASE_STYLES, EXTRA_STYLES, STYLES, validateRoute, selectTitles, getBackdrop };
