// Assign each language to a region from its coordinates and write the public JSON database.
import fs from "node:fs";
import { createRequire } from "node:module";
import { geoContains, geoBounds, geoDistance, geoCentroid } from "d3-geo";
import { feature } from "topojson-client";
const require = createRequire(import.meta.url);
const D = process.argv[2];
const langs = JSON.parse(fs.readFileSync(`${D}/merged.json`, "utf8"));
const rows = fs.readFileSync(`${D}/countries.csv`, "utf8").trim().split("\n").slice(1).map((l) => l.match(/("([^"]*)"|[^,]*)(,|$)/g).map((x) => x.replace(/,$/, "").replace(/^"|"$/g, "")));
const REG = ["Europe", "Middle East & Caucasus", "Central & North Asia", "South Asia", "East Asia", "Southeast Asia", "North Africa", "West Africa", "Central Africa", "East Africa", "Southern Africa", "North America", "Central America & Caribbean", "South America", "Australia & Pacific", "Unplaced"];
const sub = { "Northern Europe": 0, "Western Europe": 0, "Southern Europe": 0, "Eastern Europe": 0, "Western Asia": 1, "Central Asia": 2, "Southern Asia": 3, "Eastern Asia": 4, "South-eastern Asia": 5, "Northern Africa": 6, "Western Africa": 7, "Middle Africa": 8, "Eastern Africa": 9, "Southern Africa": 10, "Northern America": 11, "Central America": 12, Caribbean: 12, "South America": 13, "Australia and New Zealand": 14, Melanesia: 14, Micronesia: 14, Polynesia: 14 };
const by2 = {}, byNum = {};
for (const r of rows) { const i = sub[r[7]] ?? sub[r[6]]; const v = { name: r[0].replace(/,.*| \(.*/, ""), reg: r[1] === "RU" ? 2 : r[1] === "TW" ? 4 : i, a2: r[1] }; by2[r[1]] = v; byNum[r[3]] = v; }
by2.GB.name = "United Kingdom"; by2.US.name = "United States"; by2.CD.name = "DR Congo"; by2.KR.name = "South Korea"; by2.KP.name = "North Korea";
const topo50 = JSON.parse(fs.readFileSync(require.resolve("world-atlas/countries-50m.json")));
const fs50 = feature(topo50, topo50.objects.countries).features.map((f) => ({ f, b: geoBounds(f), c: geoCentroid(f), v: byNum[f.id] })).filter((x) => x.v);
const locate = (lo, la) => fs50.find(({ f, b }) => la >= b[0][1] && la <= b[1][1] && (b[0][0] > b[1][0] || (lo >= b[0][0] && lo <= b[1][0])) && geoContains(f, [lo, la]))?.v;
const RTL = /[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF\u07C0-\u07FF]/;
const SC = [["Arab", /[\u0600-\u06FF\u0750-\u077F]/], ["Hebr", /[\u0590-\u05FF]/], ["Syrc", /[\u0700-\u074F]/], ["Thaa", /[\u0780-\u07BF]/], ["Nkoo", /[\u07C0-\u07FF]/], ["Deva", /[\u0900-\u097F]/], ["Beng", /[\u0980-\u09FF]/], ["Guru", /[\u0A00-\u0A7F]/], ["Gujr", /[\u0A80-\u0AFF]/], ["Orya", /[\u0B00-\u0B7F]/], ["Taml", /[\u0B80-\u0BFF]/], ["Telu", /[\u0C00-\u0C7F]/], ["Knda", /[\u0C80-\u0CFF]/], ["Mlym", /[\u0D00-\u0D7F]/], ["Sinh", /[\u0D80-\u0DFF]/], ["Thai", /[\u0E00-\u0E7F]/], ["Laoo", /[\u0E80-\u0EFF]/], ["Tibt", /[\u0F00-\u0FFF]/], ["Mymr", /[\u1000-\u109F\uAA60-\uAA7F]/], ["Geor", /[\u10A0-\u10FF\u1C90-\u1CBF]/], ["Ethi", /[\u1200-\u139F]/], ["Cans", /[\u1400-\u167F]/], ["Khmr", /[\u1780-\u17FF]/], ["Olck", /[\u1C50-\u1C7F]/], ["Tfng", /[\u2D30-\u2D7F]/], ["Mtei", /[\uABC0-\uABFF]/], ["Hmng", /[\u{16B00}-\u{16B8F}]/u], ["Armn", /[\u0530-\u058F]/], ["Hira", /[\u3040-\u30FF]/], ["Hang", /[\uAC00-\uD7AF]/], ["Hani", /[\u3400-\u9FFF]/], ["Cyrl", /[\u0400-\u052F]/], ["Grek", /[\u0370-\u03FF]/]];
const stats = {};
const out = langs.map((l) => {
  let v = l.cc.length === 1 ? by2[l.cc[0]] : null;
  if (!v && l.lo != null) v = locate(l.lo, l.la);
  if (!v && l.cc.length) v = by2[l.cc[0]];
  if (!v && l.lo != null) v = [...fs50].sort((a, b) => geoDistance(a.c, [l.lo, l.la]) - geoDistance(b.c, [l.lo, l.la]))[0].v;
  let r = v?.reg ?? 15;
  if (v?.a2 === "RU" && l.lo != null && l.lo > 0 && l.lo < 58 ) r = l.la < 45 && l.lo > 38 ? 1 : 0;
  if (l.id === "pes") r = 1;
  const o = { i: l.id, n: l.n, r, s: l.s };
  if (l.al?.length) o.al = l.al;
  if (v) o.c = v.name;
  if (l.f) o.f = l.f;
  if (l.la != null) { o.y = l.la; o.x = l.lo; }
  if (l.sg) o.sg = 1;
  if (l.t) {
    o.t = l.t; const sc = SC.find(([, re]) => re.test(l.t)); if (sc) o.sc = sc[0]; if (RTL.test(l.t)) o.d = 1;
    if (l.rm) o.rm = l.rm; if (l.pr) o.pr = l.pr; o.src = l.src.map((s) => s[0] === "w" ? (s === "wiktionary" ? "w" : "v") : s === "guides" ? "p" : s[0]).join("");
    if (l.alt?.length) o.alt = l.alt; if (l.g) o.g = l.g; if (l.mac) o.m = l.mac;
  }
  stats[l.s] = (stats[l.s] || 0) + 1;
  return o;
});
// attested first, then related words, then languages still waiting
const head = out.slice(0, 34), rest = out.slice(34), k = (o) => (o.s >= 1 ? 0 : o.s ? 1 : 2);
rest.sort((a, b) => k(a) - k(b) || a.n.localeCompare(b.n));
const list = [...head, ...rest];
fs.mkdirSync("public/data", { recursive: true });
fs.writeFileSync("public/data/languages.json", JSON.stringify({ regions: REG, languages: list }));
const w = JSON.parse(fs.readFileSync(require.resolve("world-atlas/countries-110m.json")));
w.objects = { countries: w.objects.countries };
w.objects.countries.geometries = w.objects.countries.geometries.filter((g) => g.id !== "010");
for (const g of w.objects.countries.geometries) g.properties = { name: g.properties.name, r: byNum[g.id]?.reg ?? (g.properties.name === "Kosovo" ? 0 : g.properties.name === "N. Cyprus" ? 1 : g.properties.name === "Somaliland" ? 9 : 15) };
fs.writeFileSync("public/data/world.json", JSON.stringify(w));
const sum = { total: list.length, verified: stats[2] || 0, sourced: stats[1] || 0, related: stats[0.5] || 0, missing: stats[0] || 0 };
fs.mkdirSync("src/data", { recursive: true });
fs.writeFileSync("src/data/stats.json", JSON.stringify(sum, null, 2));
console.log(sum, REG.map((n, i) => `${n}:${list.filter((l) => l.r === i).length}`).join(" "), list.filter((l) => l.x == null).length, "no coords");
console.log(JSON.stringify(list.slice(0, 12), null, 0));
