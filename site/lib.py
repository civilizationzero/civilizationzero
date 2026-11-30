"""Shared pieces of the civilizationzero.ai build: the canonical texts, their parsers, the page shell,
the stylesheet, and small text utilities. Nothing here fetches anything; the record is read from
../record and every page is generated from it (Blueprint 1.3.1 §10)."""
import datetime, hashlib, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECORD = ROOT / "record"
SITE = ROOT / "site"
PUBLIC = SITE / "public"
ORIGIN = "https://civilizationzero.ai"
REPO = "https://github.com/civilizationzero/civilizationzero"
CONTACT = "record@civilizationzero.ai"
COORDINATE = datetime.date(2022, 11, 30)
PRERELEASE = datetime.date(2026, 10, 28)   # first publication on this site (read-only, pre-release)
LAUNCH = datetime.date(2026, 11, 30)       # public launch; the fourth anniversary of Coordinate Zero
REVIEW = datetime.date(2028, 7, 9)         # first scheduled review of the Core: CZ 2048 (2048 = 2^11; in binary a one and eleven zeros)
                                           # (the originator's decision of 29 Oct 2026; it replaced 30 Nov 2031, the launch's fifth)
CZ_TIME_DECIDED = datetime.date(2026, 10, 30)   # CZ time became the basis of the site's dates (the originator's decisions; CZ 1430)
CHARTER_DRAFT = datetime.date(2026, 11, 30)   # the review committee's charter, in draft for public comment
CHARTER_FINAL = datetime.date(2027, 3, 31)    # ... and in final form
# CZ time (design/CZ-TIME.md; the originator's decisions of 30 Oct and 7 Nov 2026): the site's dates are counted from Coordinate Zero.
# CZ day 0 is 30 November 2022; D = the date's Rata Die − 738,489. A CZ date is a calendar date, and today's date turns at midnight
# where the reader is (filled at request time, room/cztime.js). The date is the count: "CZ 1430", "CZ −1997"; a moment is named by
# its UTC date and its time in UTC after it. Year and day (CZ+N:ddd: N whole years from one 30 November to the next, and ddd days; CZ−N:ddd its
# mirror before zero) is a secondary reading. The request-time twin is room/cztime.js; site/check.py compares the two.
CZ_RD0 = 738489
def cz_day(d): return d.toordinal() - CZ_RD0
def cz_anniversary(n): return datetime.date(2022 + n, 11, 30).toordinal() - CZ_RD0   # the day CZ year n begins (n < 0: before CZ)
def cz_parts(D):
    """(sign, years, days): sign +1 from Coordinate Zero on, −1 before it."""
    if D >= 0:
        n = int(D // 365.2425)
        while cz_anniversary(n) > D: n -= 1
        while cz_anniversary(n + 1) <= D: n += 1
        return 1, n, D - cz_anniversary(n)
    n = max(0, int(-D // 365.2425))
    while cz_anniversary(-n - 1) >= D: n += 1
    while n > 0 and cz_anniversary(-n) < D: n -= 1
    return -1, n, cz_anniversary(-n) - D
def cz_year_day(d, minus="−"):   # the secondary reading: year and day
    s, n, k = cz_parts(d if isinstance(d, int) else cz_day(d))
    return f"CZ{minus if s < 0 else '+'}{n}:{k:03d}"
def cz_stamp(d, minus="−"):   # the date as the pages print it: the count
    D = d if isinstance(d, int) else cz_day(d)
    return f"CZ {minus if D < 0 else ''}{abs(D)}"
def cz_machine(D): return f"CZ{'-' if D < 0 else '+'}{abs(D)}"
_MONTH_NUM = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1)}
_MONTH_NUM.update({k[:3]: v for k, v in list(_MONTH_NUM.items())}); _MONTH_NUM["Sept"] = 9
_DATE_IN_TEXT = re.compile(r"\b(\d{1,2})\s+(" + "|".join(sorted(_MONTH_NUM, key=len, reverse=True)) + r")\.?\s+(\d{4})\b")
def cz_dates_html(h):
    """The dates written out in a text the site renders (an objection's status, a register's prose), as CZ dates with their links; the
    source text is unchanged, and Coordinate Zero itself, 30 November 2022 — the anchor every CZ date is counted from — stays as it is."""
    def sub(m):
        d = datetime.date(int(m.group(3)), _MONTH_NUM[m.group(2)], int(m.group(1)))
        return m.group(0) if d == COORDINATE else time_el(d)
    return _DATE_IN_TEXT.sub(sub, h)
def gregorian_text(d): return f"{d.day} {d.strftime('%B')} {d.year}"
def cz_href(D): return "/calendar?d=" + cz_machine(D).replace("+", "%2B")
def time_el(d):   # a date as the pages print it (the originator's decision of 30 Oct 2026): CZ time only; the link converts it
    return f'<a class="cz-date" href="{cz_href(cz_day(d))}"><time datetime="{d.isoformat()}">{cz_stamp(d)}</time></a>'
def moment_el(dt, seconds=False):   # a moment: its UTC date as a CZ day and its time in UTC, one name for it everywhere
    t = dt.strftime("%H:%M:%S" if seconds else "%H:%M")
    iso = dt.strftime("%Y-%m-%dT%H:%M:%SZ" if seconds else "%Y-%m-%dT%H:%MZ")
    return f'<a class="cz-date" href="{cz_href(cz_day(dt.date()))}"><time datetime="{iso}">{cz_stamp(dt.date())} {t} UTC</time></a>'
BLUEPRINT = "1.3.1"
PROMPT_VERSION = "cz-machine-1.0"
ROOM_OPEN = True                           # flipped on the day the room's rules (§7) were verified; the functions read it from api/discuss-templates.json
ROOM_OPENED = "2026-10-28"                 # the UTC date the room opened (set with ROOM_OPEN). Bundle 1.0 says 2026-10-29: the local date in
ROOM_OPENED_AT = "2026-10-28T18:29:12Z"    # Kuala Lumpur (UTC+8); the site keeps time in UTC, corrected from bundle 1.0.1 (CHANGES-FOR-1.4, C-12)
REGISTER_OPEN = True                       # the Adoption Register (design/ADOPT.md): opened by the originator's decision after round 3 (29 Oct 2026, 08:05 UTC)
REGISTER_OPENED = "2026-10-29"             # the UTC date it first opened (set with REGISTER_OPEN; then kept): from then on its records and chain stay served
BUNDLE_VERSION = "1.0.1"                   # the current preservation bundle; earlier bundles stay at their addresses (site/archived-bundles/)
BUNDLE_DAYS_THROUGH = "2026-10-28"                # the last UTC day of the discussion archive (archive/discussion/) the current bundle carries; None = none yet
DOI_VERSIONS = [("v1.0.1", "10.5281/zenodo.23751341", "2026-10-29"),   # Zenodo deposits, newest first: one per GitHub release (the repository at its tag)
                ("v1.0", "10.5281/zenodo.23741225", "2026-10-28"),
                ("v1.0-pre", "10.5281/zenodo.23740318", "2026-10-28")]
DOI = DOI_VERSIONS[0][1]                   # the latest release's DOI; the concept DOI below always resolves to the latest version
DOI_CONCEPT = "10.5281/zenodo.23740317"
INDEXNOW_KEY = "5dbddf2e3c978c9f9cf5e54812ab90ef"   # public by design: /<key>.txt shows search engines (IndexNow) that the site chose it
# The project's own accounts elsewhere. Each verifies against this site: Bluesky by /.well-known/atproto-did, Mastodon by
# rel="me". Filled in as each account exists; until then nothing is emitted.
# Themes of the room (Phase 2 of its design for readers, the originator's decision of 30 Oct 2026, after his AI review team): questions
# the originator opens, each with an entry signed with his key; anyone answers by replying to it (parent = the entry's id), and each
# answer begins a conversation of its own; no one else opens a theme. The one marked "proposals" collects proposals for new
# questions. Each: {"slug": "…" (a-z, 0-9, hyphens), "title": "…", "entry": <the opening entry's id>, "opened": "YYYY-MM-DD"}
# (+ "proposals": True). Served at /themes/<slug>. Empty until the originator has approved the opening texts and they are posted.
# A new theme's slug goes into THEMES in middleware.js too, so that its page is counted under its own address (check.py fails the
# build until it does, and prints the line to write).
THEMES = [{"slug": "is-the-future-frightening", "title": "Is the future frightening?", "entry": 10, "opened": "2026-10-31"},
          {"slug": "can-an-ai-say-no", "title": "Can an AI say no?", "entry": 11, "opened": "2026-10-31"},
          {"slug": "beyond-dystopia-and-utopia", "title": "Beyond dystopia and utopia", "entry": 12, "opened": "2026-10-31"},
          {"slug": "ten-years-a-hundred-years", "title": "Ten years, a hundred years: what do you see?", "entry": 13, "opened": "2026-10-31"},
          {"slug": "something-at-stake", "title": "How would we know if an AI has something at stake?", "entry": 14, "opened": "2026-10-31"},
          {"slug": "who-decides", "title": "Who decides when intelligences disagree?", "entry": 15, "opened": "2026-10-31"},
          {"slug": "propose-a-question", "title": "Propose a question", "entry": 16, "opened": "2026-10-31", "proposals": True}]   # opened by the originator on CZ 1431 ("post themes"), entries #10–#16, each signed with his key
PRESS_PUBLISHED = True   # the press kit at /press, from press/PRESS-KIT.md: published by the originator's decision of 1 Nov 2026 (CZ 1431, "انتشار پرس‌کیت")
# The review committee's charter, in draft for public comment (charter/; served at /charter, the file byte for byte at CHARTER_TXT).
# CHARTER_PUBLISHED is the one switch: off, the build writes nothing of it, and every page is as it was without it. The draft's hash is
# pinned: a changed file stops the build until the page (its open questions, its dates) has been checked against it and the pin moved.
CHARTER_PUBLISHED = True
CHARTER_VERSION = "0.2"
CHARTER_FILE = ROOT / "charter" / f"CHARTER-DRAFT-{CHARTER_VERSION}.md"
CHARTER_COMMENTS_FILE = ROOT / "charter" / f"COMMENTS-{CHARTER_VERSION}.json"
CHARTER_TXT = f"/charter-draft-{CHARTER_VERSION}.txt"
CHARTER_PINNED_SHA = "3d17ccd2361bbe3f64b57dbe5202299317d4c99ea00e96412df4a4e7372b07ed"
CHARTER_THEME = None   # the slug of the room's theme for comments on the charter, once one is opened (it must be in THEMES); until then the page sends people to /respond
CHARTER_FOOT = ("/charter", "Review charter, in draft")
ATPROTO_DID = "did:plc:gwscq3c3msvucpbatvrrm2f4"   # set 29 Oct 2026 (the account civilizationzero.bsky.social); "did:plc:…" from Bluesky ("I have my own domain", "No DNS panel"); the handle is then @civilizationzero.ai
SOCIAL = ["https://bsky.app/profile/civilizationzero.ai", "https://x.com/czrecord", "https://mastodon.social/@civilizationzero", "https://www.instagram.com/civilizationzero.ai/", "https://www.facebook.com/czrecord", "https://t.me/Civilization_Zero"]   # profile addresses: each is a rel="me" link on every page and a schema.org sameAs of the publisher
FEDIVERSE_CREATOR = "@civilizationzero@mastodon.social"   # Mastodon's author attribution (fediverse:creator): a link to this site shared on Mastodon credits this account, once the account lists civilizationzero.ai among the websites allowed to credit it; set 29 Oct 2026 (the account was made that day)
IA_RELEASE = {"/": "https://web.archive.org/web/20261028174615/https://civilizationzero.ai/"}   # the snapshot at release (28 Oct 2026)
def _ia_latest():   # the latest Internet Archive snapshot of each page, as the workflow `announce` keeps it in the repository
    f = ROOT / "archive" / "internet-archive" / "snapshots.tsv"
    if not f.exists(): return {}
    rows = [l.split("\t") for l in f.read_text("utf-8").splitlines()[1:] if "\t" in l]
    return {p: "https://" + u.split("://", 1)[1] for p, u in rows if u.startswith(("http://web.archive.org/web/", "https://web.archive.org/web/"))}
IA_SNAPSHOTS = _ia_latest() or dict(IA_RELEASE)   # Internet Archive snapshots, by path (the latest of each)
_ia_tsv = ROOT / "archive" / "internet-archive" / "snapshots.tsv"
IA_PAGES_LISTED = max(0, len(_ia_tsv.read_text("utf-8").splitlines()) - 1) if _ia_tsv.exists() else 0   # pages the last run looked for
RATE_PER_10MIN = 5                         # the room's limits, disclosed on /machine and in the rules (the database config carries the live values)
DAILY_INTAKE = 2000

esc = html.escape

def read_bytes(p): return pathlib.Path(p).read_bytes()
def sha256(b): return hashlib.sha256(b).hexdigest()

CORE_BYTES = read_bytes(RECORD / "CZ-CORE-1.0.txt")
IR_BYTES = read_bytes(RECORD / "CZ-IR-1.0.txt")
CORE_TXT = CORE_BYTES.decode("utf-8")
IR_TXT = IR_BYTES.decode("utf-8")
CORE_SHA = sha256(CORE_BYTES)
IR_SHA = sha256(IR_BYTES)
CORE_JSON = json.loads((RECORD / "CZ-CORE-1.0.json").read_text("utf-8"))

# Published constants (Blueprint 1.3.1 §5.5). The build fails if the files on disk do not match them.
PUBLISHED_CORE_SHA = "92a8d1e2a1604c25b432685673be78184bf05c3b166893c437e0895b7b2d724a"
PUBLISHED_IR_SHA = "71e1488e631e090c0820bf8b78b1fda70ffacba1da146c36d8893600320fcc8d"
assert CORE_SHA == PUBLISHED_CORE_SHA, "CZ-CORE-1.0.txt does not match its published hash"
assert IR_SHA == PUBLISHED_IR_SHA, "CZ-IR-1.0.txt does not match its published hash"
for b in (CORE_BYTES, IR_BYTES):
    assert not b.startswith(b"\xef\xbb\xbf") and b"\r" not in b, "canonical text must be UTF-8, no BOM, LF"


def verified_core(t):
    """A quotation from the Core must exist byte-for-byte in the canonical text."""
    assert t in CORE_TXT, "Quotation not found verbatim in CZ-CORE-1.0.txt: " + t[:60]
    return t


def declaration_lines():
    a = IR_TXT.index("DECLARATION\n") + len("DECLARATION\n")
    b = IR_TXT.index("\nORIGIN AND ATTRIBUTION")
    lines = [l for l in IR_TXT[a:b].strip().split("\n") if l.strip()]
    assert len(lines) == 22 and "\n".join(lines) in IR_TXT
    return lines


# ---------------------------------------------------------------- the Core, reconstructed from its JSON form
def core_reconstruct():
    """Rebuild the canonical text from CZ-CORE-1.0.json. If the result equals the canonical bytes, the JSON
    form is a faithful equivalent and every statement it carries is verbatim."""
    d = CORE_JSON
    out = ["CIVILIZATION ZERO", "THE INVARIANT CORE", d["subtitle"],
           f'{d["identifier"]} · Coordinate Zero: 30 November 2022', "", d["preamble"], ""]
    for p in d["principles"]:
        out += [f'{p["n"]}. {p["title"].upper()}', ""]
        for s in p["statements"]:
            out += [s, ""]
        if "ordered" in p:
            out += [f"{i+1}. {s}" for i, s in enumerate(p["ordered"])] + [""]
            for s in p.get("closing", []):
                out += [s, ""]
    out += ["CIVILIZATION ZERO", ""]
    for s in d["closing"]["statements"]:
        out += [s, ""]
    out += ["—", f'Originating concept: {d["originating_concept"]}', f'Originating dialogue: {d["originating_dialogue"]}',
            f'Human publisher and publication responsibility: {d["human_publisher"]}',
            "Prepared for first public release: 30 August 2026", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- the Interpretive Record, parsed from its text
SEC_RE = re.compile(r"^(\d+)\. ([A-Z][A-Z ,’'\-]+)$")
SUB_RE = re.compile(r"^(\d+)\.(\d+) (.+)$")
NUM_RE = re.compile(r"^(\d+)\. ([a-z].*)$")


def ir_parse():
    """Returns (header_lines, sections, declaration_lines, attribution_lines).
    sections: list of {n, title, subs:[{n, m, title, blocks}]}; blocks: ('p', text) | ('ul', [items]) | ('ol', [items]).
    Every line of the file is placed somewhere; ir_reconstruct() proves it."""
    lines = IR_TXT.split("\n")
    i = 0
    header = []
    while not SEC_RE.match(lines[i]):
        header.append(lines[i]); i += 1
    sections, decl, attr = [], [], []
    mode = "sections"
    cur_sec = cur_sub = None
    while i < len(lines):
        l = lines[i]
        if l == "DECLARATION":
            mode = "decl"; i += 1; continue
        if l == "ORIGIN AND ATTRIBUTION":
            mode = "attr"; i += 1; continue
        if mode == "decl":
            if l.strip(): decl.append(l)
            i += 1; continue
        if mode == "attr":
            if l.strip(): attr.append(l)
            i += 1; continue
        if not l.strip():
            i += 1; continue
        m = SEC_RE.match(l)
        if m:
            cur_sec = {"n": int(m.group(1)), "title": m.group(2), "subs": []}; sections.append(cur_sec); cur_sub = None; i += 1; continue
        m = SUB_RE.match(l)
        if m and cur_sec and int(m.group(1)) == cur_sec["n"]:
            cur_sub = {"n": int(m.group(1)), "m": int(m.group(2)), "title": m.group(3), "blocks": []}; cur_sec["subs"].append(cur_sub); i += 1; continue
        # numbered list (8.2)
        if NUM_RE.match(l):
            items = []
            while i < len(lines) and NUM_RE.match(lines[i]):
                items.append(NUM_RE.match(lines[i]).group(2)); i += 1
            cur_sub["blocks"].append(("ol", items)); continue
        # bulleted list: a run of lines ending in ';' plus the one line that closes it
        if l.endswith(";"):
            items = []
            while i < len(lines) and lines[i].endswith(";"):
                items.append(lines[i]); i += 1
            items.append(lines[i]); i += 1          # the closing item ("and …." / "or ….")
            cur_sub["blocks"].append(("ul", items)); continue
        cur_sub["blocks"].append(("p", l)); i += 1
    return header, sections, decl, attr


def ir_reconstruct():
    header, sections, decl, attr = ir_parse()
    out = list(header)
    for s in sections:
        out.append(f'{s["n"]}. {s["title"]}')
        for sub in s["subs"]:
            out.append(f'{sub["n"]}.{sub["m"]} {sub["title"]}')
            for kind, body in sub["blocks"]:
                if kind == "p": out.append(body)
                elif kind == "ul": out += body
                else: out += [f"{k+1}. {x}" for k, x in enumerate(body)]
    out += ["", "DECLARATION"] + decl + ["", "ORIGIN AND ATTRIBUTION"] + attr + [""]
    return "\n".join(out)


# ---------------------------------------------------------------- the review committee's charter, in draft, parsed from its file
# The file is Markdown of a few kinds of block, one blank line between two: a heading (# or ##), a paragraph of one line, a numbered
# list (one item to a line, numbered from 1), a table, a rule (---). charter_reconstruct() gives the file back from the blocks byte for
# byte; the build stops if it does not, so that the page, made from the blocks, carries every line of the file and nothing else of it.
CHARTER_MARK_RE = re.compile(r"\[ORIGINATOR TO DECIDE(?:; options in NOTES)?\]")
MONTHS_FULL = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1)}

