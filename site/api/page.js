// The site's static pages (site/public/*.html, written by site/build.py), served with today's date in CZ time at the top: the
// originator's decision of 30 October 2026 (CZ 1430) made CZ time the basis of the site's dates, on every page. The files are
// bundled with this function (vercel.json, includeFiles) and read once per instance; the build leaves a fallback where the date
// goes (<!--cz-now--> … <!--/cz-now-->), which room/cztime.js replaces with the reader's date: it turns at midnight where the reader
// is (the originator's decision of 7 November 2026, CZ 1438), read from the time zone of the reader's network (cztime.js, readerZone).
// The CDN keeps each page apart for each time zone (Vary: X-Vercel-IP-Timezone), until midnight there. /calendar also gets, in its place (<!--cz-cal--> … <!--/cz-cal-->), today in every calendar, the converter
// with what was typed, and the conversion.
const fs = require("node:fs");
const path = require("node:path");
const CZ = require("../room/cztime.js");
const MD = require("../room/md.js");
const FIG = require("../room/figure.js");   // the day's figure (rc-12): the converter's result shows the figure of the day converted
const { fillWeight } = require("../room/weight.js");
const crypto = require("node:crypto");
// The same policy as the room's pages: nothing loads from elsewhere, no page can frame these, forms post here only. The one inline script
// on the site (/ask: a copy button) is allowed by its own hash, computed here from the file served, so that it cannot drift.
const CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; manifest-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'";
// the scripts the policy names by hash: the one that runs (/ask) and the speculation rules, which are data (stage 5, CZ 1433); JSON-LD needs none
const scriptHashes = (html) => [...html.matchAll(/<script(?: type="speculationrules")?>([\s\S]*?)<\/script>/g)].map((m) => `'sha256-${crypto.createHash("sha256").update(m[1], "utf8").digest("base64")}'`);
const cspFor = (html) => { const h = scriptHashes(html); return h.length ? `${CSP}; script-src ${h.join(" ")}` : CSP; };
// the page's title says what was converted, or what was wrong, so that a tab and a screen reader say it too
const plainText = (h) => h.replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/\s+/g, " ").trim();
function resultTitle(html) {
  const err = /<p class="pending" role="alert" id="(?:result|time-result)">([\s\S]*?)<\/p>/.exec(html);
  if (err) return `Error: ${plainText(err[1]).slice(0, 90)} · CZ calendar`;
  const t = /<h3 id="h-time-result">([\s\S]*?)<\/h3>/.exec(html) || /<h3 id="h-result">([\s\S]*?)<\/h3>/.exec(html);
  return t ? `${plainText(t[1]).slice(0, 90)} · CZ calendar` : null;
}

const PAGES = /^(core(\.[a-z]{2,3}(-[A-Za-z0-9]{1,8})?)?|record|objections|ask|machine|about|archive|calendar|civilization-zero-infographic|civilization-zero-evidence-atlas|civilization-zero-images|press|charter|how-it-is-built|embed)$/;
const files = new Map();
function read(name) {
  if (files.has(name)) return files.get(name);
  let html = null;
  for (const dir of [path.join(process.cwd(), "public"), path.join(__dirname, "..", "public")]) {
    try { html = fs.readFileSync(path.join(dir, `${name}.html`), "utf8"); break; } catch { /* the next place */ }
  }
  if (html !== null) files.set(name, html);
  return html;
}

