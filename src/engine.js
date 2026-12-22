// THE LIGHTHOUSE ENGINE v1. The island is a pure function of its seed, its birth date, the clock and the last valid forecast. The widget and the larger view share this text
const ISLE = { seed: 1921, born: 1797984000000, schema: 1, lat: 51.77, lon: -10.54 }, HOUR = 3600000, DAY = 86400000, RAD = Math.PI / 180;   // born: Dec 23 2026, 00:00 in Dublin. Never change
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mod = (a, n) => ((a % n) + n) % n;
const hash = (a, b) => { let h = Math.imul((a + ISLE.seed) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b | 0, 0xc2b2ae35); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };
// SUN AND MOON over the island, in degrees. az from north by east. Low-precision series, tested against Astronomy Engine
const horizon = (ra, dec, d) => { const gst = 280.46061837 + 360.98564736629 * d, H = (gst + ISLE.lon - ra) * RAD, p = ISLE.lat * RAD, q = dec * RAD, el = Math.asin(Math.sin(p) * Math.sin(q) + Math.cos(p) * Math.cos(q) * Math.cos(H)); return { el: el / RAD, az: mod(Math.atan2(-Math.cos(q) * Math.sin(H), Math.sin(q) * Math.cos(p) - Math.cos(q) * Math.cos(H) * Math.sin(p)) / RAD, 360) }; };
const equator = (lon, lat, d) => { const e = (23.4393 - 3.563e-7 * d) * RAD, l = lon * RAD, b = lat * RAD; return [Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l)) / RAD, Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l)) / RAD]; };
const sunLon = d => { const g = (357.5291 + .98560028 * d) * RAD; return 280.4665 + .98564736 * d + 1.9148 * Math.sin(g) + .02 * Math.sin(2 * g); };
const sunAt = now => { const d = now / DAY - 10957.5, [ra, dec] = equator(sunLon(d), 0, d); return horizon(ra, dec, d); };
const moonAt = now => { const d = now / DAY - 10957.5, s = v => Math.sin(v * RAD), L = 218.3165 + 13.17639648 * d, M = 134.9634 + 13.06499295 * d, S = 357.5291 + .98560028 * d, D = 297.8502 + 12.19074912 * d, F = 93.2721 + 13.22935024 * d;
  const lon = L + 6.289 * s(M) + 1.274 * s(2 * D - M) + .658 * s(2 * D) + .214 * s(2 * M) - .186 * s(S) - .114 * s(2 * F) + .059 * s(2 * D - 2 * M) + .057 * s(2 * D - S - M) + .053 * s(2 * D + M) + .046 * s(2 * D - S) - .041 * s(S - M) - .035 * s(D) - .031 * s(S + M), lat = 5.128 * s(F) + .281 * s(M + F) + .278 * s(M - F) + .173 * s(2 * D - F);
  const [ra, dec] = equator(lon, lat, d), h = horizon(ra, dec, d), age = mod(lon - sunLon(d), 360); return { el: h.el - .95 * Math.cos(h.el * RAD), az: h.az, lit: (1 - Math.cos(age * RAD) * Math.cos(lat * RAD)) / 2, age }; };
// THE FORECAST, kept as hourly rows. wx: {t0, at, c, cl, p, sn, v, w, d, g, t}. sea: {t0, at, h, d, p, s}. A row is good for the hours that it covers, 48 h after its download at most
const rowAt = (r, key, now) => { if (!r || !Array.isArray(r[key]) || now - r.at > 48 * HOUR || now < r.t0) return null; const i = Math.floor((now - r.t0) / HOUR); for (let k = i; k >= Math.max(0, i - 3); k--) if (Number.isFinite(r[key][k])) return r[key][k]; return null; };
const weatherAt = (now, wx, sea) => { const g = k => rowAt(wx, k, now), code = g("c"), cloud = g("cl"), ok = code !== null && cloud !== null, wind = g("w"), hs = rowAt(sea, "h", now), gust = g("g");
  const wetNow = c => c !== null && ((c >= 51 && c <= 67) || (c >= 80 && c <= 82) || c >= 95), white = c => c !== null && ((c >= 71 && c <= 77) || c === 85 || c === 86), before = h => rowAt(wx, "c", now - h * HOUR), vis = g("v"), rain = g("p");
  return { ok, code, cloud: ok ? cloud : 45, wind, gust, dir: g("d"), temp: g("t"), vis, rain: ok && wetNow(code) ? Math.max(rain ?? .3, .2) : 0, snow: ok && white(code), thunder: ok && code >= 95, fog: ok && (code === 45 || code === 48 || (vis !== null && vis < 900 && !wetNow(code))), rained: ok && (wetNow(code) || wetNow(before(1))), snowed: ok && [0, 3, 6, 9, 12].some(h => white(before(h))),
    hs, waveDir: rowAt(sea, "d", now), period: rowAt(sea, "p", now), swell: rowAt(sea, "s", now), seaFrom: hs !== null ? "model" : wind !== null ? "wind" : "neutral" }; };