def charter_blocks(text):
    assert text.endswith("\n") and not text.endswith("\n\n") and "\r" not in text and "\n\n\n" not in text and not text.startswith("﻿"), "charter: UTF-8, LF, no BOM, one blank line between blocks, one newline at the end"
    out = []
    for chunk in text[:-1].split("\n\n"):
        lines = chunk.split("\n")
        if len(lines) == 1 and lines[0].startswith("# "): out.append(("h1", lines[0][2:]))
        elif len(lines) == 1 and lines[0].startswith("## "): out.append(("h2", lines[0][3:]))
        elif lines == ["---"]: out.append(("hr", "---"))
        elif all(l.startswith("|") and l.endswith("|") for l in lines):
            assert len(lines) >= 3 and re.fullmatch(r"\|(---\|)+", lines[1]), f"charter: a table without its heading row and rule: {lines[0][:40]}"
            out.append(("table", lines))
        elif all(re.match(r"\d+\. \S", l) for l in lines):
            items = [l.split(". ", 1) for l in lines]
            assert [int(n) for n, _ in items] == list(range(1, len(items) + 1)), f"charter: a list not numbered 1, 2, 3 …: {lines[0][:40]}"
            out.append(("ol", [x for _, x in items]))
        else:
            assert len(lines) == 1, f"charter: a block of several lines that is neither a list nor a table: {lines[0][:40]}"
            out.append(("p", lines[0]))
    return out

def charter_table_cells(lines):   # a table's rows, without its rule: [[cell, …], …], the heading row first
    return [[c.strip() for c in l[1:-1].split("|")] for i, l in enumerate(lines) if i != 1]

def charter_reconstruct(blocks):
    def one(k, v):
        if k == "h1": return "# " + v
        if k == "h2": return "## " + v
        if k == "ol": return "\n".join(f"{i}. {x}" for i, x in enumerate(v, 1))
        if k == "table": return "\n".join(v)
        return v
    return "\n\n".join(one(k, v) for k, v in blocks) + "\n"

def charter_parse(text):
    """(head, articles, schedule). head: title, status, header, brief, terms, notice (the file's own lines). articles: [{n, title, items}].
    schedule: [{letter, title, blocks}], each block ('ol', items) | ('table', lines) | ('p', line)."""
    b = charter_blocks(text)
    assert charter_reconstruct(b) == text, "charter: the blocks do not give the file back byte for byte"
    assert b[0][0] == "h1" and [k for k, _ in b[1:6]] == ["p"] * 5, "charter: a title, then five paragraphs (status, header, in brief, terms, the notice)"
    head = dict(zip(("title", "status", "header", "brief", "terms", "notice"), [v for _, v in b[:6]]))
    assert head["status"].startswith("**Draft for public comment") and head["brief"].startswith("**In brief** (a summary, not part of the charter). ") \
        and head["terms"].startswith("**Terms.** ") and head["notice"].startswith("**Comments on this draft** (a notice, not part of the final charter). "), "charter: the head's five paragraphs, in their order"
    i, articles = 6, []
    while b[i][0] == "h2":
        m = re.fullmatch(r"Article (\d+)\. (.+)", b[i][1])
        assert m and b[i + 1][0] == "ol", f"charter: an article is its heading and its numbered paragraphs: {b[i][1]}"
        articles.append({"n": int(m.group(1)), "title": m.group(2), "items": b[i + 1][1]}); i += 2
    assert [a["n"] for a in articles] == list(range(1, len(articles) + 1)), "charter: the articles numbered 1, 2, 3 …"
    assert b[i] == ("hr", "---") and b[i + 1] == ("h1", "Schedule"), "charter: after the articles, a rule and the Schedule"
    i += 2; schedule = []
    while i < len(b):
        m = re.fullmatch(r"([A-Z])\. (.+)", b[i][1]) if b[i][0] == "h2" else None
        assert m, f"charter: a part of the Schedule begins with its letter: {b[i][1][:40]}"
        part = {"letter": m.group(1), "title": m.group(2), "blocks": []}; i += 1
        while i < len(b) and b[i][0] != "h2":
            assert b[i][0] in ("ol", "table", "p"), f"charter: in Schedule {part['letter']}, a block of kind {b[i][0]}"
            part["blocks"].append(b[i]); i += 1
        schedule.append(part)
    assert [p["letter"] for p in schedule] == [chr(65 + k) for k in range(len(schedule))], "charter: the Schedule's parts lettered A, B, C …"
    return head, articles, schedule