const esc = CZ.escHtml;
const plural = (n, w) => `${CZ.fmtInt(n)} ${w}${Math.abs(n) === 1 ? "" : "s"}`;
function since(D) {   // "1,430 days after Coordinate Zero": the CZ calendar counts only days (the originator's decision of 30 Oct 2026)
  if (D === 0) return "Coordinate Zero itself";
  return `${plural(Math.abs(D), "day")} ${D < 0 ? "before" : "after"} Coordinate Zero`;
}
const fromToday = (n) => (n === 0 ? "today" : n > 0 ? `in ${plural(n, "day")}` : `${plural(-n, "day")} ago`);
const num = (n) => (n < 0 ? `−${-n}` : String(n));   // a day number as printed: no separators, a true minus
// each calendar in its own script (the originator's decision of 30 Oct 2026): Persian for the Solar Hijri, Arabic for the Lunar Hijri
const fa = (x) => `<bdi class="cz-native" lang="fa" dir="rtl">${esc(x)}</bdi>`;
const ar = (x) => `<bdi class="cz-native" lang="ar" dir="rtl">${esc(x)}</bdi>`;
const NAME = { "solar-hijri": fa("هجری شمسی"), "lunar-hijri": ar("التقويم الهجري") };
const nativeOf = (r) => (r.calendar === "solar-hijri" ? fa(r.native) : r.calendar === "lunar-hijri" ? ar(r.native) : esc(r.native));
const lunarCell = (lh) => `<bdi class="cz-native" lang="ar" dir="rtl">${esc(lh.native_long)} <span class="src">(${lh.method === "umm-al-qura" ? "أم القرى" : "الحساب الجدولي، تقريبي"})</span></bdi>`;
const czLink = (D, text) => `<a class="cz-date" href="${CZ.converterHref(D)}">${esc(text)}</a>`;