// THE STATE OF THE SEA, 0 calm to 5 heavy storm: significant height, corrected by the local wind and the kind of wave
const seaState = w => { let h = w.hs !== null ? w.hs : w.wind !== null ? .018 * w.wind * w.wind + .5 : 1; if (w.hs !== null && w.wind !== null) { if (w.wind < 4.5 && (w.period ?? 0) >= 11) h *= .72; if (w.wind > 14) h += .06 * (w.wind - 14); } return h < .7 ? 0 : h < 1.5 ? 1 : h < 2.6 ? 2 : h < 4 ? 3 : h < 6 ? 4 : 5; };
const dayOfYear = now => { const y = new Date(now).getUTCFullYear(); return Math.floor((now - Date.UTC(y, 0, 1)) / DAY); };
// each year the seasons turn a few days sooner or later
const seasonAt = now => { const n = dayOfYear(now), y = new Date(now).getUTCFullYear(), j = k => Math.round((hash(300 + k, y) - .5) * 10); return n < 68 + j(1) || n >= 331 + j(4) ? "winter" : n < 157 + j(2) ? "spring" : n < 254 + j(3) ? "summer" : "autumn"; };
// THE LIGHT: the real height and side of the sun, then what the sky lets through
const lightAt = (now, w) => { const s = sunAt(now), m = moonAt(now), am = s.az < 180, sea = seaState(w), grey = w.cloud > 82 || (w.rain > .25 && w.cloud > 75) || w.snow, wild = w.thunder || (grey && sea >= 3 && ((w.wind ?? 0) > 15 || w.rain > 2.5));
  let k, hour = s.el < -18 ? "noche" : s.el < -12 ? "crepúsculo astronómico" : s.el < -6 ? "crepúsculo náutico" : s.el < -1 ? "hora azul" : s.el < 7 ? (am ? "amanecer" : "atardecer") : s.az < 155 ? "mañana" : s.az < 205 ? "mediodía" : s.el < 17 ? "hora dorada" : "tarde";
  if (s.el < -10) k = w.fog ? "nightfog" : w.cloud > 78 || w.rain > .25 ? "nightcloud" : m.el > 6 && m.lit > .62 && m.az > 195 && m.az < 320 ? "night2" : m.el > 3 && m.lit > .18 ? "night1" : "night0";
  else if (w.fog) k = s.el < 5 ? "fogdim" : "fog"; else if (wild) k = s.el < 2 ? "dim" : "storm"; else if (grey) k = s.el < 5 ? "dim" : "overcast"; else if (s.el < -2.5) k = "blue";
  else if (s.el < 7) k = am ? "dawn" : "sunset"; else { const noon = s.az >= 155 && s.az < 205; k = noon ? "noon" : am ? "morning" : s.el < 17 ? "golden" : "afternoon"; if (w.cloud > 38 && k !== "golden") k += "b"; }
  return { k, hour, sun: s, moon: m, dark: s.el < 1.5 || ["dim", "storm", "fog", "fogdim"].includes(k), night: s.el < -10 }; };