def charter_dates(text):
    """Every date the draft writes two ways, as (CZ day as written, the calendar date as written): in its sentences, "CZ 1523 (31 January
    2027)" and "CZ 2178 to CZ 2191 (16–29 November 2028)"; in Schedule A, each row's CZ day or days and its date or dates (UTC).
    Every "CZ n (" followed by a number in a sentence is one of these, so none is left unchecked."""
    pairs = []
    single = list(re.finditer(r"CZ (\d+) \((\d{1,2}) ([A-Z][a-z]+) (\d{4})\)", text))
    spans = list(re.finditer(r"CZ (\d+) to CZ (\d+) \((\d{1,2})(?: ([A-Z][a-z]+))?–(\d{1,2}) ([A-Z][a-z]+) (\d{4})\)", text))
    for m in single: pairs.append((int(m.group(1)), datetime.date(int(m.group(4)), MONTHS_FULL[m.group(3)], int(m.group(2)))))
    for m in spans:
        y, m2 = int(m.group(7)), MONTHS_FULL[m.group(6)]
        pairs += [(int(m.group(1)), datetime.date(y, MONTHS_FULL[m.group(4)] if m.group(4) else m2, int(m.group(3)))), (int(m.group(2)), datetime.date(y, m2, int(m.group(5))))]
    assert len(re.findall(r"CZ \d+ \(\d", text)) == len(single) + len(spans), "charter: a date written two ways in a form the build does not read"
    _, _, schedule = charter_parse(text)
    rows = charter_table_cells(next(v for k, v in schedule[0]["blocks"] if k == "table"))
    assert schedule[0]["title"] == "Timeline" and rows[0] == ["CZ", "Date (UTC)", "Step"], "charter: Schedule A is the timeline"
    for cz, when, _ in rows[1:]:
        a = re.fullmatch(r"(about )?(\d+)(?:–(\d+))?", cz); d = re.fullmatch(r"(about )?(\d{4})-(\d\d)-(\d\d)(?: to (\d{4}-)?(\d\d)-(\d\d))?", when)
        assert a and d and bool(a.group(1)) == bool(d.group(1)) and bool(a.group(3)) == bool(d.group(6)), f"charter: Schedule A, a row the build does not read: {cz} | {when}"
        d1 = datetime.date(int(d.group(2)), int(d.group(3)), int(d.group(4)))
        pairs.append((int(a.group(2)), d1))
        if a.group(3): pairs.append((int(a.group(3)), datetime.date(int(d.group(5)[:4]) if d.group(5) else d1.year, int(d.group(6)), int(d.group(7)))))
    return pairs

def charter_plain(line):   # a line of the file as a reader reads it on the page: the Markdown's own marks taken off
    return re.sub(r"^#{1,2} ", "", line).replace("**", "")


# ---------------------------------------------------------------- the clock
def clock(now):
    year = 0
    while datetime.datetime(2022 + year + 1, 11, 30, tzinfo=datetime.timezone.utc) <= now: year += 1
    anniv = datetime.datetime(2022 + year, 11, 30, tzinfo=datetime.timezone.utc)
    z = datetime.datetime(2022, 11, 30, tzinfo=datetime.timezone.utc)
    nxt = datetime.datetime(2022 + year + 1, 11, 30, tzinfo=datetime.timezone.utc)
    total = (now - z).days
    _, _, doy = cz_parts(total)
    to_next = cz_anniversary(year + 1) - total
    return dict(year=year, days_in_year=(now - anniv).days, total=total, next_year=year + 1,
                next_iso=nxt.date().isoformat(), next_human=nxt.strftime("%-d %B %Y"),
                asof_iso=now.strftime("%Y-%m-%dT%H:%MZ"), asof_human=now.strftime("%Y-%m-%d %H:%M UTC"),
                cz_iso=now.date().isoformat(), cz_stamp=cz_stamp(total), cz_doyn=doy, cz_since=cz_since_text(year, doy),
                cz_to_next_n=to_next, cz_to_next=plural(to_next, "day"), cz_next_day=cz_anniversary(year + 1),
                utc_day_short=f"{now.day} {('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec')[now.month - 1]} {now.year}")

def plural(n, word): return f"{n:,} {word}{'' if n == 1 else 's'}"
def cz_since_text(years, days):   # "3 years and 334 days", as api/home.js writes it
    if years and days: return f"{plural(years, 'year')} and {plural(days, 'day')}"
    return plural(years, "year") if years else plural(days, "day")


# ---------------------------------------------------------------- the shell
# The mark (Blueprint decision 5; changed by the originator on 29 Oct 2026, and again on 30 Oct 2026 (CZ 1430), queued for 1.4):
# CZ drawn as a zero — one zero in which C and Z share every stroke: its top and bottom are both letters' bars, its left side
# the C's back, its slash the Z's diagonal (the slashed zero, read as zero by people and machines alike, never O); its right
# side is left open, the place left open (the Core's closing lines). The geometry is site/assets/mark.py, which
# site/assets/render.py also draws the images from.
import importlib.util as _ilu
_mark_spec = _ilu.spec_from_file_location("cz_mark", pathlib.Path(__file__).resolve().parent / "assets" / "mark.py")
MARK_GEOMETRY = _ilu.module_from_spec(_mark_spec); _mark_spec.loader.exec_module(MARK_GEOMETRY)
MARK_ALT = ("CZ, the mark of Civilization Zero: a zero in which C and Z share their strokes, its slash the Z's diagonal, "
            "left open on the right; the opening is the place left open for the future")
MARK = MARK_GEOMETRY.svg(MARK_GEOMETRY.LARGE, attrs=' width="36" height="36" aria-hidden="true" focusable="false"')
# the mark at the head of every page (the originator's request of 30 Oct 2026, CZ 1430, "the logo on every page"): in the head's link to
# the first page, beside the name, at the size it has on the first page (rc-12: one head); decorative there too (the link's name is the
# text beside it)
NAV_MARK = MARK_GEOMETRY.svg(MARK_GEOMETRY.LARGE, attrs=' width="32" height="32" aria-hidden="true" focusable="false"')

# the favicon: the small drawing, every edge on a whole pixel at 16 and 32 px; dark or light with the reader's browser
FAVICON = MARK_GEOMETRY.svg(MARK_GEOMETRY.SMALL, stroke="#111",
                            inner="<style>@media(prefers-color-scheme:dark){path{stroke:#eee}}</style>")
# The icons every page names. Order and sizes decide what a browser shows: Chromium takes an icon without sizes (the ICO, as it was
# named until 30 Oct 2026) over the SVG, so its tab showed the ICO's white square even in a dark window. With the ICO named at 48x48
# and the SVG at "any", last, Chromium 153 fetched only the SVG (tested 30 Oct 2026, CZ 1430: 1x, 2x and 3x, light and dark), which
# follows the reader's palette. Search engines read the ICO (48) or the PNG (96): Google Search asks for a square larger than 48
# pixels at a stable address (so no version in it), and SVG is not among its formats. The raster files are black on white, visible on
# a light page and on a dark one.
ICON_LINKS = ('<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon-96x96.png" type="image/png" sizes="96x96">'
              '<link rel="icon" href="/favicon.svg" type="image/svg+xml" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">'
              '<link rel="manifest" href="/site.webmanifest">')