function rows(list) { return `<table class="cz-result">${list.map(([k, v]) => `<tr><th scope="row">${k}</th><td>${v}</td></tr>`).join("")}</table>`; }
// A figure for every day (rc-12): the frame is the build's (room/cz-bar.json, dayfigure: the first page's tracks, and the Core's SHA-256 as
// the build computed it from the Core's bytes); the sixteen arcs are computed here for the day converted, by the first page's own function
// (room/figure.js). A day before Day 0 has its figure by the same rule (the mathematical modulo). Nothing if the frame is missing.
function dayFigure(day) {
  const f = CZ.barTemplates().dayfigure;
  if (!f || typeof f.html !== "string" || !/^[0-9a-f]{64}$/.test(String(f.core_sha256))) return "";
  const rings = FIG.rings(day, FIG.constants(f.core_sha256)), n = CZ.fmtInt(day);
  return f.html.replace(/__FIG_(RINGS|DAY)__/g, (m0, k) => (k === "RINGS" ? rings : n));
}
// The sixteen (/civilization-zero-images, rc-16): sixteen places, one for each ring of the day's figure. The page as built stands in ring
// order (place k is ring k) with no numbers; here each ring's number that day is computed by the first page's own function
// (room/figure.js), the places are written in that order — lowest number first, a tie inner ring first — so that the order read is the
// order seen, each with its number; the first two frames are asked for at once and the others when they come near; and the day's unit
// (the figure, the day, the sixteen numbers lowest first, each a link to its place) stands in the place the build left for it; the
// standfirst's first sentence, which as built says the places stand in ring order, says they stand in the order of the rings' numbers.
// All of it or nothing: if the frame of the figure, the build's markers or the standfirst are missing, the page stays as built, which
// is true of what it shows.
function sixteenOrder(nums) { return nums.map((n, k) => k).sort((a, b) => (Number(nums[a]) - Number(nums[b])) || (a - b)); }
const WALL_RE = /(<!--cz-16--><ol[^>]*>)([\s\S]*?)(<\/ol><!--\/cz-16-->)/, UNIT_RE = /<!--cz-16u-->[\s\S]*?<!--\/cz-16u-->/;
function sixteen(html, day) {
  const T = CZ.barTemplates(), f = T.dayfigure, u = T.sixteen;
  if (!f || !u || typeof u.unit !== "string" || !/^[0-9a-f]{64}$/.test(String(f.core_sha256))) return html;
  const lede = Array.isArray(u.lede) && u.lede.length === 2 && u.lede.every((x) => typeof x === "string" && x) ? u.lede : null;
  if (!lede || !html.includes(`<p>${lede[0]} `)) return html;
  const m = WALL_RE.exec(html); if (!m) return html;
  const items = m[2].match(/<li id="p\d+">[\s\S]*?<\/li>/g) || [];
  if (items.length !== 16 || items.join("") !== m[2]) return html;
  const K = FIG.constants(f.core_sha256), nums = FIG.places(day, K), order = sixteenOrder(nums);
  let held = 0;
  const places = order.map((k) => {
    let it = items[k].replace("<b></b>", `<b>${nums[k]}</b>`).replace(' loading="lazy"', "");
    if (it.includes("<img ")) { held += 1; if (held > 2) it = it.replace(/(<img [^>]*?)>/, '$1 loading="lazy">'); }
    return it;
  }).join("");
  const links = order.map((k) => `<a href="#p${k}">${nums[k]}</a>`);
  const fours = [0, 4, 8, 12].map((j) => links.slice(j, j + 4).join("&nbsp;")).join(" ");
  const unit = u.unit.replace(/__(FIG_RINGS|DAY|NUMS)__/g, (m0, k) => (k === "FIG_RINGS" ? FIG.rings(day, K) : k === "DAY" ? CZ.fmtInt(day) : fours));
  return html.replace(`<p>${lede[0]} `, () => `<p>${lede[1]} `)
             .replace(WALL_RE, () => m[1].replace('aria-label="The sixteen places"', `aria-label="The sixteen places, in today's order"`) + places + m[3]).replace(UNIT_RE, () => `<!--cz-16u-->${unit}<!--/cz-16u-->`);
}
// The sixteen as Markdown: a held place is its number, its sentence, the day its frame is dated (a link to the frame) and where the
// film is. The frame's text alternative is for a reader of the page who cannot see the frame; this form shows no frame.
const HELD_RE = /<li id="p(\d+)"><figure><figcaption>(<b>\d*<\/b>) ([^<]*)<\/figcaption><a href="([^"]+)"><img [^>]*? alt="[^"]*?Above: CZ (\d+) [^"]*"[^>]*><\/a><p>([\s\S]*?)<\/p><\/figure><\/li>/g;
function sixteenMd(html) {
  return html.replace(WALL_RE, (m0, a, items, z) => a + items.replace(HELD_RE, (m1, k, b, s, full, d, film) => `<li id="p${k}">${b} ${s} <a href="${full}">Frame dated CZ ${d}</a>. ${film}</li>`) + z);
}
function dateResult(r, today) {
  const x = CZ.describe(r.day), g = x.gregorian, sh = x.solar_hijri, lh = x.lunar_hijri;
  const head = r.today ? `Today is ${esc(x.cz.date)}` : r.calendar === "cz" ? `${esc(r.native)} is ${esc(`${x.weekday}, ${g.text}`)}` : `${nativeOf(r)} = ${esc(x.cz.date)}`;
  const data = `/api/calendar?d=${encodeURIComponent(x.cz.machine)}&c=cz`;
  return `<section id="result" aria-labelledby="h-result"><h3 id="h-result">${head}</h3>
${dayFigure(r.day)}
${rows([
    ["CZ", `<strong><data value="${r.day}">${esc(x.cz.date)}</data></strong> — ${esc(since(r.day))} · machine form <code>${esc(x.cz.machine)}</code>`],
    ["Gregorian", g.year >= 1 && g.year <= 9999 ? `<time datetime="${g.date}">${esc(`${x.weekday}, ${g.text}`)}</time>` : esc(`${x.weekday}, ${g.text}`)],
    [NAME["solar-hijri"], sh ? fa(sh.native_long) : "—"],
    [NAME["lunar-hijri"], lh ? lunarCell(lh) : "—"],
    ["Julian", esc(`${x.weekday}, ${x.julian.text}`)],
    ["Day numbers", `Julian Day Number ${num(x.jdn)} · Modified Julian Date ${num(x.mjd)} · Unix day ${num(x.unix_day)}`],
    ["From today", esc(fromToday(r.day - today))],
  ])}
<p class="src">This day as data: <a href="${esc(data)}">${esc(data)}</a></p></section>`;
}

// the date converter (#convert): today in each calendar, one to a line, the form, and the conversion; today is the reader's date
function calendarBlock(q, ms, zone = "UTC") {
  const local = CZ.localMs(ms, zone), T = CZ.barTemplates(), today = CZ.dayOf(local), t = CZ.describe(today);
  const d = String(q.get("d") ?? "").slice(0, 80), c = q.get("c") || "gregorian", cal = CZ.CALENDARS.includes(c) ? c : "gregorian";
  const timeAsked = String(q.get("t") ?? "").trim() !== "";
  const line = `<p class="cz-today-head">Today is ${czLink(today, t.cz.date)}</p><ul class="cz-today"><li><time datetime="${t.gregorian.date}">${esc(`${t.weekday}, ${t.gregorian.text}`)}</time></li>`
    + `<li>${fa(t.solar_hijri.native_long)}</li><li>${lunarCell(t.lunar_hijri)}</li></ul>`;
  const form = typeof T.calform === "string" ? CZ.fillTemplate(T.calform, CZ.fields(local), cal, timeAsked ? "" : esc(d)) : "";
  let out = "";
  if (d.trim() && !timeAsked) {
    const r = CZ.parse(d, cal, local);
    out = r.ok ? dateResult(r, today) : `<p class="pending" role="alert" id="result">${esc(r.error)}</p>`;
  }
  return `${line}\n${form}\n${out}`;
}

