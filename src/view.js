// THE WIDGET. Small shows the light, the sea and the sky; medium and larger add boats and animals. 1 finished picture of the island for this hour, season and sea, and up to 6 clear layers over it. No words, no controls
const CDN = "https://cdn.jsdelivr.net/gh/jjrmanzanera/the-lighthouse-assets@", ASSETS = "1", REV = __REV__;
const VIEW = "__VIEW__", PLACE = "latitude=51.77&longitude=", TAIL = "&timeformat=unixtime&timezone=GMT&past_days=1&forecast_days=3";
const WEATHER = "https://api.open-meteo.com/v1/forecast?" + PLACE + "-10.54&hourly=weather_code,cloud_cover,precipitation,visibility,wind_speed_10m,wind_direction_10m,wind_gusts_10m,temperature_2m&wind_speed_unit=ms" + TAIL;
const MARINE = "https://marine-api.open-meteo.com/v1/marine?" + PLACE + "-10.75&hourly=wave_height,wave_direction,wave_period,swell_wave_height&cell_selection=sea" + TAIL;
const FULL = { maxWidth: "infinity", maxHeight: "infinity" }, SOUL = { small: [.445, .345, 1.62], medium: [.5, .335, 1], large: [.5, .5, 1], extraLarge: [.47, .5, 1], extraWide: [.5, .345, 1] };
const from = set => CDN + (REV[set] || REV.night) + "/";
const rows = (h, map) => { const n = h?.time?.length, out = {}; if (!(n > 3) || !Number.isFinite(h.time[0])) return null; for (const [k, name, digits] of map) { const a = h[name]; if (Array.isArray(a) && a.length === n) out[k] = a.map(v => Number.isFinite(v) ? +v.toFixed(digits) : null); } out.t0 = h.time[0] * 1000; return out; };
const get = async url => { for (let i = 0; i < 2; i++) { try { const r = await fetch(url); if (r.ok) return (await r.json())?.hourly; if (r.status < 500 && r.status !== 429) return null; } catch (e) { console.log("no reply", i); } if (!i) await sleep(1200); } return null; };
const label = W => "Isla atlántica con faro, " + W.L.hour + (W.w.fog ? ", niebla" : W.w.rain ? ", lluvia" : W.w.snow ? ", nieve" : "") + ", " + ["mar en calma", "marejadilla", "marejada", "mar gruesa", "temporal", "temporal intenso"][W.sea];
// what the larger view needs to show the same moment: public weather, as numbers in base 36
const passport = (now, W, s) => { const w = W.w, n = (v, k = 1) => v === null || v === undefined ? "x" : Math.round(v * k).toString(36); return "#lh-" + [Math.round(now / 60000), w.code, w.cloud, w.rain * 10, w.wind === null ? null : w.wind * 10, w.dir, w.temp === null ? null : (w.temp + 60) * 10, w.vis === null ? null : w.vis / 100, w.hs === null ? null : w.hs * 100, w.waveDir, w.period === null ? null : w.period * 10, s.wx ? Math.round(s.wx.at / 60000) : null].map(v => n(v)).join("-"); };
function scene(ctx) {
  const w = ctx.width, h = ctx.height, now = Math.max(ctx.now, ISLE.born), s = ctx.state, W = worldAt(now, s.wx, s.sea), [cx, cy, zoom] = SOUL[ctx.family] || SOUL.large, P = Math.max(w, h / LENS.ratio) * zoom, Q = P * LENS.ratio, ox = clamp(w / 2 - cx * P, w - P, 0), oy = clamp(h / 2 - cy * Q, h - Q, 0);
  const place = (url, x, y, a, b, o = {}) => ZStack({ width: a, height: b, offset: { x, y } }, Image(url, { mode: "fill", width: a, height: b, media: true, ...o })), big = Math.max(P / w, Q / h, 1), fit = big > 1.01 ? big : 1,
    all = (url, o) => place(url, ox + (P - P / fit) / 2, oy + (Q - Q / fit) / 2, P / fit, Q / fit, fit > 1 ? { ...o, scale: fit } : o);   // other sizes show a part of the same picture, drawn larger from its centre
  const nodes = [all(from(W.set) + W.base, { label: label(W) })], key = lifeLight(W.light) === "noon" ? (W.season === "spring" || W.season === "summer" ? "noonhigh" : "noonlow") : lifeLight(W.light);
  for (const l of ctx.family === "small" ? [] : W.life) { const [a, b, up] = SIZE[l.n], [u, v] = project(l.x, l.y, l.z + up), pw = a / LENS.wide * P, ph = b / LENS.wide * P, x = ox + u * P - pw / 2, y = oy + v * Q - ph / 2; if (x > w || y > h || x + pw < 0 || y + ph < 0) continue; nodes.push(place(from("night") + "life/" + l.n + "-" + key + ".png", x, y, pw, ph, { mode: "fit", label: l.n.split("-")[0], opacity: W.w.fog ? .7 : 1 })); }
  for (const f of W.fx) nodes.push(all(from("night") + "fx/" + f + ".png", { label: "", opacity: f.startsWith("beam") ? (W.L.night ? 1 : W.light === "sunset" ? .5 : .72) * (W.light === "nightfog" ? 1 : .92) : 1 }));
  const small = ctx.family === "small", tw = small ? 78 : w - 32, th = small ? 78 : h - 32;   // the unseen place to tap
  return ZStack({ align: "topLeading", fullBleed: true, padding: 0, ...FULL, frameAlign: "topLeading", containerBackground: { linear: W.L.night ? ["#0A1A2C", "#0A1A2C"] : ["#17424C", "#17424C"] }, tint: "#E8B65A", color: "#EFE9DA" }, ZStack({ align: "topLeading", width: w, height: h, frameAlign: "topLeading" }, nodes),
    ZStack({ width: tw, height: th, offset: { x: (w - tw) / 2, y: (h - th) / 2 } }, Link(VIEW + passport(now, W, s), Rectangle({ width: tw, height: th, fill: "#00000001", label: "Abrir la vista ampliada del faro" }))));
}
widget = {
  layout: 2,
  // createdAt and the seed live in ISLE too: if the phone loses this state, the same island comes back
  initialState: { v: ISLE.schema, seed: ISLE.seed, createdAt: ISLE.born, assets: ASSETS, lastUpdate: 0, wx: null, sea: null },
  refreshMinutes: 30,
  async load(ctx) { const s = ctx.state, now = ctx.now, kept = storage.get("forecast", null) || {}; s.v = ISLE.schema; s.seed = ISLE.seed; s.createdAt = ISLE.born; s.assets = ASSETS; s.wx = s.wx ?? kept.wx ?? null; s.sea = s.sea ?? kept.sea ?? null;
    const old = r => !r || now - r.at > 55 * 60000 || r.at > now + HOUR, [a, b] = await Promise.all([old(s.wx) ? get(WEATHER) : undefined, old(s.sea) ? get(MARINE) : undefined]);
    const wx = a && rows(a, [["c", "weather_code", 0], ["cl", "cloud_cover", 0], ["p", "precipitation", 1], ["v", "visibility", 0], ["w", "wind_speed_10m", 1], ["d", "wind_direction_10m", 0], ["g", "wind_gusts_10m", 1], ["t", "temperature_2m", 1]]), sea = b && rows(b, [["h", "wave_height", 2], ["d", "wave_direction", 0], ["p", "wave_period", 1], ["s", "swell_wave_height", 2]]);
    if (wx?.c && wx.cl) s.wx = { ...wx, at: now }; if (sea?.h) s.sea = { ...sea, at: now }; if (wx || sea) { s.lastUpdate = now; storage.set("forecast", { wx: s.wx, sea: s.sea }); } },   // no reply: the last good forecast stays, up to 48 h, then a neutral sky. It never throws: iOS would print a line of text over the picture
  timeline(ctx) { return [30, 60, 90, 120, 180, 270, 390].map(m => ({ at: ctx.now + m * 60000, state: {} })); },
  render(ctx) { return scene(ctx); },
  extraWide: ctx => widget.render(ctx),
};