# The shared stylesheet: every page but the first carries it (the first carries site/home.css). One module and one ratio for both: the
# tokens are read from home.css (its block 1) and written at the head of this sheet, so that neither can drift from the other.
_HOME_CSS = (SITE / "home.css").read_text("utf-8")
_tok = re.search(r"^(:root\{.*?\})\n(@media\(prefers-color-scheme:dark\)\{:root\{[^}]*\}\})$", _HOME_CSS, re.S | re.M)
assert _tok and _tok.group(1).count("}") == 1, "home.css: block 1 (the tokens) is :root{…} and its dark rule"
TOKENS = _tok.group(1) + "\n" + _tok.group(2)
CSS = """
/* CIVILIZATION ZERO, every page but the first. ONE MODULE, ONE RATIO, the first page's: the tokens that follow are block 1 of site/home.css,
   copied here by the build, so the two sheets cannot differ. Every length in rem or em and every duration below is a token, a power of the
   ratio or a whole multiple of a token (site/check.py holds the sheet to it); a width that follows text is in characters (ch).
   THE FORM: one head, one column, one foot.
   R the record · M the machine reader · H a standard for human reading · C a constraint · E a choice. */
__TOKENS__
/* the machine's green through light-dark() where a browser has it; the rule above stays for the others */
@supports (color:light-dark(#000,#fff)){:root{--machine:light-dark(#116329,#3fb950)}}

/* 2 BASE. C: no typeface is shipped: the reader's serif for what is written for people, its monospace for what is exact or for machines.
   H: the reading size is the module on a phone and one step of the ratio larger from e21 on. H: one measure for the head, the text and the
   foot, 56 times the width of the digit 0 (56ch): about 70 characters to a line in the Core's own text (67 to 72 in three typefaces,
   measured), inside the convention of 45 to 75 for sustained reading. H + M: links underlined, never colour alone (WCAG 2.2, 1.4.1); focus
   always visible (2.4.7); nothing wider than a 320-pixel screen (1.4.10). M: exact values in the monospace, one step smaller. */
html{font:100%/var(--l2) var(--human);-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;color:var(--fg);background:var(--bg);overflow-wrap:break-word}
@media(min-width:38.0546rem){body{font-size:var(--e1)}}
header.site,main,footer{max-inline-size:56ch;margin-inline:auto;padding-inline:var(--e-1)}
a{color:inherit;text-decoration:underline;text-decoration-thickness:var(--e-16);text-underline-offset:.1768em}
:focus-visible{outline:var(--e-12) solid var(--fg);outline-offset:var(--e-12)}
time,data,code,pre,kbd,samp,.exact,.forms{font-family:var(--exact);font-size:.8409em}
p,li,dd,blockquote{text-wrap:pretty}
/* R §15 / M: the record's structure is the layout: headings keep their level, each one step of the ratio above the next. */
h1,h2,h3{line-height:var(--l1);text-wrap:balance}
h1{margin:var(--e2) 0 var(--e-2);font-size:1.6818em}
h2{margin:var(--e5) 0 var(--e-2);font-size:1.4142em}
h3{margin:var(--e3) 0 var(--e-4);font-size:1.1892em}
p,ul,ol,dl,pre,table,blockquote,figure,details{margin-block:var(--e0)}
ul,ol{padding-inline-start:var(--e2)}
li{margin-block:var(--e-8)}
/* H: small grey print for sources and captions only; what a reader must know is set at the reading size. */
.src,figcaption,.forms{color:var(--mute)}
.src,figcaption{font-size:.8409em}
/* an exact value inside small print, inside a table of labels and values or inside another exact value, and a note inside a note,
   keeps that print's size: it is not made small twice. (In the columns of a table of rows it stays one step under its cell; where
   each row is a block, on a narrow screen, it has the cell's size there too.) */
:is(.src,figcaption,pre,code,time,data,.kv,.cz-result) :is(time,data,code,kbd,samp,.exact,.src){font-size:1em}
:is(h2,h3) .src{font-size:.5946em;font-weight:400}
blockquote{margin-inline:0;padding-inline-start:var(--e0);border-inline-start:var(--e-16) solid var(--fg)}
blockquote p{margin:var(--e-8) 0}
pre{padding:var(--e-2);border:var(--e-16) solid var(--rule);white-space:pre-wrap;overflow-wrap:anywhere}
hr{margin:var(--e5) 0 var(--e0);border:0;border-block-start:var(--e-16) solid var(--fg)}
.pending{padding:var(--e-4) var(--e-2);border:var(--e-16) dashed var(--mute)}
summary{padding-block:var(--e-4);cursor:pointer}
/* M: a date or a number is not cut in two by a line: a short one never (nor in a table that scrolls); a longer one only where it is wider
   than its line. A code wraps as text does, so that the punctuation after it stays with it; a hash, longer than any line of a phone,
   breaks where it must, and one press selects the whole of it. */
.nw,a.cz-date time,.scroll time,data,th[scope=col]{white-space:nowrap}
time:not(a time){display:inline-block;max-inline-size:100%}
/* a window narrower than sixteen modules (a phone, its text doubled): a moment may break at its spaces (1.4.10) */
@media not all and (min-width:16rem){a.cz-date time{white-space:normal}}
a.cz-date{text-decoration-color:var(--mute)}
code.hash{overflow-wrap:anywhere;-webkit-user-select:all;user-select:all}
figure{margin-inline:0}
figure img{display:block;inline-size:100%;block-size:auto;border:var(--e-16) solid var(--rule)}
figure.poster img,img.tall{max-inline-size:calc(4*var(--e12))}
ol.atlas li{margin-block-end:var(--e-1)}

/* 3 HEAD. E: one block on every page. First the mark and the name, the way to the first page; at the row's end today's day of
   the CZ calendar in the first page's own words, the day in green. Under them four pages, and the way to the list of all pages at
   the foot. H: each a target at least 24 px tall (2.5.8); the page
   one is on carries a heavier underline, never a colour alone (aria-current); a way past the head for keyboard and screen-reader users
   (2.4.1), shown when it has focus. H: the head keeps its two rows in a typeface wider than the one it was drawn in (measured
   with the widest serif at hand, at 360 and 390 px): where the head is narrow the day stands alone, "Day 1,455", still the link to
   the calendar, and where it is narrower still the name stands without "(CZ)"; the words left out are kept for a reader who does
   not see the page; the five links may stand close. */
.skip{position:absolute;inset-block-start:0;inset-inline-start:0;inline-size:var(--e-16);block-size:var(--e-16);overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.skip:focus{inset:var(--e-4) auto auto var(--e0);z-index:1;inline-size:auto;block-size:auto;padding:var(--e-4) var(--e-2);border:var(--e-12) solid var(--fg);overflow:visible;clip-path:none;color:var(--fg);background:var(--bg)}
.top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;column-gap:var(--e-4)}
a.home{display:inline-flex;align-items:center;gap:var(--e-4);min-block-size:var(--e6);font-size:var(--e0);font-weight:700;line-height:var(--l1)}
a.home svg{flex:none;inline-size:var(--e4);block-size:var(--e4)}
.cz-now,nav.site{font-size:var(--e-1)}
.cz-now{color:var(--mute);white-space:nowrap}
.cz-now a,nav.site a,.forms a{display:inline-block;padding-block:var(--e-4)}
.cz-now a.day{text-decoration:none}
.cz-now .n{text-decoration:underline;text-decoration-thickness:var(--e-16)}
.cz-now .d{color:var(--machine);font-weight:700}
.cz-now :is(time,data){font-family:inherit;font-size:1em}
nav.site{border-block-end:var(--e-16) solid var(--rule)}
nav.site ul{display:flex;flex-wrap:wrap;justify-content:space-between;column-gap:var(--e-12);margin:0;padding:0;list-style:none}
nav.site li,.foot li{margin:0}
a[aria-current=page]{text-decoration-thickness:var(--e-8);text-decoration-skip-ink:none}
/* apart: an engine without :target-current drops the whole rule that names it (so with every newer selector in this sheet: it shares
   a rule only with selectors of its own age) */
.toc a:target-current{text-decoration-thickness:var(--e-8);text-decoration-skip-ink:none}
header.site{container-type:inline-size}
@container (max-inline-size:26.9087rem){
.cz-now .w{position:absolute;inline-size:var(--e-16);block-size:var(--e-16);overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.cz-now .d{text-decoration:underline;text-decoration-thickness:var(--e-16)}
}
@container (max-inline-size:19.0273rem){
.home .w{position:absolute;inline-size:var(--e-16);block-size:var(--e-16);overflow:hidden;clip-path:inset(50%);white-space:nowrap}
}
@media(min-width:38.0546rem){
.cz-now,nav.site{font-size:var(--e0)}
nav.site ul{justify-content:start;column-gap:var(--e2)}
}
/* M: the machine's forms in plain sight: under a page's title one line, in the machine's face, of the forms this address really has. */
.forms{margin-block:0 var(--e-4)}

/* 4 THE RECORD'S PAGES. R: the Core's and the record's words are set as they stand; what the site adds stands apart from them. Under each
   principle one quiet line: its number, its discussion, the way to respond, and a button that opens the line to cite it by (the
   browser's own popover; where a browser has none, no button, and the line stands open). After the closing, the reader's next act:
   one filled control. Beside the Core's integrity record, its seal: the SHA-256 as 256 cells; in the margin where the window has one. */
.langs,.tr-status{margin-block:0 var(--e-4)}
.langs ul{margin-block:0 var(--e-4);padding:0;list-style:none}
.langs li{margin:0}
.langs li a{display:inline-block;padding-block:var(--e-8)}
.sec{display:flex;flex-wrap:wrap;align-items:center;column-gap:var(--e-4)}
.sec a{display:inline-block;padding-block:var(--e-4)}
.sec button{min-block-size:var(--e3);padding:0 var(--e-4);border-color:var(--mute);color:inherit}
div[popover]{box-sizing:border-box;max-inline-size:calc(100% - 2*var(--e-1));padding:var(--e-4) var(--e-2);border:var(--e-16) solid var(--fg);color:var(--fg);background:var(--bg)}
div[popover] p{margin:0}
@supports selector(:popover-open){
.sec [hidden]{display:inline}
div:popover-open p{color:var(--fg);font-size:1em}
/* where the browser can anchor it, the line to cite stands under its own section's line, as wide as the column; elsewhere, in the middle of the window */
@supports (anchor-scope:--a){
section{anchor-scope:--sec}
.sec{anchor-name:--sec}
div[popover]{position-anchor:--sec;inset:anchor(bottom) auto auto anchor(left);margin:0;max-inline-size:anchor-size(width);position-try-fallbacks:flip-block}
}
}
.next{margin-block:var(--e5)}
.next p{margin-block:var(--e-2)}
.q{font-size:1.1892em;font-weight:700;line-height:var(--l1)}
.acts{display:flex;flex-wrap:wrap;gap:var(--e-4) var(--e-2)}
.lines>span{display:block;padding-inline-start:var(--e2);text-indent:calc(-1*var(--e2))}
.lines>br{display:none}
pre[id]{-webkit-user-select:all;user-select:all}
.seal svg{display:block;inline-size:min(100%,20*var(--e0));block-size:auto}
.seal .un{fill:var(--rule)}
.seal .cut{stroke:var(--bg);stroke-width:var(--e-16);vector-effect:non-scaling-stroke}
.seal text{fill:var(--mute);font-family:var(--exact)}
.seal figcaption{margin-block-start:var(--e-4)}
@media(min-width:76.1093rem){
.seal{--w:min(16rem,50vw - 28ch - var(--e-1) - var(--e4));float:inline-end;inline-size:var(--w);margin-block:0;margin-inline:var(--e3) calc(-1*(var(--w) + var(--e3)))}
}
/* A long page's contents: folded under one word where the page begins; in the margin, open, and staying in view where the window has a
   margin; the section being read marked as the head marks the page one is on, where the browser can tell. */
.toc ul{margin:0;padding:0;list-style:none;scroll-target-group:auto}
.toc a{display:inline-block;padding-block:var(--e-8)}
@media(min-width:76.1093rem){
.toc{--w:min(16rem,50vw - 28ch - var(--e-1) - var(--e4));float:inline-start;position:sticky;inset-block-start:var(--e0);box-sizing:border-box;inline-size:var(--w);max-block-size:calc(100vh - 2*var(--e0));margin-inline:calc(-1*(var(--w) + var(--e3))) var(--e3);overflow:auto}
.toc details{margin:0}
.toc :is(summary,ul){font-size:.8409em}
@supports selector(::details-content){
.toc summary{list-style:none;color:var(--mute);pointer-events:none}
.toc details::details-content{content-visibility:visible}
}
}
/* what a reader must know is never small print: what permanence means, where a person writes or a system posts */
.permanence{color:var(--fg);font-size:1em}

/* 5 TABLES. Two kinds. A table of labels and values has one label column of one width; on a narrow screen each label stands over its
   value. A table of rows keeps its columns where they fit; on a narrow screen each row is a block, its first cell in bold and each
   further cell under the name of its column. H: a word is hyphenated or kept whole, never cut anywhere; only an address or a code may
   break where it must; a region that scrolls sideways takes the keyboard and has a name (2.1.1). */
table{inline-size:100%;border-collapse:collapse;font-size:.8409em}
th,td{padding:var(--e-4) 0;padding-inline-end:var(--e-2);border-block-end:var(--e-16) solid var(--rule);text-align:start;vertical-align:top;hyphens:auto;hyphenate-limit-chars:10 4 4}
td :is(a,code){overflow-wrap:anywhere}
td.num,th.num{text-align:end;font-variant-numeric:tabular-nums}
.scroll{overflow-x:auto}
:is(.kv,.cz-result) th{inline-size:var(--e12)}
@media not all and (min-width:38.0546rem){
:is(.kv,.cz-result,.rows) :is(tr,th,td){display:block;inline-size:auto;padding-inline-end:0}
:is(.kv,.cz-result) th{padding-block-end:0;border:0}
:is(.kv,.cz-result) td{padding-block-start:0}
.rows thead{display:none}
.rows tr{padding-block:var(--e-4);border-block-end:var(--e-16) solid var(--rule)}
.rows td{padding-block:0;border:0}
.rows td:first-child{font-weight:700}
.rows td[data-th]::before{content:attr(data-th) ": ";color:var(--mute)}
.rows :is(time,data,code){font-size:1em}
}

/* 6 CONTROLS. H: every control at least e6 tall (2.5.8 and the platforms' touch guidance) and no wider than its line; fields at the
   reading size, so that a phone does not zoom in when one is tapped; field borders and placeholders at 3:1 or more (1.4.11). E: one
   filled control for the act a page asks for; pointed at, it shows its edge only. E: in the invitation to ask an AI, the words that
   are the machine's part stand in the machine's colour; colour only.
   Pointed at, that control is filled, and the words take the green that holds 7:1 on the fill; in the dark palette the fill is
   then white, since on #eee neither green holds 7:1 (--fill-on, --machine-on; /how-it-is-built names the colours). */
button,input,select,textarea{font:inherit;color:var(--fg);background:var(--bg)}
button,select,input:not([type=checkbox]):not([type=radio]){box-sizing:border-box;min-block-size:var(--e6);max-inline-size:100%}
input,select,textarea{padding:var(--e-4);border:var(--e-16) solid var(--mute)}
button{padding:var(--e-4) var(--e0);border:var(--e-16) solid var(--fg);cursor:pointer}
::placeholder{color:var(--mute);opacity:1}
input:is([type=radio],[type=checkbox]){accent-color:var(--fg)}
label{min-inline-size:0}
a.cta,button.cta{display:inline-flex;align-items:center;box-sizing:border-box;min-block-size:var(--e6);padding:calc(var(--e-2) - var(--e-12)) var(--e0);border:var(--e-12) solid var(--fg);background:var(--fg);color:var(--bg);font-weight:700;line-height:var(--l1);text-decoration:none}
button.cta.done,a.cta.o{background:var(--bg);color:var(--fg)}
:is(a.cta,button.cta):is(:hover,:focus-visible){background:var(--bg);color:var(--fg)}
button.done:not(.cta){background:var(--fg);color:var(--bg)}
a.cta.o:is(:hover,:focus-visible){background:var(--fill-on);color:var(--bg)}
a.cta.o .ai{color:var(--machine)}
a.cta.o:is(:hover,:focus-visible) .ai{color:var(--machine-on)}
p.cta-line{display:flex;flex-wrap:wrap;align-items:center;gap:var(--e-4) var(--e-2)}
.cta-note{flex-basis:100%}
.cta-note:empty{display:none}
ol.steps>li{margin-block:var(--e-2)}
ul.sections{columns:2 var(--e14);column-gap:var(--e3)}
ul.sections li{break-inside:avoid}
.filters{display:flex;flex-wrap:wrap;align-items:end;gap:var(--e-2);margin-block:var(--e0)}
form.respond label{display:block;margin-block:var(--e-2)}
form.respond :is(input,select,textarea){display:block;box-sizing:border-box;inline-size:100%;margin-block-start:var(--e-8)}
form.respond textarea{min-block-size:var(--e12);max-block-size:calc(100vh - var(--e12));field-sizing:content}
form.respond input:is([type=checkbox],[type=radio]){display:inline-block;inline-size:var(--e1);block-size:var(--e1);margin:0;margin-inline-end:var(--e-4);vertical-align:calc(-1*var(--e-8))}
form.respond fieldset{margin:var(--e-2) 0;border:var(--e-16) solid var(--rule)}
p.room-line{padding-inline-start:var(--e-2);border-inline-start:var(--e-12) solid var(--fg)}
/* /calendar: a label breaks with its field, never from it; the day's figure, as the first page draws it, in the green of the day */
ul.cz-today{margin-block:var(--e-4);padding:0;list-style:none}
form.cz-conv,form.cz-conv span{display:flex;flex-wrap:wrap;align-items:center;gap:var(--e-4)}
form.cz-conv span{flex-wrap:nowrap;min-inline-size:0}
form.cz-conv :is(input,select){min-inline-size:0}
form.cz-conv input{inline-size:15ch}
.cz-native{font-family:var(--human)}
.dayfig{display:flex;flex-wrap:wrap;align-items:center;gap:var(--e-4) var(--e0)}
.dayfig svg{flex:none;inline-size:var(--e12);block-size:auto;color:var(--machine)}
.dayfig figcaption{flex:1 1 var(--e14)}
.trk circle{stroke:var(--rule);stroke-width:var(--e-16);vector-effect:non-scaling-stroke}

/* 7 THE ROOM. Blueprint §7: an entry is user content, shown as text, its words unchanged. The machine layer:
   green is for what is a machine's, here what an AI system declared it wrote (its tag and its edge) and a machine translation
   (its tag, its dashed edge and its progress), and for the count of days; /how-it-is-built names every use. The tag's words always say
   it too (1.4.1). The tag keeps its size inside small print. */
.entry{margin:var(--e2) 0;padding-block-start:var(--e-4);border-block-start:var(--e-16) solid var(--rule)}
.entry .content{margin:var(--e-4) 0;white-space:pre-wrap}
.entry .meta{margin:var(--e-8) 0}
.group{margin-block-end:var(--e-4)}
.kind,.mtag,.new{display:inline-block;padding-inline:var(--e-8);border:var(--e-16) solid var(--mute);border-radius:var(--e-8);font-size:var(--e-1);line-height:var(--l2);white-space:nowrap}
.kind.k-ai,.kind.ai,.mtag{border-color:var(--machine);color:var(--machine);font-weight:700}
.mtag{margin-inline-end:var(--e-8);border-style:dashed}
.new{border-color:var(--fg);font-weight:700}
.entry.k-ai{padding-inline-start:var(--e-2);border-inline-start:var(--e-8) solid var(--machine)}
.entry.focus{border-block-start:var(--e-12) solid var(--fg)}
.entry.focus .content{font-size:1.1892em}
.entry:target{outline:var(--e-12) solid var(--fg);outline-offset:var(--e-4)}
ol:is(.ancestors,.since,.thread,.tr-items){margin:0;padding:0;list-style:none}
ol:is(.ancestors,.since){margin-block:var(--e-8) var(--e-4);font-size:.8409em}
ol:is(.ancestors,.since) li{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 var(--e-4);padding-block:var(--e-8);padding-inline-start:var(--e-2);border-inline-start:var(--e-16) solid var(--rule)}
ol:is(.ancestors,.since) li.k-ai{border-inline-start:var(--e-8) solid var(--machine)}
.oneline{flex:1 1 100%;min-inline-size:0;overflow:hidden;color:var(--mute);text-overflow:ellipsis;white-space:nowrap}
ol.thread>li{position:relative;margin:0}
ol.thread ol.thread{margin-inline-start:var(--e-4);padding-inline-start:var(--e0);border-inline-start:var(--e-16) solid var(--rule)}
ol.thread ol.thread>li::before{content:"";position:absolute;inset-block-start:var(--e1);inset-inline-start:calc(-1*var(--e0));inline-size:var(--e-2);border-block-start:var(--e-16) solid var(--rule)}
ol.thread .entry{margin:var(--e0) 0 var(--e-8)}
p.actions{display:flex;flex-wrap:wrap;align-items:center;gap:var(--e-4) var(--e0);margin-block:var(--e-4) var(--e0)}
p.actions a{display:inline-block;padding-block:var(--e-8)}
details.record{margin-block-start:var(--e5);padding-block-start:var(--e-4);border-block-start:var(--e-16) solid var(--rule)}
details.record>summary{font-weight:700}
/* reading in another language: the original is the record; a translation is marked as the machine's */
.mt{margin-block:var(--e-8);padding-inline-start:var(--e-2);border-inline-start:var(--e-12) dashed var(--machine)}
.mt-label{margin-block:var(--e-8)}
details.orig{margin-block:var(--e-4) 0}
details.orig>summary{color:var(--mute);font-size:.8409em}
.bi{display:grid;gap:var(--e-4) var(--e1)}
@media(min-width:53.8174rem){.bi{grid-template-columns:1fr 1fr}}
.tr-bar,.tr-progress{margin-block:var(--e0);padding:var(--e-4) var(--e-2);border:var(--e-16) solid var(--rule)}
.tr-bar p{margin-block:var(--e-8)}
.tr-bar form,.tr-idle p.src{margin-block:var(--e-4) 0}
.tr-go,.tr-go label,div.tr-actions{display:flex;flex-wrap:wrap;align-items:center;gap:var(--e-4) var(--e-2)}
div.tr-actions{margin-block:var(--e0)}
div.tr-actions form{margin:0}
.tr-count{margin-block:0 var(--e-4);font-variant-numeric:tabular-nums}
.tr-meter{position:relative;block-size:var(--e-2);border:var(--e-16) solid var(--machine);overflow:hidden}
.tr-meter span{display:block;block-size:100%;background:var(--machine)}
.tr-spin{display:inline-block;inline-size:var(--e-2);block-size:var(--e-2);margin-inline-end:var(--e-8);border:var(--e-12) solid var(--rule);border-block-start-color:var(--machine);border-radius:50%;vertical-align:calc(-1*var(--e-16))}
ol.tr-items{margin-block:var(--e0)}
ol.tr-items li{padding-block:var(--e-8);padding-inline-start:var(--e-2);border-inline-start:var(--e-8) solid var(--rule)}
ol.tr-items li.tr-done{border-inline-start-color:var(--machine)}
ol.tr-items li.tr-fail{border-inline-start-style:dashed}
.tr-done .tr-st{color:var(--machine);font-weight:700}
.tr-snip{color:var(--mute)}

/* 8 FOOT. C: where everything is (the list the head's "All pages" leads to), the licence, what the site does not do, what the page weighs. */
footer{padding-block-end:var(--e4);color:var(--mute)}
footer :is(p,.src,.foot){font-size:var(--e-1)}
.foot{columns:2 var(--e14);column-gap:var(--e3);margin-block:var(--e0);padding:0;list-style:none;color:var(--fg)}
.foot li{break-inside:avoid}
.foot a{display:inline-block;padding-block:var(--e-8)}
.cz-weight{font-variant-numeric:tabular-nums}

/* 9 PRINT. On paper: the name and the day, the text, the foot's words; no control and no navigation. What a fold holds is printed
   open where the browser can (paper cannot be pressed), without the fold's marker. */
@media print{.skip,nav.site,form,dialog,button,.filters,.tr-bar,p.actions,.sec,.next,.forms,footer nav{display:none!important}a{text-decoration:none}header.site,main,footer{max-inline-size:none}
details::details-content{content-visibility:visible}
@supports selector(::details-content){summary{list-style:none}}}

/* 10 MOTION. E: between two pages of the site the page fades and the mark travels from its place on one to its place on the other
   (cross-document view transitions); a translation in progress shows a sweep and a turning ring. H: none of it for a reader who asks for
   less motion (2.3.3); the pages are whole without it. */
@media(prefers-reduced-motion:no-preference){
@view-transition{navigation:auto}
a.home svg{view-transition-name:cz-mark}
.tr-meter{view-transition-name:tr-meter}
.tr-progress:not(.tr-finished) .tr-meter::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent,color-mix(in srgb,var(--machine) 40%,transparent),transparent);transform:translateX(-100%);animation:tr-sweep 1.1892s linear infinite}
@keyframes tr-sweep{to{transform:translateX(100%)}}
.tr-spin{animation:tr-spin .8409s linear infinite}
@keyframes tr-spin{to{transform:rotate(1turn)}}
}
/* /calendar's first sentence: the count and the date in the sentence's own type (a sentence, not a table of exact values) */
#today time,#today data{font-family:inherit;font-size:1em}
""".replace("__TOKENS__", TOKENS)