// the time converter (#time): a local date and time in a time zone, to CZ time: the moment's name in UTC (CZ 1438 10:00 UTC), the
// same for everyone; an empty date is today in that time zone. The zone chosen at first is the reader's, when the list has it
function timeBlock(q, ms, readerZone = "UTC") {
  const T = CZ.barTemplates(), zones = Array.isArray(T.zones) ? T.zones : [["UTC", "UTC"]];
  const d = String(q.get("d") ?? "").slice(0, 80), c = q.get("c") || "gregorian", cal = CZ.CALENDARS.includes(c) ? c : "gregorian";
  const zFirst = zones.some(([z]) => z === readerZone) ? readerZone : "UTC";
  const tq = String(q.get("t") ?? "").slice(0, 12), zq = String(q.get("z") ?? zFirst);
  const zone = CZ.canonicalZone(zq) || "UTC", zoneName = (zones.find(([z]) => z === zone) || [zone, zone])[1];   // one spelling per zone (CZ 1438)
  const zi = Math.max(0, zones.findIndex(([z]) => z === zone));
  const extra = { TVALUE: tq.trim() ? esc(d) : "", TTIME: esc(tq) };
  zones.forEach((_, i) => { extra[`Z${i}`] = i === zi ? " selected" : ""; });
  const form = typeof T.timeform === "string" ? CZ.fillTemplate(T.timeform, CZ.fields(CZ.localMs(ms, zone)), cal, "", extra) : "";
  if (!tq.trim()) return form;
  const time = CZ.parseTime(tq);
  if (!time) return `${form}\n<p class="pending" role="alert" id="time-result">A time of day is written HH:MM in 24 hours, for example 13:30.</p>`;
  const r = d.trim() ? CZ.parse(d, cal, CZ.localMs(ms, zone)) : { ok: true, day: CZ.todayIn(ms, zone), calendar: cal, native: "today", today: true };
  if (!r.ok) return `${form}\n<p class="pending" role="alert" id="time-result">${esc(r.error)}</p>`;
  const v = CZ.convertTime(r.day, time, zone);
  if (!v.ok) return `${form}\n<p class="pending" role="alert" id="time-result">${esc(v.error)}</p>`;
  const x = CZ.describe(r.day), stampUTC = `${CZ.czDay(v.day)} ${v.utc} UTC`;
  const localDate = r.calendar === "solar-hijri" ? fa(x.solar_hijri ? x.solar_hijri.native_long : r.native) : r.calendar === "lunar-hijri" && x.lunar_hijri ? lunarCell(x.lunar_hijri)
    : esc(`${x.weekday}, ${r.calendar === "julian" ? `${x.julian.text} (Julian)` : x.gregorian.text}`);
  const differs = v.day !== r.day ? `<p class="src">In UTC this moment falls on ${v.day < r.day ? "the day before" : "the next day"}: it is named with ${czLink(v.day, CZ.czDay(v.day))}; in ${esc(zoneName)} the date is ${czLink(r.day, CZ.czDay(r.day))}.</p>` : "";
  const twice = v.also && v.also.length ? `<p class="src" id="time-twice">${esc(v.local.time)} came twice that day in ${esc(zoneName)}, because the clocks were moved back: the first time (${esc(CZ.offsetText(v.offset))}) is shown above; the second, at ${esc(CZ.offsetText(v.also[0].offset))}, is ${czLink(v.also[0].day, `${CZ.czDay(v.also[0].day)} ${v.also[0].utc} UTC`)}.</p>` : "";
  return `${form}\n<section id="time-result" aria-labelledby="h-time-result"><h3 id="h-time-result">${esc(v.local.time)} in ${esc(zoneName)} = ${esc(stampUTC)}</h3>
${rows([
    ["CZ", `<strong>${czLink(v.day, stampUTC)}</strong>`],
    [`In ${esc(zoneName)}`, `${czLink(r.day, CZ.czDay(r.day))} · ${localDate} · ${esc(v.local.time)} <span class="src">(${esc(CZ.offsetText(v.offset))})</span>`],
    ...(v.also && v.also.length ? [[`${esc(v.local.time)} again`, `<strong>${czLink(v.also[0].day, `${CZ.czDay(v.also[0].day)} ${v.also[0].utc} UTC`)}</strong> <span class="src">(${esc(CZ.offsetText(v.also[0].offset))}, after the clocks went back)</span>`]] : []),
  ])}${differs}${twice}</section>`;
}

