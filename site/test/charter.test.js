// /charter: the review committee's charter, in draft for public comment (site/build.py, section "/charter"; site/check.py, section 10).
// The page as api/page.js serves it (HTML, Markdown, HEAD), the text served byte for byte, the routes in vercel.json, the middleware's
// key for a view, and the draft's file as published. No network, no database. Run: node site/test/charter.test.js
const fs = require("fs"), path = require("path"), crypto = require("crypto"), os = require("os");
const SITE = path.resolve(__dirname, ".."), ROOT = path.resolve(SITE, "..");
process.env.CZ_SALT = process.env.CZ_SALT || "x".repeat(40);
let pass = 0, fail = 0; const ok = (c, m) => { if (c) pass++; else { fail++; console.log("FAIL", m); } };
const lib = fs.readFileSync(path.join(SITE, "lib.py"), "utf8");
const on = /^CHARTER_PUBLISHED = True$/m.test(lib);
const version = /^CHARTER_VERSION = "([^"]+)"$/m.exec(lib)[1], pinned = /^CHARTER_PINNED_SHA = "([0-9a-f]{64})"$/m.exec(lib)[1];
const draftFile = path.join(ROOT, "charter", `CHARTER-DRAFT-${version}.md`), txtPath = `/charter-draft-${version}.txt`;
const draft = fs.readFileSync(draftFile), draftText = draft.toString("utf8");
const sha = (b) => crypto.createHash("sha256").update(b).digest("hex");
function call(h, url, opt = {}) {
  return new Promise((r) => {
    const res = { statusCode: 200, headers: {}, setHeader(k, v) { this.headers[k.toLowerCase()] = v; }, getHeader(k) { return this.headers[k.toLowerCase()]; },
      end(x) { r({ status: this.statusCode, headers: this.headers, body: x || "" }); } };
    const p = h({ url, method: opt.method || "GET", headers: { host: "civilizationzero.ai", ...(opt.headers || {}) }, socket: { remoteAddress: "127.0.0.1" }, on() {} }, res);
    if (p && p.catch) p.catch((e) => r({ status: 599, headers: {}, body: String(e.stack) }));
  });
}
// a Vercel source pattern as these routes write it: literal text, and one named group of alternatives (:page(a|b))
const sourceRe = (src) => new RegExp("^" + src.replace(/\./g, "\\.").replace(/:\w+\(([^)]*)\)/g, "($1)") + "$");