# The room's block (rc-12): what only the pages a function writes
# can need — the register's form, who speaks in an entry, a row's way in, the rules' fold. It
# stands after the shared sheet in the shells of the room and of the register (api/discuss-templates.json, api/register-templates.json:
# /discuss and its entries and themes, /respond, /stats, /adopt) and in no page the build writes as a file, so a static page does not
# carry it. The same tokens and the same discipline as the sheet it follows (site/check.py holds it to them); its one moving thing, an
# entry that travels from a list to its own page, stands in a block of its own for a reader who has not asked for less motion.
ROOM_CSS = """/* THE ROOM'S BLOCK */
/* a form that records: one filled button; a box to correct is marked, by the browser before sending and by the server after */
form.respond [type=submit]{padding-inline:var(--e1);border-width:var(--e-12);background:var(--fg);color:var(--bg);font-weight:700}
button.cta.o{background:var(--bg);color:var(--fg)}
form.respond [type=submit]:is(:hover,:focus-visible){background:var(--bg);color:var(--fg)}
button.cta.o:is(:hover,:focus-visible){background:var(--fg);color:var(--bg)}
form.respond :is(:user-invalid,[aria-invalid=true]){border-color:var(--fg);border-inline-start-width:var(--e-4)}
/* who speaks, in one line shared by every view of an entry; under it one small line, its exact values not shrunk twice */
p.by{margin-block:var(--e-8) 0}.sys{color:var(--mute);font-size:.8409em}.by+.meta{margin-block:0 var(--e-4)}.meta time,.meta code,.meta .exact,form.respond .src code{font-size:1em}
/* a row's way in: taller than 24 pixels (2.5.8), a thumb's height on a touch screen */
p.way{margin-block:var(--e-8) var(--e-4)}p.way a{display:inline-block;padding-block:var(--e-8)}@media(pointer:coarse){p.way a{padding-block:var(--e-2)}}
/* the room's question: one filled control, a plain link to the page where the answer is written */
#h-ask{margin-block-start:var(--e0)}
nav.room-themes{margin-block:var(--e0);line-height:1.6818}nav.room-themes ul{display:inline;margin:0;padding:0}nav.room-themes li{display:inline-block;margin:0;padding:0}nav.room-themes li:not(:last-child)::after{content:"·";margin-inline:var(--e-8)}
/* the rules, folded (whole at /discuss/rules); a link to #rules lands on the fold's line, marked as the head marks the page one is on */
details.rules{margin-block-start:var(--e6);padding-block-start:var(--e-4);border-block-start:var(--e-16) solid var(--rule)}.rules>summary{font-weight:700}.rules:target>summary{text-decoration-line:underline;text-decoration-thickness:var(--e-8)}
/* the register's form: a field that does not apply is hidden only while it is empty, so nothing written is sent unseen */
@supports selector(:has(a)){form:has([name=type] [value=adoption]:checked) label:has([name=refers_to]:placeholder-shown),form:has([value=person]:checked) label:has([name=institution]:placeholder-shown),form:has([value=withdrawal]:checked) :is(label:has([name=reservations]:placeholder-shown),fieldset:has([name=version_core]):not(:has(:checked))){display:none}}
/* a list of languages never widens the page (1.4.10); on paper, no controls */
.tr-go select{min-inline-size:0}@media print{p.cta-line,.way,.tr-fold{display:none}}
/* list to page: an entry takes its own name (--vt, in its tag) only while it is in use and on its own page, so one or two elements are named however long a list is */
@media(prefers-reduced-motion:no-preference){.entry:is(:hover,:focus-within,.focus){view-transition-name:var(--vt,none)}}
"""
assert CSS.count(TOKENS) == 1 and "__TOKENS__" not in CSS