// WHAT LIVES AROUND IT. Each kind has a slot of time and a chance drawn from the seed: opening or refreshing the widget never draws again
const slot = (id, hours, now) => { const t = now / (hours * HOUR) + id * .137, i = Math.floor(t); return { i, p: t - i, r: n => hash(id * 101 + n, i) }; };
const nightOf = now => Math.floor((now - 12 * HOUR) / DAY);
const skyEvents = (now, n = nightOf(now)) => { const doy = dayOfYear(now), r = k => hash(900 + k, n), shower = (doy >= 221 && doy <= 225) || (doy >= 345 && doy <= 348) || (doy >= 1 && doy <= 3); return { aurora: n > nightOf(ISLE.born) + 9 && (doy > 250 || doy < 105) && r(1) < .030, glow: doy > 180 && doy < 300 && r(2) < .16, meteor: r(3) < (shower ? .6 : .03) }; };
const ROUTES = { "trawler-r": [-62, -40, 62, -68], "trawler-l": [62, -34, -62, -72], "yacht-r": [8, 78, 62, 61], "yacht-l": [62, -46, -62, -69], "tender-l": [62, -49, 38, -38], "coaster-r": [-78, 105, 78, 97] };
const lifeAt = (now, w, L, sea) => { const out = [], doy = dayOfYear(now), day = L.sun.el > 0, calm = sea <= 2, mist = w.fog, put = (n, x, y, z = 0) => out.push({ n, x, y, z }), sail = (n, p) => { const [a, b, c, d] = ROUTES[n]; put(n, a + (c - a) * p, b + (d - b) * p); };
  const warm = doy > 95 && doy < 290, S = slot(1, 24 * 7, now), visit = Math.floor(now / DAY) % 7 === Math.floor(S.r(1) * 5) && S.r(2) < .36, h = mod(now / HOUR, 24);
  if (visit && sea <= 1 && !mist && h > 9 && h < 15.5) { if (h < 9.8) sail("tender-l", clamp((h - 9) / .8, 0, 1)); else put("tender-j", 15.3, -22.3); }
  else { const a = slot(2, 3, now), b = slot(3, 4, now), c = slot(4, 7, now); if (c.r(1) < .055 && !mist) sail("coaster-r", c.p); else if (b.r(1) < (warm ? .17 : .025) && day && calm && !mist && (w.wind ?? 5) > 1.5 && (w.wind ?? 5) < 12) { const n = b.r(2) < .5 ? "yacht-r" : "yacht-l"; sail(n, b.p); } else if (a.r(1) < .17 && sea <= 3 && !mist) sail(a.r(2) < .5 ? "trawler-r" : "trawler-l", a.p); }
  const d = slot(5, 3, now), se = slot(6, 5, now), pu = slot(7, 3, now), co = slot(8, 3, now), gu = slot(9, 1.5, now), beasts = [];
  if (day && sea <= 3 && !mist && d.r(1) < .065) { const at = [[-30, -52], [37, -51], [6, -58], [47, 53], [-41, 55]][Math.floor(d.r(2) * 5)]; beasts.push([["dolphins-a", "dolphins-b", "dolphins-c"][Math.floor(now / (HOUR / 2)) % 3], at[0] + 6 * (d.p - .5), at[1] - 4 * (d.p - .5), 0]); }
  if (calm && se.r(1) < (doy > 240 && doy < 340 ? .15 : .08)) beasts.push(se.r(2) < .5 ? ["seal-b", 29.2, -23.2, 1.4] : ["seal-a", -42.2, -28.4, 1.1]);
  if (day && doy > 98 && doy < 214 && pu.r(1) < .36 && !w.thunder) beasts.push(pu.r(2) < .55 ? ["puffins-a", -17, -28.6, 10.0] : ["puffins-b", 26.6, 5.6, 8.3]);
  if (day && sea <= 4 && co.r(1) < .15) beasts.push(co.r(2) < .5 ? ["cormorant", 18.7, -19.9, 1] : ["cormorant", 39.6, -15, .95]);
  if (day && !w.thunder && !mist && gu.r(1) < (doy > 60 && doy < 240 ? .34 : .24) && (w.wind ?? 6) < 19) { const at = [[-33, -22, 20], [21, -27, 17], [27, 34, 22], [-31, 38, 22], [4, -41, 13]][Math.floor(gu.r(2) * 5)], q = gu.p * 10 - 5; beasts.push([["gulls-a", "gulls-b", "gulls-c"][Math.floor(gu.r(3) * 3)], at[0] + q, at[1] + q * .5, at[2]]); }
  beasts.slice(0, out.length ? 2 : 3).forEach(b => put(...b)); return out; };