// The Link header of a page as HTML (CZ 1433, item 6): its Markdown first, then what vercel.json says for that address — a function's
// header replaces the one vercel.json gives, so those are repeated here (test/batch_a.test.js holds the two together). The JSON and text
// forms of /core and /record are files, and keep vercel.json's.
const CITE_AS = '<https://doi.org/10.5281/zenodo.23740317>; rel="cite-as"';
const SERVICE = '</api/openapi.json>; rel="service-desc"; type="application/vnd.oai.openapi+json"';
const LINKS = {
  core: `</core.txt>; rel="alternate"; type="text/plain", </core.json>; rel="alternate"; type="application/json", ${SERVICE}, ${CITE_AS}`,
  record: `</record.txt>; rel="alternate"; type="text/plain", </record.json>; rel="alternate"; type="application/json", ${SERVICE}, ${CITE_AS}`,
  calendar: `</calendar.json>; rel="alternate"; type="application/json", ${SERVICE}`,
};
const linkFor = (p) => [`<${MD.mdPath(p === "" ? "/" : `/${p}`)}>; rel="alternate"; type="text/markdown"`].concat(LINKS[p] ? [LINKS[p]] : []).join(", ");
// /how-it-is-built says which deployment serves it — the commit Vercel built it from — and what the latest daily check of the live site
// found (site/verify/live-check.mjs, run by the workflow verify-live, its result committed to archive/live-check/latest.json). The
// server reads that file from the repository when it makes the page, at most once in ten minutes per instance; the reader's browser
// loads nothing from there. If it cannot be read, the page says so. (The originator's decision of CZ 1433, item 4.)
const REPO = "https://github.com/civilizationzero/civilizationzero";
const LATEST = "https://raw.githubusercontent.com/civilizationzero/civilizationzero/main/archive/live-check/latest.json";
const DEPLOY_RE = /<!--cz-deploy-->[\s\S]*?<!--\/cz-deploy-->/;
let latest = { at: 0, v: null };
async function latestCheck(now) {
  if (now - latest.at < 600000) return latest.v;   // one read in ten minutes, whatever it found
  try {
    const r = await fetch(LATEST, { headers: { "user-agent": "cz-site/1.0 (+https://civilizationzero.ai/how-it-is-built)" }, signal: AbortSignal.timeout(2000) });
    if (!r.ok) throw new Error(`status ${r.status}`);
    const v = await r.json();
    if (!v || typeof v.checked_at !== "string" || !Number.isInteger(v.passed) || !Number.isInteger(v.total)) throw new Error("not a result");
    latest = { at: now, v };
  } catch { latest = { at: now, v: latest.v && Date.parse(latest.v.checked_at) > now - 86400000 ? latest.v : null }; }   // a result under a day old stays, with its date
  return latest.v;
}
function deployBlock(v, sha) {
  const commit = /^[0-9a-f]{40}$/.test(sha || "") ? sha : null;
  const here = commit ? `<p id="deployed" data-commit="${commit}">This page is served by the deployment built from commit <a href="${REPO}/commit/${commit}"><code>${commit.slice(0, 7)}</code></a> of the repository.</p>`
    : `<p id="deployed" class="pending">This copy of the page cannot say which deployment serves it.</p>`;
  if (!v) return `${here}\n<p class="pending">The latest daily check could not be read from the repository just now: <a href="${REPO}/tree/main/archive/live-check">the results</a>.</p>`;
  const against = typeof v.commit === "string" && /^[0-9a-f]{7,40}$/.test(v.commit)
    ? (commit && commit.startsWith(v.commit) ? ", against this deployment" : `, against the deployment of commit <a href="${REPO}/commit/${esc(v.commit)}"><code>${esc(v.commit.slice(0, 7))}</code></a>, which served the site then${commit ? "; this page is served by another" : ""}`) : "";
  const failed = Array.isArray(v.failed) && v.failed.length ? ` Failed: ${v.failed.slice(0, 12).map((f) => esc(String(f).slice(0, 160))).join("; ")}.` : "";
  const run = typeof v.run === "string" && v.run.startsWith(`${REPO}/actions/runs/`) ? `<a href="${esc(v.run)}">The run</a> · <a href="${REPO}/blob/main/archive/live-check/latest.json">the result as data</a>`
    : `<a href="${REPO}/blob/main/archive/live-check/latest.json">The result as data</a>`;
  return `${here}\n<p${v.passed === v.total ? "" : ' class="pending"'}>The latest daily check, ${CZ.whenHtml(v.checked_at)}: ${v.passed} of ${v.total} checks passed${against}.${failed} ${run}.</p>`;
}
// /ask/open/<name> (vercel.json rewrites it to ?open=<name>): the links of /ask that open another company's assistant with the short
// invitation filled in (CZ 1447). A redirect, never cached, so that every press reaches the routing middleware, which counts it by the
// link's name alone (middleware.js) — this function counts nothing and keeps nothing. The addresses are made by site/build.py from the
// frozen prompt file and checked byte for byte by site/check.py (api/ask-open.json). Only a link /ask offers now is served ("offered",
// from build.py's ASK_OPEN_LINKS): any other name is not found, the three included while none has been offered (review B of RC 1).
const OPEN = require("./ask-open.json");
function askOpen(res, name, head) {
  const to = (OPEN.offered || []).includes(name) && Object.prototype.hasOwnProperty.call(OPEN.to, name) ? OPEN.to[name] : null;
  if (!to) return false;
  res.statusCode = 302;
  res.setHeader("Location", to);
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Robots-Tag", "noindex, nofollow");
  res.setHeader("Content-Type", "text/plain; charset=utf-8");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.end(head ? "" : `Found: ${to}\n`);
  return true;
}
const CAL_RE = /<!--cz-cal-->[\s\S]*?<!--\/cz-cal-->/;
// the first sentence of /calendar (the originator's request of 23 Nov 2026): today's count in the words a searcher uses, the reader's day;
// the file as built says the same without a number. "30 November 2022, the day ChatGPT was released" is the page's own statement of day 0.
const DAY_RE = /<!--cz-day-->[\s\S]*?<!--\/cz-day-->/;
function dayLine(ms, zone = "UTC") {
  const f = CZ.fields(CZ.localMs(ms, zone));
  return `Today is day <data value="${f.DAYS}">${f.DAYS_FMT}</data> since ChatGPT was released on <time datetime="2022-11-30">30 November 2022</time>.`;
}
const TIME_RE = /<!--cz-time-->[\s\S]*?<!--\/cz-time-->/;
module.exports = async (req, res) => {
  if (!["GET", "HEAD"].includes(req.method)) {
    res.statusCode = 405; res.setHeader("Allow", "GET, HEAD"); res.setHeader("Content-Type", "text/plain; charset=utf-8");
    return res.end("Method not allowed\n");
  }
  const url = new URL(req.url, "http://x");
  // a request that names "open" gets the redirect or nothing: exactly one value, one of the names (review 1-2 A), never the page another
  // parameter names (review 1-2 C); anything else is not found, below
  const opens = url.searchParams.getAll("open");
  if (opens.length === 1 && askOpen(res, opens[0], req.method === "HEAD")) return;
  const p = opens.length ? "" : url.searchParams.get("p") || "";
  let status = 200, html = PAGES.test(p) ? read(p) : null;
  if (html === null) { status = 404; html = read("404") || "<!doctype html><title>Not found</title><p>Nothing is published at this address.</p>\n"; }
  const now = Date.now(), zone = CZ.readerZone(req.headers);   // the reader's date (CZ 1438): their network's time zone, read and kept nowhere
  const csp = cspFor(html);   // from the file as built, before anything from the request is put in (review of CZ 1432)
  let out = CZ.fillBar(html, CZ.localMs(now, zone));
  const query = p === "calendar" && ["d", "c", "t", "z"].some((k) => url.searchParams.has(k));
  if (p === "calendar" && status === 200) {
    out = out.replace(DAY_RE, () => `<!--cz-day-->${dayLine(now, zone)}<!--/cz-day-->`)
             .replace(CAL_RE, () => `<!--cz-cal-->${calendarBlock(url.searchParams, now, zone)}<!--/cz-cal-->`)
             .replace(TIME_RE, () => `<!--cz-time-->${timeBlock(url.searchParams, now, zone)}<!--/cz-time-->`);
  }
  if (query && status === 200) { const t = resultTitle(out); if (t) out = out.replace(/<title>[^<]*<\/title>/, () => `<title>${CZ.escHtml(t)}</title>`); }
  // a conversion's own address, for its Markdown form and the links to it: /calendar.md?d=…&c=… is another text than /calendar.md
  const viewQuery = query && status === 200 ? new URLSearchParams(["d", "c", "t", "z"].filter((k) => url.searchParams.get(k)).map((k) => [k, url.searchParams.get(k).slice(0, 80)])).toString() : "";
  if (viewQuery) out = out.replace(/href="\/calendar\.md"/g, () => `href="/calendar.md?${CZ.escHtml(viewQuery)}"`);
  if (p === "civilization-zero-images" && status === 200) out = sixteen(out, CZ.fields(CZ.localMs(now, zone)).D);
  const colophon = p === "how-it-is-built" && status === 200;
  if (colophon) { const v = await latestCheck(now); out = out.replace(DEPLOY_RE, () => `<!--cz-deploy-->${deployBlock(v, process.env.VERCEL_GIT_COMMIT_SHA)}<!--/cz-deploy-->`); }
  // the colophon at most an hour in the cache, so that a new day's check shows the same morning; every other page until midnight in
  // the reader's time zone, each zone's copy apart
  const left = CZ.secondsToNextLocalDay(now, zone), ttl = colophon ? Math.min(3600, left) : left, vary = CZ.varyZone("Accept");
  // the page as Markdown (/core.md, or Accept: text/markdown; vercel.json): its <main> converted, with a front matter (room/md.js)
  if (url.searchParams.get("f") === "md") {
    const pth = (p === "" ? "/" : `/${p}`) + (viewQuery ? `?${viewQuery}` : "");
    // the Core and the record name the DOI to cite them by in this form too (CZ 1433, item 5); no canonical beside the noindex (CZ 1445)
    const link = ["core", "record"].includes(p) && status === 200 ? { Link: CITE_AS } : {};
    if (p === "civilization-zero-images" && status === 200) out = sixteenMd(out);
    return MD.sendMarkdown(res, status, req.method === "HEAD" ? "" : MD.htmlToMarkdown(out, { path: pth }), pth, "https://civilizationzero.ai", { "Cache-Control": `public, max-age=0, s-maxage=${ttl}`, Vary: vary, ...link });
  }
  out = fillWeight(out);   // the line at the foot: this page's weight as it is sent (room/weight.js)
  res.statusCode = status;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Content-Security-Policy", csp);
  res.setHeader("Cache-Control", `public, max-age=0, s-maxage=${ttl}`);
  res.setHeader("Vary", vary);   // a function's Vary replaces vercel.json's (Accept), so Accept is said again
  if (query || status === 404) res.setHeader("X-Robots-Tag", "noindex");   // a conversion is a view, not a page to index
  if (status === 200) res.setHeader("Link", linkFor(p));
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.end(req.method === "HEAD" ? "" : out);
};
module.exports.calendarBlock = calendarBlock;
module.exports.timeBlock = timeBlock;
module.exports.dayLine = dayLine;
module.exports.dayFigure = dayFigure;
module.exports.sixteen = sixteen;
module.exports.sixteenOrder = sixteenOrder;
module.exports.sixteenMd = sixteenMd;
module.exports.linkFor = linkFor;
module.exports.deployBlock = deployBlock;
module.exports.OPEN = OPEN;