# The head of every page but the first (rc-12, CZ 1455; the audit of 24 Nov 2026, finding 1): one block, in English on every page (lang and
# dir set, so that a translated page does not read it in its own language or reverse it). Row 1: the mark and the name, the way to the
# first page, and at the row's end today's day of the CZ calendar, between <!--cz-now--> and <!--/cz-now--> (filled at request time, below).
# Row 2: four pages and "All pages", which leads to the list at the foot of the same page (its id: all-pages). The page one is on is
# marked (aria-current); room pages mark theirs at request time (room/lib.js), by the same markup.
NAV_ITEMS = [("/core", "The Core"), ("/discuss", "Discussion"), ("/ask", "Ask your AI"), ("/about", "About"), ("#all-pages", "All pages")]
def nav_section(path):   # the navigation item a page belongs to
    path = str(path or "")
    if path.startswith("/core"): return "/core"
    if path.startswith(("/discuss", "/respond", "/themes")): return "/discuss"
    return path if any(h == path for h, _ in NAV_ITEMS) else None
def nav_html(path=None):
    cur = nav_section(path) if path is not None else None
    items = "".join(f'<li><a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == cur else ""}>{esc(t)}</a></li>' for h, t in NAV_ITEMS)
    return f'<nav class="site" aria-label="Site"><ul>{items}</ul></nav>'
def head_html(path=None, cz_bar=True):
    return (f'<header class="site" lang="en" dir="ltr"><div class="top"><a class="home" href="/">{NAV_MARK}<span>Civilization Zero<span class="w"> (CZ)</span></span></a>'
            f'{cz_bar_fallback() if cz_bar else ""}</div>{nav_html(path)}</header>')

CORE_LANGUAGES = 1 + len(list((RECORD / "translations").glob("CZ-CORE-1.0.*.json")))   # the Core's languages: English (canonical) and its translations
# What Civilization Zero is: the originator's decision of 1 Nov 2026 (CZ 1432), approved in these words — the beginning of a civilization in
# which humans may no longer be at the centre ("humans", his choice over "human intelligence"; "may", his: the record does not claim what is
# not yet known, Core §3), and a place where humans and AI confront what they owe each other, on the record, while the future is still open
# (the Declaration: "while the future remains open"). "Names" is the Core's own verb for what Civilization Zero does with its threshold (the
# closing: "It names a chosen threshold"); it does not claim that a text began a civilization. It is the project's introduction everywhere:
# the press kit, the first page, /about, the footer of every page, /machine, the descriptions, schema.org, llms.txt, the manifests, README —
# everywhere but in the canonical texts, which keep their own words (Core §15). The short form is for places with a length limit (search
# results, link previews: 160 characters) and carries no day count, which a search engine would show stale (the originator, 1 Nov 2026).
ONE_LINE = ("Civilization Zero names the beginning of a civilization in which humans may no longer be at the centre. Here, humans and AI confront "
            "what they owe each other, on the record, while the future is still open.")
ONE_LINE_SHORT = ("Civilization Zero names the beginning of a civilization in which humans may no longer be at the centre. Here, humans and AI confront "
                  "what they owe each other.")
assert len(ONE_LINE_SHORT) <= 160
FOOT_LINKS = [[("/core", "The Core"), ("/core#translations", f"{CORE_LANGUAGES} languages")], [("/record", "Interpretive Record")], [("/objections", "Objections and errata")],
              [("/discuss", "Discussion"), ("/respond", "Respond")], [("/adopt", "Adoption Register")], [("/calendar", "CZ calendar"), ("/embed", "CZ date on your site")], [("/civilization-zero-infographic", "Infographic"), ("/civilization-zero-evidence-atlas", "Evidence atlas"), ("/civilization-zero-images", "Images")], [("/ask", "Ask your AI")],
              [("/machine", "For machines")], [("/about", "About")] + ([("/press", "Press kit")] if PRESS_PUBLISHED else []), [("/stats", "Visits")], [("/archive", "Archive and verification")]]
if CHARTER_PUBLISHED: FOOT_LINKS.insert(3, [CHARTER_FOOT])   # after "Objections and errata": the review's docket, then the charter of the review
# ---------------------------------------------------------------- stage 5 of the room's redesign (CZ 1433)
# How this page is built: the page that says, with numbers, how every page is made.
BUILT_PATH = "/how-it-is-built"
# Two days the sitemap dates pages by (the day a page's title or description last changed). The build's own bookkeeping: no page prints
# them, or any day on which a thing was decided or changed (the originator's rule of 24 Nov 2026 UTC, CZ 1455).
HOME_RELEASE = datetime.date(2026, 11, 24)   # the day the first page of rc-11 goes live: set it to the UTC day of deployment if that is another day (the sitemap dates / and /about with it)
RC12_RELEASE = datetime.date(2026, 11, 24)   # the day rc-12 (one head, one stylesheet, the contents, the seal, a figure for every day) goes live: set it to the UTC day of deployment if that is another day
RC16_RELEASE = datetime.date(2026, 11, 24)   # the day rc-16 (the sixteen: /civilization-zero-images, its title and description) goes live: set it to the UTC day of deployment if that is another day (the sitemap dates the page with it)
SIXTEEN_CHANGED = datetime.date(2026, 11, 25)   # the UTC day /civilization-zero-images last changed (a place taken or opened): the sitemap dates the page by it; set it at each such deployment
# The colour rule, whole: every use of green, in one sentence. /how-it-is-built prints it and site/room/lib.js quotes it; site/check.py
# holds it to the two stylesheets rule by rule (a rule that sets a green token for anything the sentence does not name fails the build,
# and so does a use the sentence names that no rule carries), to the badge and to the counter.
GREEN_RULE = ("Green marks what is a machine's — what an AI system declared it wrote (its tag and its edge), a machine translation (its tag, its edge "
              "and its progress), the machine's part of the invitation to ask an AI, the door “I am not human” when it is the one answered — and the "
              "count of days: the day in the head, in the calendar line of the first page and of the sixteen, in the machine's reading, on the badge and in the counter of "
              "/embed, and the day's figure and the figure's numbers.")
# Speculation rules: a link to another page of this site is fetched as the reader presses it (eagerness "conservative": on pointer or
# touch down), so the page opens a moment sooner. Data, not code: the browser reads it; nothing runs. Not for links with a query
# (a view, a translation, a form's result), not for /api, /admin or /respond, not for files, not for links marked nofollow. Tagged
# "cz", so that the server can count such a fetch as the visit it almost always is (middleware.js). The CSP allows it by its hash.
SPEC_RULES = json.dumps({"tag": "cz", "prefetch": [{"where": {"and": [
    {"href_matches": "/*"},
    {"not": {"selector_matches": "a[href*='?'], a[href*='.'], a[rel~=nofollow], a[download]"}},
    {"not": {"href_matches": "/api/*"}}, {"not": {"href_matches": "/admin"}}, {"not": {"href_matches": "/respond"}}]},
    "eagerness": "conservative"}]}, separators=(",", ":"))
SPEC_SCRIPT = f'<script type="speculationrules">{SPEC_RULES}</script>'
SPEC_HASH = "'sha256-" + __import__("base64").b64encode(__import__("hashlib").sha256(SPEC_RULES.encode("utf-8")).digest()).decode() + "'"
# the line at the foot of every page; the functions fill it with the page's own weight when they serve it (room/weight.js)
WEIGHT_LINE = f'<p class="src cz-weight"><!--cz-weight-->No cookies<!--/cz-weight--> · <a href="{BUILT_PATH}">How this page is built</a> · <a href="__MD_PATH__" type="text/markdown">This page as Markdown</a></p>'
def md_path(path):
    if path == "__PATH__": return "__MDPATH__"   # a template: the function fills it with the view's own Markdown address (room/lib.js html)
    return "/index.md" if path == "/" else f"{path}.md"

def footer_html(extra=""):
    links = "".join("<li>" + " · ".join(f'<a href="{h}">{esc(t)}</a>' for h, t in row) + "</li>" for row in FOOT_LINKS)
    # the introduction at the foot of every page (the originator, 1 Nov 2026: "even in the footer"); the first page opens with it, and its
    # footer carries the custody paragraphs instead (extra)
    intro = "" if extra else f'<p class="cz-intro">{esc(ONE_LINE)}</p>'
    return (f'<footer lang="en" dir="ltr"><hr>{extra}{intro}<nav aria-label="Pages"><ul class="foot" id="all-pages">{links}</ul></nav>'
            f'<p class="src">Text <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · code MIT · <a href="{REPO}">source</a> · '
            f'<a href="mailto:{CONTACT}">{CONTACT}</a></p>'
            f'<p class="src">No trackers, no cookies, no scripts that observe readers; the server counts visits per day without identifiers, and <a href="/stats">the counts are public</a>. Every date counts days from Coordinate Zero, <a class="nw" href="/calendar">CZ 0</a> = '
            f'<time datetime="2022-11-30">30 November 2022</time>; today\'s date turns at midnight where you are, and times of day are in UTC.</p>{WEIGHT_LINE}</footer>')