(async () => {
  // the draft as published: the pinned file (its words are held by its hash); its header names no request and no system
  ok(sha(draft) === pinned, "the draft's file is the pinned one");
  const header = draftText.split("\n\n")[2];
  ok(header.includes("Drafted by an artificial intelligence: a contribution, not consent (IR 10.2).") && !/request/i.test(header) && !/\b(Anthropic|Claude|OpenAI|ChatGPT|Gemini|DeepSeek|Grok)\b/.test(draftText),
     "the draft's header names no request and no system");
  ok(!/\b(he|him|his|himself|she|her|hers|herself)\b/i.test(draftText), "the draft: no pronoun stands for a person");
  const reg = JSON.parse(fs.readFileSync(path.join(ROOT, "charter", `COMMENTS-${version}.json`), "utf8"));
  ok(reg.sha256 === pinned && Array.isArray(reg.comments) && ["id", "received", "via", "address", "author", "on", "disposition", "reason", "disposed"].every((k) => k in reg.fields), "the register of comments: this draft's, with its fields described");
  if (!on) { console.log("the charter is switched off in this build: the page's tests do not apply"); console.log(`pass ${pass} fail ${fail}`); process.exitCode = fail ? 1 : 0; return; }

  // the text, byte for byte, beside the page
  const txt = fs.readFileSync(path.join(SITE, "public", txtPath.slice(1)));
  ok(Buffer.compare(txt, draft) === 0 && sha(txt) === pinned, `${txtPath}: the draft byte for byte`);

  // the page as api/page.js serves it
  const page = require(path.join(SITE, "api", "page.js"));
  let r = await call(page, "/api/page?p=charter", { headers: { accept: "text/html" } });
  const h = r.body, main = h.slice(h.indexOf("<main"), h.indexOf("</main>"));
  ok(r.status === 200 && r.headers["content-type"] === "text/html; charset=utf-8", `/charter: 200, HTML (${r.status})`);
  ok(/default-src 'none'/.test(r.headers["content-security-policy"] || "") && r.headers["x-content-type-options"] === "nosniff", "/charter: the site's policy and nosniff");
  ok((r.headers.link || "").startsWith('</charter.md>; rel="alternate"; type="text/markdown"') && /Accept/.test(r.headers.vary || ""), "/charter: its Markdown in the Link header; Vary names Accept");
  ok(!h.includes('<div class="cz-now" data-nosnippet><a href="https://civilizationzero.ai/calendar">CZ calendar</a></div>') && /<time class="d" datetime="\d{4}-\d\d-\d\d">Day <data value="\d+">/.test(h), "/charter: today's day filled in the head");
  ok(/<title>Review charter, draft for public comment · Civilization Zero<\/title>/.test(h) && /<h1>Charter of the Review Committee<\/h1>\n<div class="pending" id="status" role="note"><p><strong>Draft for public comment\.<\/strong> Draft 0\.2, dated /.test(main),
     "/charter: the title says draft for public comment; under the heading, the label");
  ok(main.includes(`<a href="${txtPath}">${txtPath}</a>, <span class="nw">SHA-256</span> <code class="hash">${pinned}</code>`), "/charter: the file and its SHA-256 near the top, the name of the hash never split");
  const label = (/<div class="pending" id="status" role="note"><p>([\s\S]*?)<\/p><\/div>/.exec(main) || [])[1] || "";
  ok(/dated <a class="cz-date" href="\/calendar\?d=CZ%2B1461"><time datetime="2026-11-30">CZ 1461<\/time><\/a> \(30 November 2026\)/.test(label) && /CZ 1523<\/time><\/a> \(31 January 2027\): see <a href="#comment">How to comment<\/a> below; the final charter is due by <a [^>]*><time datetime="2027-03-31">CZ 1582<\/time><\/a> \(31 March 2027\)\./.test(label),
     "/charter: the label gives each date as a CZ day with its Gregorian date, and points to How to comment");
  ok(main.includes("Every emailed comment is answered and weighed.") && !/receipt carrying its SHA-256, and published/.test(main.replace(/<!--(charter-text|charter-quote)-->[\s\S]*?<!--\/\1-->/g, "")) && !main.includes("cannot be built"),
     "/charter: the page promises of an email only that it is answered and weighed; it says nothing of the build");
  ok((main.match(/<p>What the draft already says: /g) || []).length === 7 && (main.match(/ Main limit: /g) || []).length === 25, "/charter: each question's provisions introduced as the draft's; each of the 25 options with its main limit");
  ok(h.includes(":is(li,p,section)[id]{scroll-margin-block-start:var(--e2)}") && h.includes(":is(li,p)[id]:target{background:var(--rule)}"), "/charter: a cited paragraph lands below the top edge and is marked (this page only)");
  const ids = [...main.matchAll(/<li id="((?:a\d+|sch-[a-g])-\d+)">/g)].map((m) => m[1]);
  ok(ids.length === 99 && ids.includes("a7-3") && ids.includes("sch-b-7") && !ids.includes("a2-4") && ids.includes("a2-3") && new Set(ids).size === ids.length, `/charter: 99 paragraphs, each at its own address (${ids.length})`);
  for (const id of ["brief", "comment", "dates", "open", "unchecked", "text", "received", "q1", "q7", "a17", "sch-a", "sch-g", "t-header", "t-notice", "done"]) ok(main.includes(` id="${id}"`), `/charter: #${id}`);
  const marks = [...main.matchAll(/<a href="#(q\d)">\[ORIGINATOR TO DECIDE; options in NOTES\]<\/a>/g)].map((m) => m[1]);
  ok(marks.join() === "q1,q2,q3,q4,q5" && main.includes('<a href="#open">[ORIGINATOR TO DECIDE]</a>'), `/charter: each mark a link to its question (${marks})`);
  ok((main.match(/<section id="q\d" /g) || []).length === 7 && main.includes("Seven points of the draft are still open.") && main.includes("seven of its points are still to be decided"), "/charter: seven open questions");
  ok(main.includes("No comment has been recorded yet.") === (reg.comments.length === 0), "/charter: the comments received, or the line that says there are none");
  ok(!/\b(Anthropic|Claude|OpenAI|ChatGPT|Gemini|DeepSeek|Grok)\b|observator|decided by|at the originator's request/i.test(main.replace(/<!--(charter-text|charter-quote)-->[\s\S]*?<!--\/\1-->/g, "")),
     "/charter: the page's own words name no system and say no 'decided by' or 'at the originator's request'");
  ok(/<ul class="foot" id="all-pages">.*<a href="\/charter">Review charter, in draft<\/a>/s.test(h), "/charter: the foot names it, as every page's does");

  // Markdown, HEAD, an unknown page
  r = await call(page, "/api/page?p=charter&f=md", { headers: { accept: "text/markdown" } });
  ok(r.status === 200 && /^text\/markdown/.test(r.headers["content-type"]) && r.body.includes('title: "Review charter, draft for public comment · Civilization Zero"'), "/charter.md: 200, Markdown, its front matter");
  ok(r.body.includes("**Draft for public comment.**") && r.body.includes("## Open questions") && r.body.includes("### Article 7. Nonhuman intelligences") && r.body.includes("#### A. Timeline")
     && (r.body.match(/\\\[ORIGINATOR TO DECIDE; options in NOTES\\\]/g) || []).length === 5, "/charter.md: the label, the questions, the text with its five marks (a link within the page is its text in Markdown, as room/md.js writes every such link)");
  ok((r.body.match(/^\| \[CZ \d+\]/gm) || []).length + (r.body.match(/^\| about \[CZ/gm) || []).length === 15, "/charter.md: the fifteen dates, as a table");
  r = await call(page, "/api/page?p=charter", { method: "HEAD", headers: { accept: "text/html" } });
  ok(r.status === 200 && r.body === "", "HEAD /charter: 200, no body");
  r = await call(page, "/api/page?p=charters", { headers: { accept: "text/html" } });
  ok(r.status === 404, "an unknown page name: not found");

  // the routes (vercel.json): the page through the function, its .html redirected, its Markdown, the text as UTF-8 text
  const v = JSON.parse(fs.readFileSync(path.join(SITE, "vercel.json"), "utf8"));
  const rw = (p, accept) => v.rewrites.find((x) => sourceRe(x.source).test(p) && (!x.has || (accept && x.has.every((c) => c.type === "header" && c.key === "accept" && new RegExp(c.value).test(accept)))));
  ok((rw("/charter") || {}).destination === "/api/page?p=charter", "vercel.json: /charter → /api/page?p=charter");
  ok((rw("/charter.md") || {}).destination === "/api/page?p=:page&f=md", "vercel.json: /charter.md → its Markdown");
  ok((rw("/charter", "text/markdown") || {}).destination === "/api/page?p=:page&f=md", "vercel.json: /charter with Accept: text/markdown → its Markdown");
  ok(v.redirects.some((x) => sourceRe(x.source).test("/charter.html") && x.destination === "/:page" && x.permanent), "vercel.json: /charter.html → /charter, permanently");
  ok(v.headers.some((x) => x.source === "/charter" && JSON.stringify(x.headers) === '[{"key":"Vary","value":"Accept"}]'), "vercel.json: /charter, Vary: Accept");
  const th = v.headers.find((x) => x.source === txtPath);
  ok(th && th.headers.some((x) => x.key === "Content-Type" && x.value === "text/plain; charset=utf-8") && th.headers.some((x) => x.key === "Access-Control-Allow-Origin"), `vercel.json: ${txtPath} as UTF-8 text, readable from anywhere`);
  ok(v.functions["api/page.js"].includeFiles === "public/*.html", "vercel.json: the page is bundled with api/page.js");

  // the middleware counts a view of /charter under its own address, and its Markdown as a way in
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "czch-")); fs.writeFileSync(path.join(tmp, "mw.mjs"), fs.readFileSync(path.join(SITE, "middleware.js")));
  const M = await import(path.join(tmp, "mw.mjs"));
  ok(M.pathKey("/charter") === "/charter" && M.pathKey("/charters") === "(other)", "middleware: /charter is one of the site's pages");
  const v1 = M.visitOf(new Request("https://civilizationzero.ai/charter", { headers: { "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36", accept: "text/html" } }));
  ok(v1 && v1.p_path === "/charter", `middleware: a view of /charter is counted under /charter (${JSON.stringify(v1)})`);
  ok(M.entranceKey("/charter.md") === "/charter.md", `middleware: /charter.md is a way in it names (${M.entranceKey("/charter.md")})`);

  // what names it
  const pub = (f) => fs.readFileSync(path.join(SITE, "public", f), "utf8");
  ok(pub("about.html").includes('<a href="/charter">published in draft</a>') && pub("about.html").includes('<a href="/charter">the draft, for public comment</a>'), "/about: the promise links the draft; its dates name the final charter");
  ok(/<url><loc>https:\/\/civilizationzero\.ai\/charter<\/loc><lastmod>2026-11-30<\/lastmod><\/url>/.test(pub("sitemap.xml")) && pub("sitemap.txt").split("\n").includes("https://civilizationzero.ai/charter"), "both sitemaps list /charter");
  const man = JSON.parse(pub(".well-known/civilization-zero.json"));
  ok(man.review_charter && man.review_charter.sha256 === pinned && man.review_charter.text === "https://civilizationzero.ai" + txtPath && man.review_charter.final_due === "2027-03-31", "the manifest: review_charter");
  ok(!pub("about.html").includes("scroll-margin-block-start:var(--e2)}"), "the page's own rules are on /charter only");
  const lc = fs.readFileSync(path.join(SITE, "verify", "live-check.mjs"), "utf8");
  ok(lc.includes(`const CHARTER_SHA = "${pinned}";`) && /const PAGES = \[[^\]]*"\/charter"/.test(lc) && lc.includes('"/charter.md"') && lc.includes(`"${txtPath}"`), "the daily live check asks for /charter, its Markdown and the text, under the pinned hash");
  ok(pub("llms.txt").includes("https://civilizationzero.ai/charter") && pub("machine.html").includes('<a href="/charter">/charter</a>') && pub("how-it-is-built.html").includes('<a href="/charter">Review charter, in draft</a>'), "llms.txt, /machine and the colophon name it");

  console.log(`pass ${pass} fail ${fail}`); process.exitCode = fail ? 1 : 0;
})().catch((e) => { console.error(e); process.exitCode = 1; });