// EVERYTHING that shows at this moment: the picture, the layers over it and the living things
const worldAt = (now, wx, sea) => { const w = weatherAt(now, wx, sea), L = lightAt(now, w), s0 = seaState(w), k0 = L.k, half = Math.floor(now / (HOUR / 2)), ev = skyEvents(now), fx = []; let k = k0, s = s0, se = seasonAt(now);
  if (w.thunder && L.sun.el < 14 && half % 3 === 0) k = "flash";
  if (["storm", "flash"].includes(k)) s = Math.max(3, s); if (["fog", "fogdim", "nightfog"].includes(k)) s = Math.min(2, s);
  const life = k === "flash" ? [] : lifeAt(now, w, L, s), set = k === "flash" || k.startsWith("night") ? "night" : se === "winter" && w.ok && s <= 4 && (w.snowed || ((w.temp ?? 9) < 1.5 && L.sun.el < 14)) && ["dawn", "morning", "noon", "golden", "overcast", "dim", "blue"].includes(k) ? "frost" : se;
  if (L.dark || k === "blue" || k === "sunset") fx.push("beam" + mod(half * 3 + Math.floor(half / 8), 8));
  const clear = w.ok ? w.cloud < 55 : false;
  if (k === "night0" || k === "night1") { if (ev.aurora && clear && L.sun.el < -14) fx.push("aurora"); else if (ev.glow && s <= 2 && L.moon.lit * (L.moon.el > 0) < .4) fx.push("biolum" + s); else if (ev.meteor && clear && Math.floor(half / 2) % 4 === 0) fx.push("meteor"); }
  if (w.rained && w.cloud <= 82 && !["overcast", "dim", "storm"].includes(k) && L.sun.az < 185 && L.sun.el > 4 && L.sun.el < 44 && !w.thunder && !w.fog) fx.push(hash(950, Math.floor(now / (3 * HOUR))) < .22 ? "rainbow2" : "rainbow");
  if (s === 0 && (k === "noon" || k === "morning" || k === "afternoon") && slot(11, 3, now).r(1) < .3) fx.push("fish");
  if (w.snow) fx.push("snow"); else if (w.rain > 0 && !["fog", "fogdim", "nightfog"].includes(k)) fx.push(w.rain > 2.2 || w.thunder ? "rainheavy" : "rain");
  return { w, L, sea: s, season: se, set, light: k, fx, life, base: (set === "night" ? "night/" : set + "/") + k + "-" + s + ".jpg" }; };
// which cut-out goes with the light
const lifeLight = k => ({ morningb: "overcast", noonb: "noon", afternoonb: "afternoon", fog: "overcast", fogdim: "dim", storm: "dim", flash: "dim", night1: "night0", nightcloud: "night0", nightfog: "night0" }[k] || k);
// THE CAMERA of the scale model: a point of the island to the share of the picture (0..1, y down)
const LENS = { e: 38 * RAD, far: 430, aim: [1.5, 0, 10.5], wide: 101, ratio: 1144 / 1092 };
const project = (x, y, z) => { const c = Math.cos(LENS.e), s = Math.sin(LENS.e), px = x - LENS.aim[0], py = y, pz = z - LENS.aim[2], depth = LENS.far + py * c - pz * s, f = LENS.far / depth / LENS.wide; return [.5 + px * f, .5 - (py * s + pz * c) * f / LENS.ratio]; };
const SIZE = { "trawler-r": [27, 15, 1.6], "trawler-l": [27, 15, 1.6], "yacht-r": [24, 17, 4.2], "yacht-l": [24, 17, 4.2], "tender-l": [27, 16, 1.4], "tender-j": [12, 9, 1.4], "coaster-r": [48, 16, 1.8], "dolphins-a": [12, 8, .4], "dolphins-b": [12, 8, .4], "dolphins-c": [12, 8, .4], "seal-a": [6, 5, .4], "seal-b": [8, 6, .4], "gulls-a": [11, 8, 1], "gulls-b": [11, 8, 1], "gulls-c": [7, 5, 1], cormorant: [7, 6, .4], "puffins-a": [6, 4, .4], "puffins-b": [5, 4, .4] };