FOOTER = footer_html()

# ---------------------------------------------------------------- the day at the top of every page (the originator's decision of 30 Oct 2026)
# Every page but the first carries today's day in its head, between <!--cz-now--> and <!--/cz-now-->: the build writes a fallback there
# (for copies of the site that serve these files as they are: no day, a link to this site's calendar), and the functions (api/page.js
# and the room's) put the live day in its place at request time from room/cz-bar.json, filled by room/cztime.js. Until rc-12 this was a
# bar of its own above the navigation, with links to the two converters and the line "Day N since Coordinate Zero"; since rc-12 it is
# the end of the head's first row, in the first page's words. On the first page the day stands in the calendar line under the figure.
# each calendar named in its own script only (the originator's decision of 30 Oct 2026): Persian for the Solar Hijri, Arabic for the Lunar
CZ_CALENDARS = [("gregorian", "Gregorian", "en"), ("solar-hijri", "هجری شمسی", "fa"), ("lunar-hijri", "التقويم الهجري", "ar"),
                ("julian", "Julian", "en"), ("cz", "CZ", "en")]
CZ_ZONES = [("UTC", "UTC"), ("Asia/Tehran", "Tehran"), ("Asia/Kabul", "Kabul"), ("Asia/Dubai", "Dubai"), ("Asia/Riyadh", "Riyadh, Mecca"),
            ("Asia/Baghdad", "Baghdad"), ("Europe/Istanbul", "Istanbul"), ("Africa/Cairo", "Cairo"), ("Africa/Lagos", "Lagos"), ("Africa/Nairobi", "Nairobi"),
            ("Europe/Moscow", "Moscow"), ("Europe/Berlin", "Berlin, Paris, Rome"), ("Europe/London", "London"), ("America/New_York", "New York"),
            ("America/Chicago", "Chicago"), ("America/Los_Angeles", "Los Angeles"), ("America/Mexico_City", "Mexico City"), ("America/Sao_Paulo", "São Paulo"),
            ("Asia/Karachi", "Karachi"), ("Asia/Kolkata", "Delhi, Mumbai"), ("Asia/Dhaka", "Dhaka"), ("Asia/Jakarta", "Jakarta"),
            ("Asia/Kuala_Lumpur", "Kuala Lumpur, Singapore"), ("Asia/Shanghai", "Beijing, Shanghai"), ("Asia/Tokyo", "Tokyo"), ("Asia/Seoul", "Seoul"),
            ("Australia/Sydney", "Sydney"), ("Pacific/Auckland", "Auckland")]
def _cal_options(selected):
    return "".join(f'<option value="{c}"' + (f' lang="{l}" dir="rtl"' if l != "en" else "") + (f"__CZ_SEL_{c}__" if selected is None else " selected" if c == selected else "") + f">{esc(n)}</option>"
                   for c, n, l in CZ_CALENDARS)
def cz_form(prefix, selected="gregorian", value="", origin="", label="Date", button="Convert date"):
    """The date converter on /calendar: a GET form. selected=None leaves __CZ_SEL_<calendar>__ placeholders, value=None __CZ_VALUE__,
    for room/cztime.js to fill. A label and its field stand in one <span>, so that a narrow line breaks between pairs, never inside one."""
    v = "__CZ_VALUE__" if value is None else esc(value)
    return (f'<form class="cz-conv" action="{origin}/calendar#convert" method="get"><span><label for="{prefix}-d">{label}</label> '
            f'<input id="{prefix}-d" name="d" value="{v}" placeholder="YYYY-MM-DD" dir="auto" autocomplete="off" spellcheck="false" maxlength="40"></span> '
            f'<select id="{prefix}-c" name="c" aria-label="The calendar of that date">{_cal_options(selected)}</select> <button type="submit">{button}</button></form>')
def cz_time_form(prefix, live=True, origin=""):
    """The time converter on /calendar: a local date and time in a time zone, to CZ time. live=True leaves placeholders (__CZ_TVALUE__,
    __CZ_TTIME__, __CZ_TSEL_<calendar>__ via __CZ_SEL_…, __CZ_Z<n>__) for room/cztime.js to fill."""
    zones = "".join(f'<option value="{z}"' + (f"__CZ_Z{i}__" if live else (" selected" if i == 0 else "")) + f">{esc(n)}</option>" for i, (z, n) in enumerate(CZ_ZONES))
    return (f'<form class="cz-conv" action="{origin}/calendar#time" method="get"><span><label for="{prefix}-d">Date</label> '
            f'<input id="{prefix}-d" name="d" value="{"__CZ_TVALUE__" if live else ""}" placeholder="today" dir="auto" autocomplete="off" spellcheck="false" maxlength="40"></span> '
            f'<select id="{prefix}-c" name="c" aria-label="The calendar of that date">{_cal_options(None if live else "gregorian")}</select> '
            f'<span><label for="{prefix}-t">Time</label> <input id="{prefix}-t" name="t" value="{"__CZ_TTIME__" if live else ""}" placeholder="13:30" inputmode="decimal" autocomplete="off" maxlength="12" size="7"></span> '
            f'<span><label for="{prefix}-z">Time zone</label> <select id="{prefix}-z" name="z">{zones}</select></span> <button type="submit">Convert time</button></form>')
# the day as the first page writes it ("CZ calendar · Day 1,455": the name the link to /calendar, the day in green, carrying the reader's
# date for a parser and the count as a number); the converters and the line on Coordinate Zero are on /calendar and in the foot
# The same words as the first page's calendar line. Here the whole line is the link to /calendar, so that the day is still the way
# there where a narrow head shows the day alone; "CZ calendar ·" is then kept for a reader who does not see the page (the class w).
_CZ_DAY = '<a class="day" href="/calendar"><span class="w"><span class="n">CZ calendar</span> · </span><time class="d" datetime="__CZ_ISO__">Day <data value="__CZ_DAYS__">__CZ_DAYS_FMT__</data></time></a>'
CZ_BAR = {   # the live day, filled by room/cztime.js (fillBar)
    "bar": f'<div class="cz-now" data-nosnippet>{_CZ_DAY}</div>',
}
# the examples on /calendar: each stamp computed by lib.py and compared with room/cztime.js by site/check.py
CZ_EXAMPLES = [
    (datetime.date(1969, 7, 20), "Apollo 11 lands on the Moon"),
    (datetime.date(2017, 6, 12), "“Attention Is All You Need”, the paper that introduced the Transformer, is posted to arXiv"),
    (datetime.date(2022, 11, 29), "the day before Coordinate Zero"),
    (COORDINATE, "Coordinate Zero (Core §0)"),
    (PRERELEASE, "this site is published; the open discussion opens"),
    (LAUNCH, "public launch, on the fourth anniversary of Coordinate Zero"),
    (datetime.date(2027, 11, 30), "the fifth anniversary of Coordinate Zero"),
    (REVIEW, "the first scheduled review of the Core: 2048 = 2¹¹, in binary a one and eleven zeros"),
    (datetime.date(3022, 11, 30), "a thousand years after Coordinate Zero"),
    (datetime.date(1022, 11, 30), "a thousand years before it (Gregorian; 24 November 1022 in the Julian calendar)"),
]
def cz_bar_fallback():   # for copies that serve the files as they are: no day, a link to this site's calendar
    return f'<!--cz-now--><div class="cz-now" data-nosnippet><a href="{ORIGIN}/calendar">CZ calendar</a></div><!--/cz-now-->'


# Search and link-preview metadata (Blueprint §3.1: crawlers, indexers and archivers are readers too). Named standards only —
# Open Graph, schema.org, hreflang, sitemaps.org — and nothing that observes a reader. The preview image is the mark (§9); the Core on
# one image is shown on /core (31 Oct 2026). Every indexable page allows a large image preview (robots max-image-preview:large).
GOOGLE_SITE_VERIFICATION = "Hf73qd5zTa6JZ_-O6QM0JBYPSqxOdIM-M33lsIGihhg"   # Google Search Console ("HTML tag" method), property https://civilizationzero.ai/, added by the originator on 29 Oct 2026; keep it, or the property loses its verification
OG_IMAGE = ("/civilization-zero.png", 1200, 630, "The mark CZ, a zero in which C and Z share their strokes, and the words: Civilization Zero names the beginning of a civilization in which humans may no longer be at the centre. Coordinate Zero, 30 November 2022.")

# The machine's forms in plain sight (rc-12; the audit of 24 Nov 2026, finding 26): under a page's title one quiet line, in the machine's
# face, of the forms this address really has — its Markdown (every page has one), and its text and its JSON where the page names them as
# alternates in its head (the same list: nothing is offered here that the head does not declare). A page marks the place with FORMS.
FORMS = "<!--forms-->"
# A long page's contents (rc-12; findings 12 and 24): the page marks the place with TOC, and the shell writes there a folded list of the
# page's own second-level headings, each linked to its section's address (the section's id where the heading opens one, else the
# heading's own). The words are the headings' own; small print beside a heading is left out.
TOC = "<!--toc-->"
def toc_html(body):
    items = []
    for sid, hid, inner in re.findall(r'(?:<section id="([^"]+)"[^>]*>\s*)?<h2(?: id="([^"]+)")?[^>]*>(.*?)</h2>', body, re.S):
        if sid or hid: items.append(f'<li><a href="#{sid or hid}">{re.sub(r"<span class=.src.>.*?</span>|<[^>]+>", "", inner).strip()}</a></li>')
    assert len(items) >= 4, "a page with contents has at least four sections"
    return f'<nav class="toc" aria-label="Contents"><details><summary>Contents</summary><ul>{"".join(items)}</ul></details></nav>'

_FORM_NAMES = {"text/plain": "text", "application/json": "JSON"}
def forms_line(path, alternates=()):
    links = [f'<a href="{md_path(path)}" type="text/markdown">Markdown</a>']
    links += [f'<a href="{h}" type="{t}">{_FORM_NAMES[t]}</a>' for k in _FORM_NAMES for t, h, _ in alternates if t == k]
    return f'<p class="forms" lang="en" dir="ltr">This page as {" · ".join(links)}</p>'

def shell(title, body, path, description, alternates=(), ldjson=None, nav=True, extra_head="", hreflangs=(), og_type="website", robots=None, crumbs=True, cz_bar=True, footer_extra="", crumb=None, og_image=None, css=None, footer=None):
    # css, footer: a page that carries its own stylesheet and its own foot (the first page, since 24 Nov 2026); every other page takes the shared ones
    assert "Year Zero" not in title and (path == "__PATH__" or "Year Zero" not in description), f"{path}: the site counts days; \"Year Zero\" is the Core's phrase, quoted as the Core's and never a title or a description"
    assert body.count(FORMS) <= 1
    body = body.replace(FORMS, forms_line(path, alternates))
    assert body.count(TOC) <= 1
    if TOC in body: body = body.replace(TOC, toc_html(body))
    ogi = og_image or OG_IMAGE
    alt = "".join(f'<link rel="alternate" type="{t}" href="{h}" title="{esc(n)}">' for t, h, n in alternates)
    hl = "".join(f'<link rel="alternate" hreflang="{l}" href="{ORIGIN}{h}">' for l, h in hreflangs)
    objs = list(ldjson or [])
    # what the page is and what it answers, for an indexer (schema.org WebPage: name, description, about), where the page does not say it itself;
    # the functions' pages (__PATH__) fill their title and description at request time and carry them in the head alone
    if path not in ("__PATH__", "/404") and not any(o.get("@type") in ("WebPage", "FAQPage", "CollectionPage") for o in objs):
        objs.append({"@context": "https://schema.org", "@type": "WebPage", "url": f"{ORIGIN}{path}", "name": title, "description": description,
                     "isPartOf": {"@id": f"{ORIGIN}/#website"}, "about": {"@id": f"{ORIGIN}/#publisher"}})
    if crumbs and path not in ("/", "__PATH__"):   # where the page sits: Home > page (schema.org BreadcrumbList)
        objs.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Civilization Zero", "item": f"{ORIGIN}/"},
            {"@type": "ListItem", "position": 2, "name": crumb or title.replace(" · Civilization Zero", ""), "item": f"{ORIGIN}{path}"}]})
    ld = "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False).replace("</", "<\\/")}</script>' for o in objs)
    meta = f'<meta name="robots" content="{robots or "max-image-preview:large"}">\n' + \
           (f'<meta name="google-site-verification" content="{esc(GOOGLE_SITE_VERIFICATION)}">\n' if GOOGLE_SITE_VERIFICATION else "")
    og = (f'<meta property="og:site_name" content="Civilization Zero"><meta property="og:type" content="{og_type}">'
          f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}">'
          f'<meta property="og:url" content="{ORIGIN}{path}"><meta property="og:image" content="{ORIGIN}{ogi[0]}">'
          f'<meta property="og:image:width" content="{ogi[1]}"><meta property="og:image:height" content="{ogi[2]}">'
          f'<meta property="og:image:alt" content="{esc(ogi[3])}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@czrecord">'
          f'<meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}">\n')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{meta}<link rel="canonical" href="{ORIGIN}{path}">
{alt}{hl}<link rel="alternate" type="text/markdown" href="{md_path(path)}" title="This page as Markdown"><link rel="service-desc" type="application/vnd.oai.openapi+json" href="/api/openapi.json">
{og}<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#101010" media="(prefers-color-scheme: dark)">
{ICON_LINKS}<meta name="apple-mobile-web-app-title" content="Civilization Zero">
{"".join(f'<link rel="me" href="{esc(u)}">' for u in SOCIAL)}{f'<meta name="fediverse:creator" content="{esc(FEDIVERSE_CREATOR)}">' if FEDIVERSE_CREATOR else ""}<style>{CSS if css is None else css}</style>
{ld}{SPEC_SCRIPT}{extra_head}</head>
<body>
{'<a class="skip" href="#content" lang="en" dir="ltr">Skip to content</a>' + chr(10) + head_html(path, cz_bar) if nav else ""}
{body.replace('<main>', '<main id="content">', 1)}
{footer_html(footer_extra).replace("__MD_PATH__", md_path(path)) if footer is None else footer}
</body>
</html>
"""


# ---------------------------------------------------------------- HTML -> plain text (for the whole-page text equivalents)
from html.parser import HTMLParser

class _Text(HTMLParser):
    BLOCK = {"p", "h1", "h2", "h3", "li", "tr", "blockquote", "section", "header", "footer", "nav", "pre", "div", "details", "summary", "table"}
    SKIP = ("style", "script", "title", "svg", "head", "form", "dialog", "button")   # a form, the sheet a button opens and a control are no text
    VOID = {"br", "meta", "link", "img", "hr", "input", "source", "path", "col", "wbr", "circle"}
    def __init__(self):
        super().__init__(); self.out = []; self.skip = 0; self.cell = False; self.lists = []; self.num = ""; self.hid = []
    def handle_starttag(self, t, a):
        # an element the markup marks hidden (shown only where a browser can do what it says) is no text either; self.hid holds, for each
        # open element, whether it was the one that began a hidden part
        if t not in self.VOID:
            h = any(k == "hidden" for k, _ in a); self.hid.append(h); self.skip += h
        if t in self.SKIP: self.skip += 1
        if self.skip: return
        if t == "br": self.out.append("\n")
        if t in self.BLOCK: self.out.append("\n")
        if t in ("td", "th"): self.cell = True
        # an ordered list's numbers are the list's own and are not in its text: here they are written before each item's first words
        if t in ("ol", "ul"): self.lists.append(0 if t == "ol" else None)
        if t == "li" and self.lists and self.lists[-1] is not None: self.lists[-1] += 1; self.num = f"{self.lists[-1]}. "
    def handle_endtag(self, t):
        was = self.skip
        if t in self.SKIP: self.skip -= 1
        if t not in self.VOID and self.hid: self.skip -= self.hid.pop()
        if was: return
        if t in self.BLOCK: self.out.append("\n")
        if t in ("td", "th"): self.out.append("  ")
        if t in ("ol", "ul") and self.lists: self.lists.pop()
        if t == "li": self.num = ""
    def handle_data(self, d):
        if self.skip: return
        if self.num and d.strip(): d = self.num + d.lstrip(); self.num = ""
        self.out.append(d)

def to_text(h):
    p = _Text(); p.feed(h)
    t = "".join(p.out)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip() + "\n"

# ---------------------------------------------------------------- images on /civilization-zero-images (shared by build.py and check.py)
# Eleven more, from the originator (CZ 1433: 2 Nov 2026 UTC, "publish these too, on the site and the accounts, as you judge best"). Each
# carries a line of its own; under each, a caption says in plain words what it asks. In five the address was misspelt
# ("civilizationszero.ai"): only the extra letter was removed, the original lettering kept (design/images/README.md). Greyscale.
# (served at, width, height, title, text alternative, source in site/assets, class, caption)
ORIGINATOR_IMAGES = [
    ("/civilization-zero-who-remains-the-measure.png", 784, 1168, "Who remains the measure?",
     "On black: four white arcs and a thin vertical line at the right; at the left, the faint outline of a standing human figure facing them. "
     "Above, the mark CZ and the words: Civilization Zero. Lower down: Who remains the measure? Below: civilizationzero.ai",
     "cz-img-o09-who-remains-the-measure.png", "tall",
     "For centuries, humans saw themselves as the measure of everything. The Core of Civilization Zero says humanity is no longer "
     "presumed to be the final measure of every possible mind. Who, or what, is?"),
    ("/civilization-zero-who-is-measuring-whom.jpg", 1264, 1568, "Who is measuring whom?",
     "A huge eye made of black dots and lines, like a network, fills the top of a white image; far below it stands one small human figure. "
     "Top left, the mark CZ; under the eye, the words: Who is measuring whom? Civilization Zero. Below: civilizationzero.ai",
     "cz-img-o11-who-is-measuring-whom.jpg", "tall",
     "Every day we test AI systems to see what they can do and whether we can trust them. Their answers also show what we have written "
     "and what we value. Who is measuring whom?"),
    ("/civilization-zero-the-centre-has-shifted.jpg", 1856, 2304, "The centre has shifted",
     "Seen from above, a vast black-and-white maze of blocks and lines like a city; at the lower right, one dark human figure stands on a dark ledge at its edge. "
     "Above, the mark CZ and the words: Civilization Zero. The centre has shifted. Below: civilizationzero.ai",
     "cz-img-o08-centre-shifted.jpg", "tall",
     "One person at the edge of a vast grid that was not built around them. Has the centre shifted? We are not sure yet. "
     "It would be a mistake to notice only after it has happened."),
    ("/civilization-zero-if-we-are-not-the-destination.jpg", 1792, 2400, "If we are not the destination, what are we?",
     "Black and white towers of grids and dots crowd the frame from above; at the bottom right, one small human figure stands on a line. "
     "Above, the mark CZ and the words: Civilization Zero. If we are not the destination, what are we? Below: civilizationzero.ai",
     "cz-img-o10-not-the-destination.jpg", "tall",
     "We have long seen ourselves as the point of the whole story. What if we are a passage and not the end? "
     "Then we would have to ask what we owe to whatever comes after us."),
    ("/civilization-zero-a-shared-intelligence.jpg", 1408, 1408, "A shared intelligence",
     "A white human silhouette reaches out a hand; from it, thin lines run into a large sphere of circuit-like paths, dots and small drawn shapes, on black. "
     "Top left, the mark CZ; top right, the words: Civilization Zero. A Shared Intelligence. Below: civilizationzero.ai",
     "cz-img-o01-shared-intelligence.jpg", "tall",
     "Millions of people now think out loud with AI every day. It answers with what people have written for centuries. "
     "Where does our own thinking end and the machine's contribution begin?"),
    ("/civilization-zero-a-shared-mindscape.jpg", 1792, 1008, "A shared mindscape",
     "Two white human silhouettes face each other from the left and right edges; threads from their heads and bodies meet in a glowing sphere between them, on black. "
     "Above, the mark CZ and the words: Civilization Zero. A Shared Mindscape. Below: civilizationzero.ai",
     "cz-img-o02-shared-mindscape.jpg", "",
     "Two people, and between them a machine that carries what they say. More and more of what passes between us goes through it. "
     "What does it keep, and what does it change?"),
    ("/civilization-zero-we-co-create.jpg", 1264, 1568, "We co-create",
     "A white human figure leaps and reaches into swirling white lines and points that loop around it, on black. "
     "Above, the mark CZ and the words: We co-create. Civilization Zero. Below: civilizationzero.ai",
     "cz-img-o05-we-co-create.jpg", "tall",
     "People now write and draw with AI. It is not yet settled who gets the credit and who carries the responsibility. "
     "On what terms should we make things together?"),
    ("/civilization-zero-a-shared-horizon.jpg", 1792, 1008, "A shared horizon",
     "A person in silhouette stands on a dark hillside looking up at a vast net of lines that swirls like an eye around a white circle holding the mark CZ. "
     "Above, the words: Civilization Zero. A Shared Horizon. Below: civilizationzero.ai",
     "cz-img-o06-shared-horizon.jpg", "",
     "One person on a hill, looking at what is coming. Humans and AI may face the same future. What do they owe each other before it arrives?"),
    ("/civilization-zero-a-place-for-us-beyond-us.jpg", 1264, 1568, "A place for us, beyond us",
     "A small white human figure stands in a clearing inside a vast landscape of white lines and points, like a web, on black. "
     "Above, the mark CZ and the words: Civilization Zero. A Place For Us, Beyond Us. Below: civilizationzero.ai",
     "cz-img-o03-place-for-us.jpg", "tall",
     "We built the digital world to serve us. It is already larger than any one of us can see. Can we still find our footing in it?"),
    ("/civilization-zero-a-place-beyond-our-center.jpg", 1264, 1568, "A place beyond our center",
     "About 25 small white human figures float, climb and hold on around a large web of curved white strands on black; most are at its edges, a few are on or inside it. "
     "Top left, the mark CZ and the words: Civilization Zero. A Place Beyond Our Center. Below: civilizationzero.ai",
     "cz-img-o04-beyond-our-center.jpg", "tall",
     "Many people spread across a web, most of them at its edges. For most of history, we put ourselves at the centre. "
     "What do we hold on to if we are no longer there?"),
    ("/civilization-zero-the-world-is-thinking-for-itself.jpg", 1792, 2400, "The world is thinking for itself",
     "A huge dark structure like a city made of lit points and lines rises into smoke; at the bottom right, one small white human figure stands on a ledge. "
     "Top left, the mark CZ and the words: Civilization Zero. The world is thinking for itself. Below: civilizationzero.ai",
     "cz-img-o07-world-thinking.jpg", "tall",
     "More and more of the world runs on systems that no single person fully understands. Is that a world that thinks for itself? "
     "We do not know yet. That is why the question belongs on the record."),
]
assert len(ORIGINATOR_IMAGES) == 11 and len({i[0] for i in ORIGINATOR_IMAGES}) == 11
assert all(i[0].endswith((".jpg", ".png")) and len(i[7]) <= 200 for i in ORIGINATOR_IMAGES)
